from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from jobsearch.core import Conflict, IntegrityError, InvalidInput
from jobsearch.db.connection import initialize, open_database, check
from jobsearch.db.store import Store


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'applications.sqlite3'
        initialize(self.path)
        self.con=open_database(self.path)
        self.store=Store(self.con)

    def tearDown(self):
        self.con.close();self.temp.cleanup()

    def create(self,entity,data):
        return self.store.batch([{'op':'create','entity':entity,'data':data}])['results'][0]['row']

    def update(self,entity,row,data):
        return self.store.batch([{'op':'update','entity':entity,'key':row['id'],
            'expected_version':row['row_version'],'data':data}])['results'][0]['row']

    def process(self,key='1'):
        op=self.create('oportunidade',{'identificadores':[{'provedor':'test','escopo':'applications','valor':key}]})
        app=self.create('candidatura',{'oportunidade_id':op['id']})
        return app

    def event(self,app,key,day='2026-12-13',*,stage='aplicado',result='em_andamento',adopt=True,**extra):
        stage_row=self.create('etapa_candidatura',{'candidatura_id':app['id'],'chave_etapa':stage,
             'nome':stage,'classe':stage if stage in ('oportunidade','aplicado','encerrado') else 'interna'})
        ops=[{'op':'create','entity':'evento_candidatura','as':'e','data':dict(candidatura_id=app['id'],
                 chave_evento=key,tipo='mudanca',etapa_id=stage_row['id'],resultado=result,
                 ocorrido_em=day,precisao_data='dia' if day else 'desconhecida',**extra)},
             {'op':'create','entity':'observacao_candidatura','as':'o','data':{'produtor':'test','escopo':'manual','chave_origem':key,'trecho':'Fato '+key}},
             {'op':'create','entity':'evento_observacao','data':{'evento_id':{'$ref':'e.id'},'observacao_id':{'$ref':'o.id'}}},
             {'op':'update','entity':'evento_candidatura','key':{'$ref':'e.id'},'expected_version':1,'data':{'consolidado':1}}]
        if adopt and not extra.get('retifica_evento_id'):
            current=self.store.get('candidatura',app['id'])
            ops.append({'op':'update','entity':'candidatura','key':app['id'],'expected_version':current['row_version'],
                 'data':{'evento_atual_id':{'$ref':'e.id'},'etapa_atual_id':stage_row['id'],'resultado':result,'motivo':extra.get('motivo')}})
        response=self.store.batch(ops,'event:'+str(app['id'])+':'+key)
        return response['results'][0]['row'],ops

    def test_site_multiple_opportunities_nullable_and_login_url(self):
        site=self.create('site',{'url':'https://PORTAL.example/login?company=one&utm_source=mail','user':None,'password':None,'description':'Cadastro por LinkedIn'})
        self.assertEqual(site['url'],'https://portal.example/login?company=one')
        for key in ('1','2'):
            self.create('oportunidade',{'site_url':site['url'],'identificadores':[{'provedor':'test','escopo':'site','valor':key}]})
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_sites_oportunidades').fetchone()[0],2)
        self.assertEqual(self.con.execute('SELECT count(*) FROM site').fetchone()[0],1)
        with self.assertRaises(IntegrityError):
            self.store.batch([{'op':'delete','entity':'site','key':site['url'],'expected_version':1}])
        with self.assertRaises(InvalidInput):self.create('site',{'url':'https://portal.example/login?token=secret'})

    def test_one_process_per_opportunity_and_unknown_is_not_unapplied(self):
        app=self.process()
        self.assertEqual(app['id'],self.create('candidatura',{'oportunidade_id':app['oportunidade_id']})['id'])
        self.assertEqual(dict(self.con.execute('SELECT * FROM v_candidaturas').fetchone())['situacao_envio'],'nao_informado')
        with self.assertRaises(IntegrityError):self.update('candidatura',app,{'resultado':'contratado'})

    def test_retry_other_confirmation_and_repeated_stage(self):
        app=self.process();event,ops=self.event(app,'sent')
        self.store.batch(ops,'event:1:sent')
        obs=self.create('observacao_candidatura',{'produtor':'gmail','escopo':'account','chave_origem':'message1','trecho':'Confirma o mesmo envio'})
        self.create('evento_observacao',{'evento_id':event['id'],'observacao_id':obs['id']})
        self.assertEqual(self.con.execute('SELECT count(*) FROM evento_candidatura').fetchone()[0],1)
        self.assertEqual(self.con.execute('SELECT fontes FROM v_historico_candidatura').fetchone()[0],2)
        self.event(app,'interview1','2026-12-14',stage='entrevista')
        self.event(app,'interview2','2026-12-15',stage='entrevista')
        self.assertEqual(self.con.execute('SELECT count(*) FROM etapa_candidatura').fetchone()[0],2)
        self.assertEqual(self.con.execute('SELECT count(*) FROM evento_candidatura').fetchone()[0],3)
        self.assertEqual(self.con.execute('SELECT situacao_envio FROM v_candidaturas').fetchone()[0],'aplicado')

    def test_old_event_and_unknown_order_do_not_regress(self):
        app=self.process();self.event(app,'current','2026-12-14',stage='entrevista')
        before=self.store.get('candidatura',app['id'])
        with self.assertRaises(IntegrityError):self.event(app,'older','2026-12-13')
        self.event(app,'older','2026-12-13',adopt=False)
        with self.assertRaises(IntegrityError):self.event(app,'unknown',None)
        self.assertEqual(before,self.store.get('candidatura',app['id']))
        self.assertEqual(self.con.execute('SELECT count(*) FROM evento_candidatura').fetchone()[0],2)

    def test_full_state_required_and_old_explicit_requires_correction(self):
        app=self.process();self.event(app,'now','2026-12-14')
        with self.assertRaises(IntegrityError):
            self.event(app,'old','2026-12-12',adocao_explicita=1,justificativa='Cannot silently regress')
        with self.assertRaises(IntegrityError):self.create('evento_candidatura',{'candidatura_id':app['id'],'chave_evento':'incomplete','tipo':'change'})

    def test_rectification_chain_preserves_history_and_adopts_current(self):
        app=self.process();first,_=self.event(app,'sent')
        second,_=self.event(app,'correct1','2026-12-12',retifica_evento_id=first['id'],adocao_explicita=1,justificativa='Data corrigida pela fonte')
        third,_=self.event(app,'correct2','2026-12-11',retifica_evento_id=second['id'],adocao_explicita=1,justificativa='Nova correção expressa')
        self.assertEqual(self.store.get('candidatura',app['id'])['evento_atual_id'],third['id'])
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_eventos_efetivos').fetchone()[0],1)
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_historico_candidatura').fetchone()[0],3)
        with self.assertRaises(sqlite3.IntegrityError):self.con.execute('UPDATE evento_candidatura SET retifica_evento_id=id WHERE id=?',(third['id'],))
        another=self.process('2')
        with self.assertRaises(IntegrityError):self.event(another,'cross',retifica_evento_id=third['id'],adocao_explicita=1,justificativa='wrong process')

    def test_proposals_exact_money_and_frozen_children(self):
        app=self.process()
        def proposal(description):
            p=self.create('proposta',{'candidatura_id':app['id'],'chave_proposta':'offer1','descricao':description})
            self.create('condicao_proposta',{'proposta_id':p['id'],'chave_condicao':'salary','tipo':'remuneracao','descricao':'USD 1,234.56 per month','moeda':'USD','periodicidade':'mes','minimo_minor':123456})
            return self.update('proposta',p,{'consolidado':1})
        first=proposal('Initial');second=proposal('Revised')
        self.assertEqual(second['versao'],2)
        self.assertEqual(self.con.execute('SELECT minimo_minor FROM v_propostas WHERE versao_vigente=1').fetchone()[0],123456)
        for cmd in ['UPDATE condicao_proposta SET minimo_minor=0 WHERE proposta_id=1','DELETE FROM condicao_proposta WHERE proposta_id=1',"INSERT INTO condicao_proposta(proposta_id,chave_condicao,tipo,descricao) VALUES(1,'bonus','bonus','x')"]:
            with self.assertRaises(sqlite3.IntegrityError):self.con.execute(cmd)
        e,_=self.event(app,'accept','2026-12-14',proposta_id=second['id'])
        self.assertEqual(self.con.execute('SELECT proposta_recebida FROM v_candidaturas').fetchone()[0],1)
        with self.assertRaises(sqlite3.IntegrityError):self.con.execute("UPDATE candidatura SET resultado='contratado' WHERE id=1")

    def test_event_sources_and_stage_are_guarded(self):
        app=self.process();ev,_=self.event(app,'sent')
        with self.assertRaises(sqlite3.IntegrityError):self.con.execute("UPDATE etapa_candidatura SET classe='encerrado' WHERE id=1")
        with self.assertRaises(sqlite3.IntegrityError):self.con.execute("DELETE FROM evento_observacao WHERE evento_id=?",(ev['id'],))
        other=self.process('2');stage=self.create('etapa_candidatura',{'candidatura_id':other['id'],'chave_etapa':'x','nome':'x','classe':'interna'})
        with self.assertRaises(IntegrityError):self.create('evento_candidatura',{'candidatura_id':app['id'],'chave_evento':'wrong','tipo':'x','etapa_id':stage['id'],'resultado':'em_andamento'})
        pending=self.create('observacao_candidatura',{'produtor':'gmail','escopo':'a','chave_origem':'unidentified','trecho':'Aviso genérico','situacao_associacao':'conflito'})
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_observacoes_pendentes').fetchone()[0],1)
        with self.assertRaises(Conflict):self.create('observacao_candidatura',{'produtor':'gmail','escopo':'a','chave_origem':'unidentified','trecho':'Different'})

    def test_concurrent_stale_adoption_is_atomic(self):
        app=self.process();self.event(app,'sent')
        current=self.store.get('candidatura',app['id'])
        # Same version captured by two writers; only one may commit its new event.
        def writer(key):
            con=open_database(self.path);store=Store(con)
            try:
                source={'produtor':'test','escopo':'race','chave_origem':key,'trecho':key}
                ops=[{'op':'create','entity':'observacao_candidatura','as':'o','data':source},
                     {'op':'create','entity':'evento_candidatura','as':'e','data':{'candidatura_id':app['id'],'chave_evento':key,'tipo':'change','etapa_id':1,'resultado':'em_andamento','ocorrido_em':'2026-12-15','precisao_data':'dia'}},
                     {'op':'create','entity':'evento_observacao','data':{'evento_id':{'$ref':'e.id'},'observacao_id':{'$ref':'o.id'}}},
                     {'op':'update','entity':'evento_candidatura','key':{'$ref':'e.id'},'expected_version':1,'data':{'consolidado':1}},
                     {'op':'update','entity':'candidatura','key':app['id'],'expected_version':current['row_version'],'data':{'evento_atual_id':{'$ref':'e.id'},'etapa_atual_id':1,'resultado':'em_andamento','motivo':None}}]
                store.batch(ops,key);return 'ok'
            except Conflict:return 'conflict'
            finally:con.close()
        with ThreadPoolExecutor(max_workers=2) as pool:self.assertEqual(sorted(pool.map(writer,['race1','race2'])),['conflict','ok'])
        self.assertEqual(self.con.execute('SELECT count(*) FROM evento_candidatura').fetchone()[0],2)
        self.assertTrue(check(self.con)['ok'])

    def test_cli_json_and_explicit_null_credential_update(self):
        site=self.create('site',{'url':'https://example.org/','user':'demo','password':'dummy'})
        response=self.store.batch([{'op':'update','entity':'site','key':site['url'],'expected_version':1,'data':{'description':'Portal'}}])
        row=response['results'][0]['row'];self.assertEqual(row['password'],'dummy')
        self.store.batch([{'op':'update','entity':'site','key':site['url'],'expected_version':2,'data':{'password':None}}])
        proc=subprocess.run([sys.executable,'-m','jobsearch','--db',str(self.path),'--json','get','site','--key',json.dumps(site['url'])],capture_output=True,encoding='utf-8')
        self.assertEqual(proc.returncode,0,proc.stderr);self.assertIsNone(json.loads(proc.stdout)['data']['password'])

    def test_documented_manual_batches(self):
        root=Path(__file__).resolve().parents[1]
        def run(file,key):
            p=subprocess.run([sys.executable,'-m','jobsearch','--db',str(self.path),'--json','batch','--file',str(root/'docs/exemplos'/file),'--operation-key',key],capture_output=True,encoding='utf-8')
            self.assertEqual(p.returncode,0,p.stderr)
            return json.loads(p.stdout)
        first=run('candidatura-criar.batch.json','manual-create')
        self.assertEqual(first,run('candidatura-criar.batch.json','manual-create'))
        update=run('candidatura-atualizar.batch.json','manual-advance')
        self.assertEqual(update,run('candidatura-atualizar.batch.json','manual-advance'))
        self.assertEqual(self.con.execute('SELECT count(*) FROM site').fetchone()[0],1)
        self.assertEqual(self.con.execute('SELECT count(*) FROM oportunidade WHERE site_url IS NOT NULL').fetchone()[0],2)
        self.assertEqual(self.con.execute('SELECT etapa FROM v_candidaturas WHERE candidatura_id=1').fetchone()[0],'Entrevista com gestor')
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_historico_candidatura').fetchone()[0],2)


if __name__=='__main__':unittest.main()
