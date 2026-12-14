from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from jobsearch.core import Conflict, IntegrityError, InvalidInput
from jobsearch.db.connection import MIGRATIONS, backup, check, initialize, migrate, open_database, verify_schema
from jobsearch.db.store import Store


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'test.sqlite3'
        initialize(self.path)
        self.con=open_database(self.path)
        self.store=Store(self.con)

    def tearDown(self):
        self.con.close()
        self.temp.cleanup()

    def create(self,table,data):
        return self.store.batch([{'op':'create','entity':table,'data':data}])['results'][0]['row']

    def opportunity(self,value='test-1'):
        return self.create('oportunidade',{'identificadores':[{'provedor':'test','escopo':'fixture','valor':value}]})

    def test_identity_and_conflicting_aliases(self):
        first=self.opportunity()
        again=self.opportunity()
        self.assertEqual(first['id'],again['id'])
        second=self.opportunity('test-2')
        with self.assertRaises(Conflict):
            self.opportunity_batch_aliases(['test-1','test-2'])
        self.assertEqual(self.con.execute('SELECT count(*) FROM oportunidade').fetchone()[0],2)
        with self.assertRaises(InvalidInput):
            self.create('oportunidade',{})
        self.assertNotEqual(first['id'],second['id'])

    def opportunity_batch_aliases(self,values):
        return self.create('oportunidade',{'identificadores':[{'provedor':'test','escopo':'fixture','valor':v} for v in values]})

    def test_batch_atomicity_and_receipt(self):
        operations=[{'op':'create','entity':'rodada','data':{'chave_origem':'r','tipo_busca':'manual'},'as':'r'},
                    {'op':'create','entity':'relatorio','data':{'rodada_id':{'$ref':'r.id'},'titulo':'Olá\nMundo','sintese':'ação','cobertura_participantes':'parcial'}}]
        result=self.store.batch(operations,'request-1')
        self.assertEqual(result,self.store.batch(operations,'request-1'))
        self.assertEqual(self.con.execute('SELECT count(*) FROM relatorio').fetchone()[0],1)
        with self.assertRaises(Conflict):
            self.store.batch(operations[:1],'request-1')
        with self.assertRaises(IntegrityError):
            self.store.batch([{'op':'create','entity':'rodada','data':{'chave_origem':'rollback','tipo_busca':'manual'}},
                              {'op':'create','entity':'item_relatorio','data':{'relatorio_id':999,'oportunidade_id':999}}])
        self.assertIsNone(self.con.execute("SELECT id FROM rodada WHERE chave_origem='rollback'").fetchone())

    def test_optimistic_update_and_restrict_delete(self):
        row=self.opportunity()
        update={'op':'update','entity':'oportunidade','key':row['id'],'expected_version':1,'data':{'arquivada_em':'2026-12-14'}}
        self.store.batch([update])
        with self.assertRaises(Conflict):
            self.store.batch([update])
        with self.assertRaises(IntegrityError):
            self.store.batch([{'op':'delete','entity':'oportunidade','key':row['id'],'expected_version':2}])

    def test_schema_backup_and_no_accidental_create(self):
        self.opportunity()
        self.assertEqual(migrate(self.con),[])
        target=Path(self.temp.name)/'backup.sqlite3'
        backup(self.con,target)
        restored=open_database(target)
        self.assertTrue(check(restored)['ok'])
        self.assertEqual(restored.execute('SELECT count(*) FROM oportunidade').fetchone()[0],1)
        restored.close()
        with self.assertRaises(InvalidInput):
            open_database(Path(self.temp.name)/'typo.sqlite3')
        self.assertFalse((Path(self.temp.name)/'typo.sqlite3').exists())

    def test_concurrent_same_identity(self):
        def insert(_):
            con=open_database(self.path)
            try:
                return Store(con).batch([{'op':'create','entity':'oportunidade','data':{'identificadores':[{'provedor':'test','escopo':'fixture','valor':'race'}]}}])['results'][0]['row']['id']
            finally:
                con.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            ids=list(pool.map(insert,range(2)))
        self.assertEqual(ids[0],ids[1])
        self.assertEqual(self.con.execute('SELECT count(*) FROM oportunidade').fetchone()[0],1)

    def test_migration_failure_rolls_back_ddl_and_preserves_populated_data(self):
        self.opportunity()
        directory=Path(self.temp.name)/'migrations';directory.mkdir()
        for path in MIGRATIONS.glob('*.sql'):shutil.copyfile(path,directory/path.name)
        next_version=max(int(p.name.split('_')[0]) for p in directory.glob('*.sql'))+1
        broken=directory/f'{next_version:03d}_failure.sql'
        broken.write_text('CREATE TABLE test_extra(id INTEGER);\nINSERT INTO missing_table VALUES(1);\n',encoding='utf-8')
        with self.assertRaises(sqlite3.OperationalError):migrate(self.con,directory)
        self.assertIsNone(self.con.execute("SELECT name FROM sqlite_master WHERE name='test_extra'").fetchone())
        self.assertEqual(self.con.execute('SELECT count(*) FROM oportunidade').fetchone()[0],1)
        broken.write_text('CREATE TABLE test_extra(id INTEGER);\n',encoding='utf-8')
        self.assertEqual(migrate(self.con,directory),[next_version])
        verify_schema(self.con,directory)
        broken.write_text('-- altered checksum\nCREATE TABLE test_extra(id INTEGER);\n',encoding='utf-8')
        with self.assertRaises(Conflict):verify_schema(self.con,directory)

    def test_malformed_batches_return_input_error(self):
        for ops in [[None],[{'entity':'oportunidade','op':'create','data':[]}],
                    [{'entity':'rodada','op':'create','data':{'chave_origem':{'$ref':7}}}]]:
            with self.assertRaises(InvalidInput):self.store.batch(ops)

    def test_sql_revision_integrity_and_snapshot(self):
        round_=self.create('rodada',{'chave_origem':'round','tipo_busca':'manual'})
        source=self.create('fonte',{'tipo':'anuncio','provedor':'test','chave_normalizada':'source'})
        obs=self.create('observacao_fonte',{'chave_observacao':'o','fonte_id':source['id'],'rodada_id':round_['id']})
        op1,op2=self.opportunity('1'),self.opportunity('2')
        revision=self.create('revisao_anuncio',{'oportunidade_id':op1['id'],'observacao_principal_id':obs['id'],'titulo':'Vaga'})
        with self.assertRaises(sqlite3.IntegrityError):
            self.con.execute("INSERT INTO avaliacao(chave_avaliacao,versao,hash_conteudo,oportunidade_id,revisao_id,rodada_id,estado,justificativa) VALUES('bad',1,?, ?,?,?,'completa','x')",('a'*64,op2['id'],revision['id'],round_['id']))
        self.store.batch([{'op':'update','entity':'revisao_anuncio','key':revision['id'],'expected_version':1,'data':{'consolidado':1}}])
        with self.assertRaises(Conflict):
            self.store.batch([{'op':'update','entity':'revisao_anuncio','key':revision['id'],'expected_version':2,'data':{'titulo':'Alterado'}}])

    def test_nullable_suggestion_reuse_and_cli(self):
        rd=self.create('rodada',{'chave_origem':'r','tipo_busca':'manual'})
        payload={'chave_sugestao':'tip','rodada_id':rd['id'],'tipo':'verificar_informacao','acao_sugerida':'Confirmar condições'}
        tip=self.create('sugestao_melhoria',payload)
        self.assertEqual(tip['id'],self.create('sugestao_melhoria',payload)['id'])
        process=subprocess.run([sys.executable,'-m','jobsearch','--db',str(self.path),'--json','get','sugestao_melhoria','--key',str(tip['id'])],capture_output=True,encoding='utf-8')
        self.assertEqual(process.returncode,0,process.stderr)
        self.assertEqual(json.loads(process.stdout)['data']['id'],tip['id'])


if __name__=='__main__':
    unittest.main()
