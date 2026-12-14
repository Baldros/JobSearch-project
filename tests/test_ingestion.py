from __future__ import annotations

import copy
import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from jobsearch.core import IntegrityError, digest
from jobsearch.db.connection import initialize, open_database, check
from jobsearch.db.store import TABLES
from jobsearch.legacy.load import load_bundle, semantic_bundle
from jobsearch.legacy.prepare import Preparer, conditions


def fixture() -> dict:
    return {'format':'jobsearch.report.v1', 'preparador':'test',
        'rodada':{'chave_origem':'fixture:round-1','tipo_busca':'manual'},
        'relatorio':{'titulo':'Rodada de teste','sintese':'Busca documentada','cobertura_participantes':'completa'},
        'resumo':{'novas':1,'avaliacoes_completas':1},
        'participantes':[{'chave':'one','identificadores':[{'provedor':'test','escopo':'global','valor':'1'}],
            'fontes':[{'url':'https://example.org/jobs/1','tipo':'anuncio','observada_em':'2026-12-13'}],
            'revisao':{'titulo':'Backend','grupos_requisitos':[{'operador':'qualquer','importancia':'essencial',
                'requisitos':[{'enunciado':'Python'},{'enunciado':'Java'}]}],
                'remuneracoes':[{'moeda':'USD','periodicidade':'mes','minimo_minor':123456,'texto_fonte':'USD 1.234,56/mês'}]},
            'item':{'nova_na_rodada':1},
            'avaliacao':{'chave_avaliacao':'fixture:a1','estado':'completa','elegibilidade':'condicional',
                'justificativa':'Requisito Python tem evidência; Java permanece desconhecido.',
                'evidencias':[{'tipo':'codigo','descricao_observada':'API documentada'}],
                'resultados':[{'grupo':0,'requisito':0,'conclusao':'suporte','fundamentacao':'Código citado',
                    'evidencias':[{'tipo':'codigo','descricao_observada':'API Python'}]},
                    {'grupo':0,'requisito':1,'conclusao':'desconhecido','fundamentacao':'Sem pareamento explícito'}],
                'sugestoes':[{'chave_sugestao':'fixture:tip','tipo':'verificar_informacao','acao_sugerida':'Confirmar vínculo'}]}}]}


class IngestionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'test.sqlite3'
        initialize(self.path)
        self.con=open_database(self.path)

    def tearDown(self):
        self.con.close()
        self.temp.cleanup()

    def counts(self):
        return {t:self.con.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in TABLES}

    def test_complete_report_replay_and_provenance_only_changes(self):
        bundle=fixture();load_bundle(self.con,bundle);before=self.counts()
        modified=copy.deepcopy(bundle);modified['preparador']='2.0'
        modified['proveniencia']=[{'arquivo':'copy.md','sha256':'a'*64,'secoes_incluidas':'all','formato':'md'}]
        modified['participantes'][0]['revisao']['_origem']={'arquivo':'copy.md','localizador':'new label'}
        self.assertEqual(load_bundle(self.con,modified)['action'],'reused')
        self.assertEqual(before,self.counts())
        self.assertEqual(before['resultado_requisito'],2)
        self.assertEqual(self.con.execute('SELECT minimo_minor FROM remuneracao').fetchone()[0],123456)
        self.assertTrue(check(self.con)['ok'])

    def test_new_source_versions_only_report_and_substantive_change_preserves_old(self):
        bundle=fixture();load_bundle(self.con,bundle)
        bundle['participantes'][0]['fontes'].append({'url':'https://example.org/jobs/other','tipo':'anuncio'})
        load_bundle(self.con,bundle)
        counts=self.counts()
        self.assertEqual((counts['oportunidade'],counts['revisao_anuncio'],counts['avaliacao'],counts['sugestao_melhoria'],counts['relatorio']),(1,1,1,1,2))
        bundle['participantes'][0]['revisao']['titulo']='Backend atualizado'
        bundle['participantes'][0]['avaliacao']['sugestoes'][0]['acao_sugerida']='Confirmar vínculo e horário'
        load_bundle(self.con,bundle)
        self.assertEqual(self.counts()['avaliacao'],2)
        self.assertEqual(self.counts()['sugestao_melhoria'],2)
        self.assertEqual(self.con.execute('SELECT titulo FROM revisao_anuncio ORDER BY id').fetchone()[0],'Backend')
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_resultados_requisitos WHERE relatorio_id=1').fetchone()[0],2)

    def test_new_round_references_old_assessment_without_new_assessment_or_tip(self):
        bundle=fixture();load_bundle(self.con,bundle)
        old=dict(self.con.execute('SELECT * FROM avaliacao').fetchone())
        tip=dict(self.con.execute('SELECT * FROM sugestao_melhoria').fetchone())
        bundle['rodada']['chave_origem']='fixture:round-2'
        person=bundle['participantes'][0];person.pop('avaliacao');person['item']['nova_na_rodada']=0
        person['avaliacao_referenciada']={k:old[k] for k in ('chave_avaliacao','hash_conteudo')}
        bundle['sugestoes_referenciadas']=[{k:tip[k] for k in ('chave_sugestao','hash_conteudo')}]
        load_bundle(self.con,bundle)
        self.assertEqual(self.counts()['avaliacao'],1)
        self.assertEqual(self.counts()['sugestao_melhoria'],1)
        self.assertEqual(self.counts()['relatorio_sugestao'],2)
        self.assertEqual(self.con.execute('SELECT completas_identificadas FROM v_cobertura_novas WHERE relatorio_id=2').fetchone()[0],0)

    def test_invalid_result_rolls_back_every_domain_row_and_receipt(self):
        bundle=fixture();bundle['participantes'][0]['avaliacao']['resultados'][0]['conclusao']='inventado'
        with self.assertRaises(IntegrityError):load_bundle(self.con,bundle)
        self.assertTrue(all(v==0 for v in self.counts().values()))
        self.assertEqual(self.con.execute('SELECT count(*) FROM operation_receipt').fetchone()[0],0)

    def test_concurrent_import_same_input(self):
        def run(_):
            con=open_database(self.path)
            try:return load_bundle(con,fixture())['action']
            finally:con.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(run,range(2))),['created','reused'])
        self.assertEqual(self.counts()['relatorio'],1)

    def test_actual_13_december_acceptance_and_excluded_application_sections(self):
        root=Path(__file__).resolve().parents[1]
        prep=Preparer(root)
        bundle=prep.report(root/'oportunidades/execucoes/2026-12-13-email.md','2026-12-13','email')
        load_bundle(self.con,bundle)
        row=dict(self.con.execute('SELECT * FROM v_cobertura_novas').fetchone())
        self.assertEqual((row['novas_identificadas'],row['novas_avaliadas'],row['retomadas_avaliadas'],row['completas_identificadas']),(17,6,2,8))
        self.assertAlmostEqual(row['taxa_avaliacao_novas'],6/17)
        self.assertGreater(self.con.execute('SELECT count(*) FROM evidencia WHERE sha IS NOT NULL').fetchone()[0],0)
        body=json.dumps(semantic_bundle(bundle),ensure_ascii=False)
        self.assertNotIn('MOZ1595',body)
        self.assertNotIn('Pretensão R$ 9.000',body)

    def test_money_unknown_period_and_no_offer_from_application(self):
        data=conditions('**Condições:** Remoto; bolsa BRL1.500 e internet BRL100, periodicidades não explícitas.')
        self.assertEqual([r['minimo_minor'] for r in data['remuneracoes']],[150000,10000])
        self.assertTrue(all(r['periodicidade'] is None for r in data['remuneracoes']))
        self.assertNotIn('remuneracoes',conditions('**Condições:** Pretensão USD 3.000/mês no formulário não é oferta.'))

    def test_frozen_children_and_pending_description_without_assessment(self):
        bundle=fixture();person=bundle['participantes'][0]
        person.pop('avaliacao');person['item']['tratamento']='pendente'
        load_bundle(self.con,bundle)
        self.assertEqual(self.counts()['avaliacao'],0)
        self.assertEqual(self.counts()['requisito'],2)
        with self.assertRaises(sqlite3.IntegrityError):
            self.con.execute("UPDATE requisito SET enunciado='Modified' WHERE id=1")
        with self.assertRaises(sqlite3.IntegrityError):
            self.con.execute("DELETE FROM item_relatorio WHERE relatorio_id=1")

    def test_documented_examples_are_executable_and_idempotent(self):
        root=Path(__file__).resolve().parents[1]
        from jobsearch.db.store import Store
        operations=json.loads((root/'docs/exemplos/batch.json').read_text(encoding='utf-8'))
        store=Store(self.con)
        result=store.batch(operations,'example')
        self.assertEqual(result,store.batch(operations,'example'))
        bundle=json.loads((root/'docs/exemplos/relatorio.report.json').read_text(encoding='utf-8'))
        load_bundle(self.con,bundle)
        self.assertEqual(load_bundle(self.con,bundle)['action'],'reused')


if __name__=='__main__':unittest.main()
