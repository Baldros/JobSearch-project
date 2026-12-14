"""Incremental maintenance contract for reviewed application facts.

Confirmed facts and their observations have separate identities. Unknown matches
are retained as pending observations; a hash or stage name is not a fuzzy matcher.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from jobsearch.core import Conflict, IntegrityError, InvalidInput, canonical, digest, dumps, now
from jobsearch.db.connection import backup, transaction
from jobsearch.db.store import Store
from jobsearch.applications.rules import prepare

FORMAT='jobsearch.applications.v1'


def semantic(value: Any) -> Any:
    if isinstance(value,dict):
        return {k:semantic(v) for k,v in value.items() if k not in ('manifesto','preparador','warnings')}
    if isinstance(value,list):return [semantic(v) for v in value]
    return value


def validate(bundle: Any) -> None:
    if not isinstance(bundle,dict) or bundle.get('format')!=FORMAT or not isinstance(bundle.get('registros'),list):
        raise InvalidInput(f'Entrada exige format={FORMAT} e registros em lista.')
    for person in bundle['registros']:
        if not isinstance(person,dict) or not isinstance(person.get('identificadores'),list) or not person['identificadores']:
            raise InvalidInput('Processo exige identificadores confirmados da oportunidade.')
        if not isinstance(person.get('eventos',[]),list):raise InvalidInput('eventos deve ser lista.')
        for event in person.get('eventos',[]):
            if not isinstance(event,dict) or not event.get('chave_evento') or not event.get('observacoes'):
                raise InvalidInput('Evento exige chave estável e observações de origem.')


class ApplicationLoader:
    def __init__(self,con: sqlite3.Connection):
        self.con=con;self.store=Store(con);self.conflicts=[];self.items={}

    def create(self,entity: str,data: dict) -> dict:
        return self.store._create(entity,data)['row']

    def freeze(self,entity: str,row: dict) -> dict:
        current=self.store.get(entity,row['id'])
        if not current['consolidado']:
            return self.store._update(entity,row['id'],{'consolidado':1},current['row_version'])['row']
        return current

    def observation(self,data: dict) -> dict:
        if data.get('arquivo') in self.items:
            data=dict(data,item_importacao_id=self.items[data['arquivo']])
        return self.create('observacao_candidatura',data)

    def manifest(self,bundle: dict) -> dict | None:
        if not bundle.get('manifesto'):return None
        signature=digest(semantic(bundle))
        lot=self.create('lote_importacao',{'chave_origem':'applications:'+signature,'iniciado_em':now(),
            'versao_importador':bundle.get('preparador','normalizado'),'estado':'preparado','recorte_importado':'candidaturas_sites_e_propostas'})
        for entry in bundle['manifesto']:
            item=self.create('item_importacao',{'chave_origem':digest({'recorte':'applications','sha':entry['sha256'],'secoes':entry['recorte']}),
                'lote_id':lot['id'],'caminho_original':entry['arquivo'],'sha256':entry['sha256'],
                'secoes_incluidas':entry['recorte'],'formato_detectado':Path(entry['arquivo']).suffix.lstrip('.'),
                'estado':entry['estado'],'resultado_assimilacao':'Trechos explícitos com proveniência. Originais preservados; sem descarte automático.'})
            self.items[entry['arquivo']]=item['id']
        return lot

    def site(self,data: dict) -> dict:
        normalized=prepare('site',data)
        old=self.store._find('site',{'url':normalized['url']})
        if old:
            # A legacy load may enrich unknown metadata, never replace a known
            # account/description just because another source is incomplete.
            differences=[k for k,v in normalized.items() if k!='url' and v is not None and old[k] is not None and old[k]!='nao_informado' and old[k]!=v]
            if differences:self.conflicts.append({'site':old['url'],'campos':differences,'motivo':'dado_conhecido_preservado'})
            fill={k:v for k,v in normalized.items() if k!='url' and v is not None and (old[k] is None or old[k]=='nao_informado')}
            if fill:return self.store._update('site',old['url'],fill,old['row_version'])['row']
            return old
        return self.create('site',normalized)

    def proposal(self,app: dict,data: dict) -> dict:
        fields={k:v for k,v in data.items() if k not in ('condicoes','observacoes')}
        p=self.create('proposta',dict(fields,candidatura_id=app['id'],_conteudo=fields|{'condicoes':data.get('condicoes',[])}))
        if not p['consolidado']:
            for child in data.get('condicoes',[]):self.create('condicao_proposta',dict(child,proposta_id=p['id']))
        return self.freeze('proposta',p)

    def event(self,app: dict,incoming: dict,proposals: dict[str,dict]) -> int | None:
        scalar={k:v for k,v in incoming.items() if k not in ('etapa','observacoes','adotar','retifica_chave_evento','chave_proposta')}
        scalar.setdefault('altera_estado',1)
        if incoming.get('etapa'):
            stage=self.create('etapa_candidatura',dict(incoming['etapa'],candidatura_id=app['id']))
            scalar['etapa_id']=stage['id']
        if incoming.get('chave_proposta'):
            try:scalar['proposta_id']=proposals[incoming['chave_proposta']]['id']
            except KeyError as exc:raise InvalidInput('Evento referencia proposta ausente.') from exc
        if incoming.get('retifica_chave_evento'):
            previous=self.store._find('evento_candidatura',{'candidatura_id':app['id'],'chave_evento':incoming['retifica_chave_evento']})
            if not previous:raise Conflict('Evento a retificar não encontrado.')
            scalar['retifica_evento_id']=previous['id']
        scalar=prepare('evento_candidatura',scalar)
        existing=self.store._find('evento_candidatura',{'candidatura_id':app['id'],'chave_evento':scalar['chave_evento']})
        # Evidence absent from an input cannot erase a previously known fact.
        differences=[k for k,v in scalar.items() if v is not None and k not in ('adocao_explicita','justificativa')
                     and not (k=='precisao_data' and scalar.get('ocorrido_em') is None) and existing and existing[k]!=v]
        observations=[self.observation(o) for o in incoming['observacoes']]
        if differences:
            for obs in observations:
                self.store._update('observacao_candidatura',obs['id'],{'situacao_associacao':'conflito'},obs['row_version'])
            self.conflicts.append({'candidatura_id':app['id'],'evento':scalar['chave_evento'],'campos':differences})
            return None
        row=existing or self.create('evento_candidatura',dict(scalar,candidatura_id=app['id']))
        for obs in observations:
            self.create('evento_observacao',{'evento_id':row['id'],'observacao_id':obs['id']})
        row=self.freeze('evento_candidatura',row)
        if incoming.get('adotar',True) and row['altera_estado']:
            current=self.store.get('candidatura',app['id'])
            if current['evento_atual_id']!=row['id']:
                old=self.store.get('evento_candidatura',current['evento_atual_id']) if current['evento_atual_id'] else None
                # Reimporting an old known event only adds sources. It does not
                # move the process backwards to an earlier stage.
                ordered=False
                if old and row['ocorrido_em'] and old['ocorrido_em']:
                    ordered=bool(self.con.execute("SELECT julianday(?) >= julianday(?)+? AND julianday(?)<>julianday(?)",
                        (row['ocorrido_em'],old['ocorrido_em'],1 if old['precisao_data']=='dia' else 0,
                         row['ocorrido_em'],old['ocorrido_em'])).fetchone()[0])
                explicit=not existing and bool(row['adocao_explicita'])
                can_adopt=(old is None or row['retifica_evento_id']==old['id'] or ordered or explicit)
                if old and row['retifica_evento_id'] and row['retifica_evento_id']!=old['id']:
                    can_adopt=False  # Correcting history must not replace a later adopted fact.
                if can_adopt:
                    self.store._update('candidatura',app['id'],{'evento_atual_id':row['id'],'etapa_atual_id':row['etapa_id'],
                        'resultado':row['resultado'],'motivo':row['motivo']},current['row_version'])
                elif not existing:
                    self.conflicts.append({'candidatura_id':app['id'],'evento':row['chave_evento'],'motivo':'cronologia_pendente'})
        return row['id']

    def run(self,bundle: dict) -> dict:
        lot=self.manifest(bundle)
        processes=[];events=[]
        for person in bundle['registros']:
            op=self.create('oportunidade',{'identificadores':person['identificadores']})
            if person.get('site'):
                site=self.site(person['site'])
                if not op['site_url']:
                    op=self.store._update('oportunidade',op['id'],{'site_url':site['url']},op['row_version'])['row']
                elif op['site_url']!=site['url']:
                    self.conflicts.append({'oportunidade_id':op['id'],'site_existente':op['site_url'],'site_observado':site['url']})
            fields=dict(person.get('candidatura',{}),oportunidade_id=op['id'])
            app=self.store._find('candidatura',{'oportunidade_id':op['id']})
            if app:
                differences=[k for k,v in fields.items() if v is not None and app[k] is not None and app[k]!=v]
                if differences:self.conflicts.append({'candidatura_id':app['id'],'campos':differences,'motivo':'metadado_conhecido_preservado'})
                fill={k:v for k,v in fields.items() if v is not None and app[k] is None}
                if fill:app=self.store._update('candidatura',app['id'],fill,app['row_version'])['row']
            else:app=self.create('candidatura',fields)
            offers={p['chave_proposta']:self.proposal(app,p) for p in person.get('propostas',[])}
            for proposal in person.get('propostas',[]):
                if proposal.get('observacoes'):
                    row=offers[proposal['chave_proposta']]
                    self.event(app,{'chave_evento':'proposta:'+row['chave_proposta']+':'+row['hash_conteudo'],
                        'tipo':'proposta_recebida','altera_estado':0,'chave_proposta':row['chave_proposta'],
                        'observacoes':proposal['observacoes'],'adotar':False},offers)
            for incoming in person.get('eventos',[]):
                event=self.event(app,incoming,offers)
                if event:events.append(event)
            processes.append(app['id'])
        for obs in bundle.get('observacoes_pendentes',[]):self.observation(obs)
        self.store.validate()
        if lot:
            current=self.store.get('lote_importacao',lot['id'])
            self.store._update('lote_importacao',lot['id'],{'estado':'parcial','finalizado_em':now(),
                'conclusao':dumps({'warnings':bundle.get('warnings',[]),'conflitos':self.conflicts,'legado_preservado':True})},current['row_version'])
        return {'candidaturas':len(set(processes)),'eventos':len(set(events)),'conflitos':self.conflicts}


def load_bundle(con: sqlite3.Connection,bundle: dict) -> dict:
    validate(bundle)
    signature=digest(semantic(bundle));key='applications:'+signature
    try:
        with transaction(con):
            receipt=con.execute('SELECT * FROM operation_receipt WHERE operation_key=?',(key,)).fetchone()
            if receipt:return dict(json.loads(receipt['result_json']),action='reused')
            result=dict(ApplicationLoader(con).run(canonical(bundle)),action='created')
            con.execute('INSERT INTO operation_receipt VALUES(?,?,?,?)',(key,signature,dumps(result),now()))
            return result
    except sqlite3.IntegrityError as exc:raise IntegrityError(str(exc)) from exc
    except (KeyError,TypeError,AttributeError) as exc:raise InvalidInput(f'Contrato de candidatura incompleto: {exc}') from exc


def load_file(con: sqlite3.Connection,path: Path,backup_directory: Path) -> dict:
    bundle=json.loads(path.read_text(encoding='utf-8-sig'));validate(bundle)
    key='applications:'+digest(semantic(bundle))
    if not con.execute('SELECT 1 FROM operation_receipt WHERE operation_key=?',(key,)).fetchone():
        from uuid import uuid4
        backup(con,backup_directory/f'pre-applications-{uuid4().hex}.sqlite3')
    return load_bundle(con,bundle)
