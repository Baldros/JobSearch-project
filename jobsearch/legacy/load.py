"""Load the reviewed report contract atomically and incrementally."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from jobsearch.core import Conflict, IntegrityError, InvalidInput, canonical, digest, dumps, normalize_url, now
from jobsearch.db.connection import backup, transaction
from jobsearch.db.store import Store, TABLES

FORMAT = 'jobsearch.report.v1'
PARSER_VERSION = '1.0.0'


def semantic_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    """Provenance/parser changes are not new facts or new report versions."""
    result=canonical(strip_metadata(bundle))
    people=result.get('participantes',[])
    people.sort(key=lambda p:p['chave'])
    for person in people:
        person['identificadores']=sorted(person['identificadores'],key=dumps)
        person['fontes']=sorted(person.get('fontes',[]),key=dumps)
    return result


def strip_metadata(value: Any) -> Any:
    if isinstance(value,dict):
        return {k:strip_metadata(v) for k,v in value.items() if k not in ('_origem','proveniencia','preparador','warnings')}
    if isinstance(value,list):
        return [strip_metadata(v) for v in value]
    return value


def validate_bundle(bundle: dict[str, Any]) -> None:
    if not isinstance(bundle,dict) or bundle.get('format') != FORMAT:
        raise InvalidInput(f"Formato normalizado esperado: {FORMAT}")
    if not isinstance(bundle.get('rodada'),dict) or not bundle['rodada'].get('chave_origem'):
        raise InvalidInput('Rodada exige chave_origem estável.')
    if not isinstance(bundle.get('relatorio'),dict) or not bundle['relatorio'].get('titulo'):
        raise InvalidInput('Relatório exige título e conteúdo.')
    participants=bundle.get('participantes')
    if not isinstance(participants,list):
        raise InvalidInput('participantes deve ser uma lista, mesmo quando parcial.')
    keys=set()
    for person in participants:
        if not person.get('chave') or not person.get('identificadores'):
            raise InvalidInput('Participante sem chave/identificadores. Revise a identificação antes da carga.')
        if person['chave'] in keys:
            raise InvalidInput('Participante repetido na entrada normalizada; consolide seus vínculos.')
        keys.add(person['chave'])
        if 'avaliacao' in person and 'avaliacao_referenciada' in person:
            raise InvalidInput('Use avaliação nova ou referência, nunca ambas.')
        if person.get('avaliacao') and not person['avaliacao'].get('chave_avaliacao'):
            raise InvalidInput('Análise exige chave_avaliacao estável.')
        for tip in person.get('avaliacao',{}).get('sugestoes',[]):
            if not tip.get('chave_sugestao'):
                raise InvalidInput('Dica exige chave_sugestao estável no contexto.')


class Loader:
    def __init__(self, connection: sqlite3.Connection, bundle: dict[str, Any]):
        self.con=connection
        self.store=Store(connection)
        self.bundle=bundle
        self.round_id=0
        self.report_id=0
        self.items: dict[str,int]={}
        self.tips: list[int]=[]

    def create(self,entity: str,data: dict[str,Any]) -> dict[str,Any]:
        return self.store._create(entity,data)['row']

    def freeze(self,entity: str,row: dict[str,Any]) -> None:
        if not row.get('consolidado'):
            self.store._update(entity,row['id'],{'consolidado':1},row['row_version'])

    def provenance(self,record: dict[str,Any]) -> dict[str,Any]:
        origin=record.get('_origem',{})
        item=self.items.get(origin.get('arquivo',''))
        return {'item_importacao_id':item,'localizador_origem':origin.get('localizador')} if item else {}

    def observation(self,source: dict[str,Any],fallback: str) -> dict[str,Any]:
        url=source.get('url')
        if url:
            url=normalize_url(url)
        kind=source.get('tipo','anuncio')
        host=urlsplit(url).hostname if url else None
        # A job URL remains an ad when cited as evidence in another assessment.
        if url and any(segment in urlsplit(url).path for segment in ('/jobs/','/vagas/','/job/')):
            kind='anuncio'
        elif host=='mail.google.com':
            kind='mensagem'
        elif host=='github.com':
            kind='codigo'
        provider=('gmail' if host=='mail.google.com' else 'linkedin' if host=='www.linkedin.com' else host) if url else source.get('provedor','legado')
        key=source.get('chave') or (f'url:{url}' if url else f'legado:{fallback}')
        row=self.create('fonte',{'tipo':kind,'provedor':provider,'chave_normalizada':key,'url_citavel':url,
                                 'escopo_identificacao':source.get('escopo')})
        facts={k:source.get(k) for k in ('observada_em','resultado_acesso','tipo_inspecao','alcance','informacao_relevante')}
        obs=self.create('observacao_fonte',{'fonte_id':row['id'],'rodada_id':self.round_id,
            'chave_observacao':source.get('chave_observacao') or digest({'source':key,**facts}),
            'observada_em':facts['observada_em'],'resultado_acesso':facts['resultado_acesso'] or 'nao_informado',
            'tipo_inspecao':facts['tipo_inspecao'],'alcance':facts['alcance'],'informacao_relevante':facts['informacao_relevante']})
        return obs

    def import_manifest(self,operation_hash: str) -> int:
        lot=self.create('lote_importacao',{'chave_origem':'bundle:'+operation_hash,'iniciado_em':now(),
            'versao_importador':self.bundle.get('preparador',PARSER_VERSION),'estado':'preparado',
            'recorte_importado':'fase1:relatorios_busca_e_avaliacoes'})
        for record in self.bundle.get('proveniencia',[]):
            data={'chave_origem':digest({'rodada':self.bundle['rodada']['chave_origem'],'sha':record['sha256'],
                                         'secoes':record['secoes_incluidas']}),
                  'lote_id':lot['id'],'caminho_original':record['arquivo'],'sha256':record['sha256'],
                  'secoes_incluidas':record['secoes_incluidas'],'formato_detectado':record['formato'],
                  'estado':'parcial' if record.get('parcial',True) else 'assimilado',
                  'resultado_assimilacao':record.get('nota','Conteúdo do recorte preservado; sem autorização de descarte automático.')}
            row=self.create('item_importacao',data)
            self.items[record['arquivo']]=row['id']
        return lot['id']

    def revision(self,person: dict[str,Any],op_id: int,obs_id: int) -> tuple[dict[str,Any] | None,dict[tuple[int,int],int]]:
        incoming=person.get('revisao')
        if not incoming:
            return None,{}
        excluded={'grupos_requisitos','remuneracoes','restricoes_geograficas','_origem'}
        scalar={k:v for k,v in incoming.items() if k not in excluded}
        content=strip_metadata({k:v for k,v in incoming.items() if k not in ('_origem','observada_em')})
        result=self.store._create('revisao_anuncio',dict(scalar,oportunidade_id=op_id,
            observacao_principal_id=obs_id,_conteudo=content,**self.provenance(incoming)))
        revision=result['row']
        mapping={}
        for gi,group in enumerate(incoming.get('grupos_requisitos',[])):
            group_row=self.create('grupo_requisito',{'revisao_id':revision['id'],'ordem':gi,
                'operador':group.get('operador','indeterminado'),'importancia':group.get('importancia','nao_informada'),
                '_conteudo':strip_metadata(group)})
            for qi,requirement in enumerate(group.get('requisitos',[])):
                row=self.create('requisito',{'grupo_id':group_row['id'],'observacao_fonte_id':obs_id,'ordem':qi,
                    'categoria':requirement.get('categoria','outro'),'enunciado':requirement['enunciado'],
                    '_conteudo':strip_metadata(requirement),**self.provenance(requirement)})
                mapping[(gi,qi)]=row['id']
                for topic in requirement.get('temas',[]):
                    theme=self.create('tema',{'codigo':topic['codigo'],'nome':topic['nome'],'categoria':topic.get('categoria','outro')})
                    self.create('requisito_tema',{'requisito_id':row['id'],'tema_id':theme['id'],
                        'criterio_classificacao':topic['criterio']})
        if result['action']=='created':
            for entity,key in [('remuneracao','remuneracoes'),('restricao_geografica','restricoes_geograficas')]:
                for declaration in incoming.get(key,[]):
                    self.create(entity,dict(declaration,revisao_id=revision['id'],observacao_fonte_id=obs_id))
        self.freeze('revisao_anuncio',revision)
        return revision,mapping

    def evidence(self,data: dict[str,Any],fallback: str,default_obs: int) -> int:
        source=data.get('fonte')
        obs=self.observation(source,fallback)['id'] if source else default_obs
        fields={k:v for k,v in data.items() if k not in ('fonte','_origem')}
        return self.create('evidencia',dict(fields,observacao_fonte_id=obs,**self.provenance(data)))['id']

    def assessment(self,person: dict[str,Any],op_id: int,revision: dict[str,Any] | None,
                   reqs: dict[tuple[int,int],int],obs_id: int) -> dict[str,Any] | None:
        reference=person.get('avaliacao_referenciada')
        if reference:
            candidates=list(self.con.execute('SELECT * FROM avaliacao WHERE chave_avaliacao=? AND hash_conteudo=?',
                                              (reference['chave_avaliacao'],reference['hash_conteudo'])))
            if len(candidates)!=1 or candidates[0]['oportunidade_id']!=op_id:
                raise Conflict('Avaliação referenciada não encontrada ou de outra oportunidade.')
            return dict(candidates[0])
        incoming=person.get('avaliacao')
        if not incoming:
            return None
        fields={k:v for k,v in incoming.items() if k not in ('evidencias','resultados','sugestoes','_origem')}
        semantic={'avaliacao':strip_metadata(incoming),
                  'revisao_hash':revision['hash_conteudo'] if revision else None}
        result=self.store._create('avaliacao',dict(fields,oportunidade_id=op_id,rodada_id=self.round_id,
            revisao_id=revision['id'] if revision else None,_conteudo=semantic,**self.provenance(incoming)))
        row=result['row']
        if result['action']=='created':
            for evidence in incoming.get('evidencias',[]):
                ev_id=self.evidence(evidence,person['chave'],obs_id)
                self.create('avaliacao_evidencia',{'avaliacao_id':row['id'],'evidencia_id':ev_id,
                    'justificativa':'Citação da avaliação; não implica pareamento automático com cada requisito.'})
            for outcome in incoming.get('resultados',[]):
                try:
                    requirement_id=reqs[(outcome['grupo'],outcome['requisito'])]
                except KeyError as exc:
                    raise InvalidInput('Resultado aponta para requisito ausente na revisão.') from exc
                data={k:v for k,v in outcome.items() if k not in ('grupo','requisito','evidencias')}
                paired=self.create('resultado_requisito',dict(data,avaliacao_id=row['id'],requisito_id=requirement_id))
                for ev in outcome.get('evidencias',[]):
                    ev_id=self.evidence(ev,person['chave'],obs_id)
                    self.create('resultado_evidencia',{'resultado_id':paired['id'],'evidencia_id':ev_id})
            self.freeze('avaliacao',row)
        for tip in incoming.get('sugestoes',[]):
            self.tip(tip,row['id'])
        return row

    def tip(self,incoming: dict[str,Any],assessment_id: int | None = None) -> int:
        fields={k:v for k,v in incoming.items() if k not in ('tema','_origem')}
        if incoming.get('tema'):
            fields['tema_id']=self.create('tema',incoming['tema'])['id']
        row=self.create('sugestao_melhoria',dict(fields,rodada_id=self.round_id,avaliacao_id=assessment_id,
            _conteudo=strip_metadata(incoming),**self.provenance(incoming)))
        self.freeze('sugestao_melhoria',row)
        self.tips.append(row['id'])
        return row['id']

    def run(self,operation_hash: str) -> dict[str,Any]:
        lot_id=self.import_manifest(operation_hash)
        round_=self.create('rodada',self.bundle['rodada'])
        self.round_id=round_['id']
        report_data=dict(self.bundle['relatorio'])
        report_hash=digest(semantic_bundle(self.bundle))
        existing=self.con.execute('SELECT * FROM relatorio WHERE rodada_id=? AND hash_conteudo=?',(self.round_id,report_hash)).fetchone()
        if existing:
            return {'relatorio_id':existing['id'],'rodada_id':self.round_id,'action':'reused'}
        summary=None
        if self.bundle.get('resumo'):
            data=self.bundle['resumo']
            summary=self.create('resumo_rodada',dict(data,rodada_id=self.round_id,_conteudo=data))
            self.freeze('resumo_rodada',summary)
        report=self.create('relatorio',dict(report_data,rodada_id=self.round_id,
            resumo_rodada_id=summary['id'] if summary else None,hash_conteudo=report_hash))
        self.report_id=report['id']
        participants={}
        for person in self.bundle['participantes']:
            opportunity=self.create('oportunidade',{'tipo':person.get('tipo','vaga'),
                'identificadores':person['identificadores']})
            op_id=opportunity['id']
            sources=person.get('fontes',[])
            if not sources:
                sources=[{'tipo':'relatorio_legado','provedor':'legado','informacao_relevante':person.get('revisao',{}).get('titulo',person['chave'])}]
            observations=[]
            for source in sources:
                obs=self.observation(source,self.bundle['rodada']['chave_origem']+':'+person['chave'])
                self.create('ocorrencia_oportunidade',{'oportunidade_id':op_id,'observacao_fonte_id':obs['id'],
                    'titulo_no_alerta':source.get('titulo'),'local_no_alerta':source.get('local'),
                    'papel_na_rodada':source.get('papel','desconhecido')})
                observations.append(obs['id'])
            revision,reqs=self.revision(person,op_id,observations[0])
            assessment=self.assessment(person,op_id,revision,reqs,observations[0])
            item=dict(person.get('item',{}),relatorio_id=self.report_id,oportunidade_id=op_id,
                revisao_id=revision['id'] if revision else None,avaliacao_id=assessment['id'] if assessment else None)
            item.setdefault('tratamento','avaliada' if assessment and assessment['estado']=='completa' else 'parcial' if assessment else 'pendente')
            self.create('item_relatorio',item)
            participants[person['chave']]=op_id
        for tip in self.bundle.get('sugestoes_rodada',[]):
            self.tip(tip)
        for reference in self.bundle.get('sugestoes_referenciadas',[]):
            row=self.con.execute('SELECT id FROM sugestao_melhoria WHERE chave_sugestao=? AND hash_conteudo=?',
                                 (reference['chave_sugestao'],reference['hash_conteudo'])).fetchone()
            if row is None:
                raise Conflict('Sugestão referenciada não encontrada.')
            self.tips.append(row['id'])
        for tip_id in dict.fromkeys(self.tips):
            self.create('relatorio_sugestao',{'relatorio_id':self.report_id,'sugestao_id':tip_id})
        for divergence in self.bundle.get('divergencias',[]):
            key=divergence['chave']
            row=self.create('divergencia_importacao',{'chave_divergencia':key,'lote_id':lot_id,
                'oportunidade_id':participants.get(divergence.get('participante','')),
                'tipo':divergence['tipo'],'descricao':divergence['descricao']})
            for declaration in divergence['declaracoes']:
                item_id=self.items.get(declaration['arquivo'])
                if item_id is None:
                    raise InvalidInput('Declaração divergente sem item de origem.')
                self.create('declaracao_divergente',{'chave_declaracao':digest({'key':key,'text':declaration['texto']}),
                    'divergencia_id':row['id'],'item_importacao_id':item_id,
                    'localizador_origem':declaration['localizador'],'declaracao':declaration['texto']})
        self.freeze('relatorio',report)
        self.store.validate()
        lot=self.store.get('lote_importacao',lot_id)
        self.store._update('lote_importacao',lot_id,{'estado':'parcial' if self.bundle.get('warnings') else 'concluido',
            'finalizado_em':now(),'conclusao':dumps({'warnings':self.bundle.get('warnings',[]),'relatorio_id':self.report_id})},lot['row_version'])
        return {'relatorio_id':self.report_id,'rodada_id':self.round_id,'action':'created',
                'participantes':len(participants),'warnings':len(self.bundle.get('warnings',[]))}


def load_bundle(con: sqlite3.Connection,bundle: dict[str,Any]) -> dict[str,Any]:
    validate_bundle(bundle)
    signature=digest(semantic_bundle(bundle))
    operation_key='ingest:'+signature
    try:
        with transaction(con):
            receipt=con.execute('SELECT * FROM operation_receipt WHERE operation_key=?',(operation_key,)).fetchone()
            if receipt:
                if receipt['payload_hash']!=signature:
                    raise Conflict('Recibo inconsistente.')
                result=json.loads(receipt['result_json'])
                return dict(result,action='reused')
            result=Loader(con,bundle).run(signature)
            con.execute('INSERT INTO operation_receipt VALUES(?,?,?,?)',(operation_key,signature,dumps(result),now()))
            return result
    except sqlite3.IntegrityError as exc:
        raise IntegrityError(str(exc)) from exc


def load_directory(con: sqlite3.Connection,directory: Path, *, backup_directory: Path | None = None) -> list[dict[str,Any]]:
    results=[]
    paths=sorted(directory.glob('*.report.json'))
    if not paths:
        raise InvalidInput('Diretório sem entradas *.report.json.')
    bundles=[json.loads(p.read_text(encoding='utf-8-sig')) for p in paths]
    for bundle in bundles:
        validate_bundle(bundle)
    # A pre-import backup is created once, only if any report is actually new.
    pending=any(not con.execute('SELECT 1 FROM operation_receipt WHERE operation_key=?',
                               ('ingest:'+digest(semantic_bundle(b)),)).fetchone() for b in bundles)
    if pending and backup_directory is not None:
        backup(con,backup_directory/f'pre-import-{now().replace(":", "").replace(".", "")}.sqlite3')
    for bundle in bundles:
        results.append(load_bundle(con,bundle))
    return results
