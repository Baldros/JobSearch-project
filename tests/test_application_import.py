from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from tests import test_applications as support
from jobsearch.applications.load import FORMAT,load_bundle
from jobsearch.applications.prepare import prepare_project
from jobsearch.core import InvalidInput
from jobsearch.db.store import TABLES


def sample():
    return {'format':FORMAT,'registros':[{'identificadores':[{'provedor':'test','escopo':'import','valor':'1'}],
        'site':{'url':'https://portal.example/'},'eventos':[{'chave_evento':'sent','tipo':'envio_confirmado',
        'etapa':{'chave_etapa':'aplicado','nome':'aplicado','classe':'aplicado'},'resultado':'em_andamento',
        'ocorrido_em':'2026-12-13','precisao_data':'dia','observacoes':[{'produtor':'manual','escopo':'test',
            'chave_origem':'first','trecho':'Envio confirmado pelo usuário.'}]}]}]}


class ApplicationImportTests(unittest.TestCase):
    setUp=support.ApplicationTests.setUp
    tearDown=support.ApplicationTests.tearDown
    def counts(self):
        return {t:self.con.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in TABLES}

    def test_import_replay_provenance_only_and_another_confirmation(self):
        b=sample();load_bundle(self.con,b);before=self.counts()
        c=copy.deepcopy(b);c['preparador']='different';c['manifesto']=[];c['warnings']=['different']
        self.assertEqual(load_bundle(self.con,c)['action'],'reused');self.assertEqual(before,self.counts())
        c['registros'][0]['eventos'][0]['observacoes'].append({'produtor':'gmail','escopo':'account','chave_origem':'message','trecho':'Confirma o envio anterior.'})
        load_bundle(self.con,c)
        self.assertEqual(self.counts()['evento_candidatura'],1)
        self.assertEqual(self.counts()['observacao_candidatura'],2)
        self.assertEqual(self.counts()['evento_observacao'],2)

    def test_conflicting_fact_is_pending_not_another_event(self):
        b=sample();load_bundle(self.con,b)
        b['registros'][0]['eventos'][0]['resultado']='reprovado'
        b['registros'][0]['eventos'][0]['observacoes']=[{'produtor':'gmail','escopo':'account','chave_origem':'conflict','trecho':'Status contraditório, sem identidade resolvida.'}]
        result=load_bundle(self.con,b)
        self.assertEqual(len(result['conflitos']),1)
        self.assertEqual(self.counts()['evento_candidatura'],1)
        self.assertEqual(self.store.get('candidatura',1)['resultado'],'em_andamento')
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_observacoes_pendentes').fetchone()[0],1)

    def test_offer_observations_versioning_and_replay(self):
        b=sample();p={'chave_proposta':'offer','descricao':'Oferta inicial','condicoes':[
            {'chave_condicao':'salary','tipo':'remuneracao','descricao':'Monthly USD salary','moeda':'USD','periodicidade':'mes','minimo_minor':234567},
            {'chave_condicao':'health','tipo':'beneficio','descricao':'Plano de saúde, valor não informado'}],
            'observacoes':[{'produtor':'manual','escopo':'test','chave_origem':'offer1','trecho':'Oferta recebida, com salário e plano de saúde.'}]}
        b['registros'][0]['propostas']=[p];load_bundle(self.con,b)
        self.assertEqual(self.con.execute("SELECT count(*) FROM evento_candidatura WHERE tipo='proposta_recebida'").fetchone()[0],1)
        self.assertEqual(load_bundle(self.con,b)['action'],'reused')
        p['condicoes'][0]['minimo_minor']=345678;p['descricao']='Revised'
        load_bundle(self.con,b)
        self.assertEqual(self.counts()['proposta'],2)
        self.assertEqual(self.con.execute('SELECT minimo_minor FROM v_propostas WHERE versao_vigente=1 AND tipo=\'remuneracao\'').fetchone()[0],345678)
        self.assertEqual(self.store.get('candidatura',1)['resultado'],'em_andamento')

    def test_actual_corpus_dates_pending_and_no_invented_offer(self):
        root=Path(__file__).resolve().parents[1];target=Path(self.temp.name)/'prepared.json'
        prepare_project(root,target);b=json.loads(target.read_text(encoding='utf-8'));result=load_bundle(self.con,b)
        self.assertFalse(result['conflitos'])
        def view(key):
            return dict(self.con.execute("SELECT v.* FROM v_candidaturas v JOIN identificador_oportunidade i ON i.oportunidade_id=v.oportunidade_id WHERE i.provedor='legado' AND i.valor=?",(key,)).fetchone())
        self.assertEqual(view('linkedin-4297221231')['resultado'],'reprovado')
        self.assertIsNone(view('linkedin-4297221231')['motivo'])
        self.assertEqual(view('linkedin-4501384832')['etapa'],'teste online obrigatorio')
        self.assertEqual(view('linkedin-4466580963')['situacao_envio'],'aplicado')
        for key in ('linkedin-4466580963','linkedin-4501525590'):
            app_id=view(key)['candidatura_id']
            confirmed=list(self.con.execute("SELECT * FROM v_historico_candidatura WHERE candidatura_id=? AND tipo='envio_confirmado'",(app_id,)))
            self.assertEqual(len(confirmed),1)
            self.assertEqual(confirmed[0]['fontes'],2)
        self.assertEqual(view('linkedin-4500095205')['situacao_envio'],'nao_informado')
        self.assertEqual(view('linkedin-4498355211')['situacao_envio'],'nao_informado')
        self.assertEqual(view('linkedin-4494696802')['situacao_envio'],'aplicado')
        self.assertIsNone(view('linkedin-4500229925')['ocorrido_em'])
        self.assertEqual(self.counts()['proposta'],0)
        before=self.counts();self.assertEqual(load_bundle(self.con,b)['action'],'reused');self.assertEqual(before,self.counts())
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_observacoes_pendentes').fetchone()[0],1)
        self.assertGreater(self.con.execute('SELECT count(*) FROM observacao_candidatura WHERE item_importacao_id IS NOT NULL').fetchone()[0],0)

    def test_invalid_contract_rolls_back(self):
        b=sample();b['registros'][0]['eventos'][0]['observacoes'][0].pop('produtor')
        from jobsearch.core import IntegrityError
        with self.assertRaises(IntegrityError):load_bundle(self.con,b)
        self.assertEqual(self.counts()['candidatura'],0)

    def test_known_metadata_enrichment_and_conflict_preservation(self):
        b=sample();load_bundle(self.con,b)
        b['registros'][0]['candidatura']={'protocolo':'ABC','escopo_protocolo':'portal.example'}
        b['registros'][0]['site']['user']='dummy'
        load_bundle(self.con,b)
        self.assertEqual(self.store.get('candidatura',1)['protocolo'],'ABC')
        b['registros'][0]['candidatura']['protocolo']='DIFFERENT'
        b['registros'][0]['site']['user']='other'
        result=load_bundle(self.con,b)
        self.assertEqual(len(result['conflitos']),2)
        self.assertEqual(self.store.get('candidatura',1)['protocolo'],'ABC')
        self.assertEqual(self.store.get('site','https://portal.example/')['user'],'dummy')

    def test_rectifying_older_history_does_not_replace_later_current_state(self):
        b=sample();load_bundle(self.con,b)
        interview=copy.deepcopy(b['registros'][0]['eventos'][0])
        interview.update(chave_evento='interview',tipo='entrevista',ocorrido_em='2026-12-14',
            etapa={'chave_etapa':'entrevista','nome':'entrevista','classe':'interna'})
        interview['observacoes']=[{'produtor':'manual','escopo':'test','chave_origem':'interview','trecho':'Entrevista confirmada.'}]
        b['registros'][0]['eventos'].append(interview);load_bundle(self.con,b)
        current=self.store.get('candidatura',1)['evento_atual_id']
        correction=copy.deepcopy(b['registros'][0]['eventos'][0])
        correction.update(chave_evento='sent-corrected',retifica_chave_evento='sent',ocorrido_em=None,
            precisao_data='desconhecida',adocao_explicita=1,justificativa='Data do envio anterior não confirmada.')
        correction['observacoes']=[{'produtor':'manual','escopo':'test','chave_origem':'correction','trecho':'Retificação da data histórica.'}]
        b['registros'][0]['eventos']=[correction];load_bundle(self.con,b)
        self.assertEqual(self.store.get('candidatura',1)['evento_atual_id'],current)
