"""Regression boundaries for application details, not application state changes."""
import tempfile
import unittest
from pathlib import Path

from jobsearch.core import Conflict, IntegrityError, InvalidInput
from jobsearch.db.connection import initialize, open_database
from jobsearch.db.store import Store


class DetailTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)/'test.sqlite3'
        initialize(self.path)
        self.con = open_database(self.path)
        self.store = Store(self.con)
        self.app = self.store.batch([
            {'op':'create','entity':'oportunidade','as':'o','data':{
                'identificadores':[{'provedor':'test','escopo':'test','valor':'one'}]}},
            {'op':'create','entity':'candidatura','data':{'oportunidade_id':{'$ref':'o.id'}}}
        ])['results'][-1]['row']

    def tearDown(self):
        self.con.close()
        self.temp.cleanup()

    def operation(self, **extra):
        return {'op':'create','entity':'pretensao_candidatura','data':{
            'candidatura_id':self.app['id'],'chave_registro':'inicial','moeda':'BRL',
            'periodicidade':'mes','minimo_minor':900000,'maximo_minor':900000,
            'estado':'preenchido','texto_original':'Pretensão CLT R$ 9.000/mês',**extra}}

    def test_retry_version_and_no_offer_or_state_mutation(self):
        operation = self.operation()
        first = self.store.batch([operation], 'first')['results'][0]['row']
        self.assertEqual(self.store.batch([operation], 'retry')['results'][0]['row']['id'], first['id'])
        second = self.store.batch([self.operation(minimo_minor=1000000,maximo_minor=None)])['results'][0]['row']
        self.assertEqual(second['versao'],2)
        self.assertEqual(self.store.list('v_pretensao_candidatura_atual')['rows'][0]['id'],second['id'])
        self.assertEqual(self.store.get('candidatura',self.app['id']),self.app)
        self.assertEqual(self.store.list('proposta')['rows'],[])
        with self.assertRaises(Conflict):
            self.store.batch([{'op':'update','entity':'pretensao_candidatura','key':first['id'],
                'expected_version':first['row_version'],'data':{'minimo_minor':1}}])

    def test_invalid_range_rolls_back_whole_batch(self):
        with self.assertRaises(IntegrityError):
            self.store.batch([self.operation(),self.operation(chave_registro='invalid',maximo_minor=1)],'rollback')
        self.assertEqual(self.store.list('pretensao_candidatura')['rows'],[])
        self.assertIsNone(self.con.execute("SELECT 1 FROM operation_receipt WHERE operation_key='rollback'").fetchone())

    def test_unknown_period_and_floor_remain_unknown(self):
        row=self.store.batch([self.operation(periodicidade=None,maximo_minor=None)])['results'][0]['row']
        self.assertIsNone(row['maximo_minor'])
        self.assertIsNone(row['periodicidade'])

    def test_authentication_url_and_date_precision_rejected(self):
        with self.assertRaises(InvalidInput):
            self.store.batch([{'op':'create','entity':'link_candidatura','data':{
                'candidatura_id':self.app['id'],'chave_registro':'login','texto_original':'login',
                'url':'https://example.com/magic-link?token=secret','finalidade':'acompanhamento'}}])
        with self.assertRaises(InvalidInput):
            self.store.batch([self.operation(registrada_em='2026-12-11')])

    def test_reader_negation_and_floor(self):
        from jobsearch.legacy.prepare import conditions, classify
        self.assertNotEqual(conditions('Condições: Auxílio home office é benefício, não confirmação de remoto.').get('modalidade'),'remoto')
        self.assertEqual(conditions('Condições: Remoto com evento presencial mensal.')['modalidade'],'remoto')
        wage=conditions('Condições: CLT, a partir de BRL9.000, periodicidade não explícita.')['remuneracoes'][0]
        self.assertEqual(wage['minimo_minor'],900000)
        self.assertIsNone(wage['maximo_minor'])
        self.assertIsNone(wage['periodicidade'])
        self.assertEqual(classify('Prioridade nesta rodada: **alta**.')['prioridade'],'alta')
