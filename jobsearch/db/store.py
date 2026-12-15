"""Transactional CRUD with explicit identity and optimistic concurrency."""
from __future__ import annotations

import json
import re
import sqlite3
from typing import Any

from jobsearch.core import Conflict, IntegrityError, InvalidInput, NotFound, canonical, digest, dumps, identifier, now
from jobsearch.db.connection import transaction
from jobsearch.applications import rules as application_rules

TABLES = frozenset('rodada resumo_rodada relatorio item_relatorio fonte observacao_fonte oportunidade identificador_oportunidade ocorrencia_oportunidade revisao_anuncio restricao_geografica remuneracao grupo_requisito requisito tema requisito_tema avaliacao resultado_requisito evidencia avaliacao_evidencia resultado_evidencia sugestao_melhoria relatorio_sugestao lote_importacao item_importacao divergencia_importacao declaracao_divergente'.split())
VIEWS = frozenset('v_relatorio_participantes v_cobertura_novas v_requisitos_relatorio v_frequencia_requisitos v_resultados_requisitos v_sugestoes_relatorio v_condicoes_relatorio'.split())
NATURAL = {
    'rodada': ('chave_origem',), 'fonte': ('chave_normalizada',),
    'identificador_oportunidade': ('provedor', 'escopo', 'valor'),
    'observacao_fonte': ('fonte_id', 'rodada_id', 'chave_observacao'),
    'ocorrencia_oportunidade': ('oportunidade_id', 'observacao_fonte_id'),
    'revisao_anuncio': ('oportunidade_id', 'hash_conteudo'),
    'restricao_geografica': ('revisao_id', 'observacao_fonte_id', 'hash_declaracao'),
    'remuneracao': ('revisao_id', 'observacao_fonte_id', 'hash_declaracao'),
    'grupo_requisito': ('revisao_id', 'hash_conteudo'), 'requisito': ('grupo_id', 'hash_conteudo'),
    'tema': ('codigo',), 'requisito_tema': ('requisito_id', 'tema_id'),
    'avaliacao': ('chave_avaliacao', 'hash_conteudo'), 'resultado_requisito': ('avaliacao_id', 'requisito_id'),
    'evidencia': ('observacao_fonte_id', 'hash_conteudo'), 'avaliacao_evidencia': ('avaliacao_id', 'evidencia_id'),
    'resultado_evidencia': ('resultado_id', 'evidencia_id'),
    'sugestao_melhoria': ('chave_sugestao', 'hash_conteudo'),
    'resumo_rodada': ('rodada_id', 'hash_conteudo'), 'relatorio': ('rodada_id', 'hash_conteudo'),
    'item_relatorio': ('relatorio_id', 'oportunidade_id'), 'relatorio_sugestao': ('relatorio_id', 'sugestao_id'),
    'lote_importacao': ('chave_origem',), 'item_importacao': ('chave_origem',),
    'divergencia_importacao': ('chave_divergencia',), 'declaracao_divergente': ('chave_declaracao',),
}
VERSION_GROUP = {'avaliacao': 'chave_avaliacao', 'sugestao_melhoria': 'chave_sugestao',
                 'relatorio': 'rodada_id', 'resumo_rodada': 'rodada_id'}
META = {'id', 'row_version', 'criado_em', 'item_importacao_id', 'localizador_origem', 'consolidado', 'versao'}
HASH_IGNORE = {
    'revisao_anuncio': {'observacao_principal_id', 'observada_em'},
    'requisito': {'observacao_fonte_id'}, 'resumo_rodada': {'origem_declaracao'},
    'relatorio': {'produzido_em'},
}
REUSE_METADATA = {'item_importacao': {'lote_id','caminho_original'},
                  'divergencia_importacao': {'lote_id'}}

TABLES = TABLES | application_rules.TABLES
VIEWS = VIEWS | application_rules.VIEWS
NATURAL.update(application_rules.NATURAL)
VERSION_GROUP['proposta'] = ('candidatura_id','chave_proposta')


from jobsearch import details
TABLES = TABLES | details.TABLES
VIEWS = VIEWS | details.VIEWS
NATURAL.update(details.NATURAL)
VERSION_GROUP.update(details.VERSION_GROUP)


class Store:
    def __init__(self, connection: sqlite3.Connection):
        self.con = connection
        self._spec: dict[str, list[sqlite3.Row]] = {}

    def spec(self, entity: str, *, write: bool = False) -> list[sqlite3.Row]:
        if entity not in TABLES | (set() if write else VIEWS):
            raise InvalidInput(f"Entidade não permitida: {entity}")
        if entity not in self._spec:
            self._spec[entity] = list(self.con.execute(f'PRAGMA table_info("{entity}")'))
        return self._spec[entity]

    def pk(self, entity: str) -> list[str]:
        return [r['name'] for r in sorted(self.spec(entity), key=lambda r: r['pk']) if r['pk']]

    def key(self, entity: str, value: Any) -> dict[str, Any]:
        keys = self.pk(entity)
        if len(keys) == 1 and not isinstance(value, dict):
            value = {keys[0]: value}
        if not isinstance(value, dict) or set(value) != set(keys):
            raise InvalidInput(f"Chave de {entity}: {keys}")
        return value

    def where(self, entity: str, conditions: dict[str, Any]) -> tuple[str, list[Any]]:
        columns = {r['name'] for r in self.spec(entity)}
        if not set(conditions) <= columns:
            raise InvalidInput("Filtro contém campo desconhecido.")
        if any(isinstance(v,(dict,list)) for v in conditions.values()):
            raise InvalidInput('Filtros e chaves aceitam apenas valores escalares.')
        return (' AND '.join(f'"{k}" IS ?' for k in conditions) or '1'), list(conditions.values())

    def get(self, entity: str, key: Any) -> dict[str, Any]:
        clause, values = self.where(entity, self.key(entity, key))
        row = self.con.execute(f'SELECT * FROM "{entity}" WHERE {clause}', values).fetchone()
        if row is None:
            raise NotFound(f"Registro não encontrado em {entity}.")
        return dict(row)

    def list(self, entity: str, where: dict[str, Any] | None = None, *, limit: int = 100,
             offset: int = 0, order: str | None = None) -> dict[str, Any]:
        columns = {r['name'] for r in self.spec(entity)}
        if not 1 <= limit <= 1000 or offset < 0:
            raise InvalidInput("Use limit entre 1 e 1000 e offset não negativo.")
        order = order or (self.pk(entity) or sorted(columns))[0]
        descending = order.startswith('-')
        sort = order.removeprefix('-')
        if sort not in columns:
            raise InvalidInput("Ordenação contém campo desconhecido.")
        order_cols = [sort] + [k for k in self.pk(entity) if k != sort]
        ordering = ','.join(f'"{k}" {"DESC" if descending else "ASC"}' for k in order_cols)
        clause, values = self.where(entity, where or {})
        rows = self.con.execute(f'SELECT * FROM "{entity}" WHERE {clause} ORDER BY {ordering} LIMIT ? OFFSET ?', values + [limit+1, offset]).fetchall()
        return {'rows': [dict(r) for r in rows[:limit]], 'next_offset': offset+limit if len(rows)>limit else None}

    def _prepare(self, entity: str, incoming: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(incoming, dict):
            raise InvalidInput("data deve ser um objeto JSON.")
        data = details.prepare(entity, application_rules.prepare(entity,canonical(incoming)))
        content = data.pop('_conteudo', None)
        columns = {r['name']: r for r in self.spec(entity, write=True)}
        if not set(data) <= columns.keys():
            raise InvalidInput(f"Campos desconhecidos em {entity}: {sorted(set(data)-columns.keys())}")
        for name, value in data.items():
            if value is None:
                continue
            expected = columns[name]['type']
            if expected == 'INTEGER' and not isinstance(value, int):
                raise InvalidInput(f"{entity}.{name} exige inteiro.")
            if expected == 'TEXT' and not isinstance(value, str):
                raise InvalidInput(f"{entity}.{name} exige texto.")
        for field in ('hash_conteudo', 'hash_declaracao'):
            if field in columns and field not in data:
                semantic = content if content is not None else {k:v for k,v in data.items() if k not in META | HASH_IGNORE.get(entity, set())}
                data[field] = digest(semantic)
            if field in data and not re.fullmatch('[0-9a-f]{64}', data[field]):
                raise InvalidInput(f"{field} deve ser SHA-256 hexadecimal.")
        return data

    def _find(self, entity: str, key: dict[str, Any]) -> dict[str, Any] | None:
        clause, values = self.where(entity, key)
        row = self.con.execute(f'SELECT * FROM "{entity}" WHERE {clause}', values).fetchone()
        return dict(row) if row is not None else None

    def _opportunity(self, incoming: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(incoming,dict):
            raise InvalidInput('data deve ser um objeto JSON.')
        incoming = dict(incoming)
        raw = incoming.pop('identificadores', None)
        if not isinstance(raw, list) or not raw:
            raise InvalidInput("Criar oportunidade exige identificadores estáveis, gravados na mesma transação.")
        self._prepare('oportunidade',incoming)
        identifiers = [identifier(i) for i in raw]
        owners = {r['oportunidade_id'] for i in identifiers if (r := self._find('identificador_oportunidade', i))}
        if len(owners) > 1:
            raise Conflict("Identificadores apontam para oportunidades diferentes; reconcilie antes da carga.")
        if owners:
            row = self.get('oportunidade', owners.pop())
            if 'tipo' in incoming and row['tipo'] != incoming['tipo']:
                raise Conflict("Tipo da oportunidade existente diverge; use uma correção explícita.")
            action = 'reused'
        else:
            row = self._create('oportunidade', incoming, identified=True)['row']
            action = 'created'
        for value in identifiers:
            self._create('identificador_oportunidade', dict(value, oportunidade_id=row['id']))
        return {'action': action, 'row': row}

    def _create(self, entity: str, incoming: dict[str, Any], *, identified: bool = False) -> dict[str, Any]:
        self.spec(entity, write=True)
        if entity == 'oportunidade' and not identified:
            return self._opportunity(incoming)
        if any(k in incoming for k in ('id', 'row_version', 'criado_em')):
            raise InvalidInput("ID e metadados técnicos são gerados pelo armazenamento.")
        data = self._prepare(entity, incoming)
        keys = NATURAL.get(entity)
        if keys and all(k in data for k in keys):
            existing = self._find(entity, {k:data[k] for k in keys})
            if existing:
                if not any(k.startswith('hash_') for k in keys):
                    differences = [k for k,v in data.items() if k not in META | REUSE_METADATA.get(entity,set()) and v is not None and existing[k] != v]
                    if differences:
                        raise Conflict(f"Mesma identidade com dados diferentes em {entity}: {differences}. Use update/versionamento explícito.")
                return {'action':'reused', 'row':existing}
        if entity in VERSION_GROUP and 'versao' not in data:
            group = VERSION_GROUP[entity]
            groups=(group,) if isinstance(group,str) else group
            if any(g not in data for g in groups):
                raise InvalidInput(f"Campos obrigatórios: {groups}")
            clause,values=self.where(entity,{g:data[g] for g in groups})
            data['versao'] = self.con.execute(f'SELECT coalesce(max(versao),0)+1 FROM "{entity}" WHERE {clause}', values).fetchone()[0]
        names = list(data)
        statement = (f'INSERT INTO "{entity}" ({",".join(names)}) VALUES ({",".join("?" for _ in names)})'
                     if names else f'INSERT INTO "{entity}" DEFAULT VALUES')
        cursor = self.con.execute(statement, list(data.values()))
        keys = self.pk(entity)
        key = {keys[0]:cursor.lastrowid} if keys == ['id'] else {k:data[k] for k in keys}
        return {'action':'created','row':self.get(entity,key)}

    def _update(self, entity: str, key: Any, incoming: dict[str, Any], expected: int | None) -> dict[str, Any]:
        if not isinstance(incoming,dict):
            raise InvalidInput('data deve ser um objeto JSON.')
        self.spec(entity, write=True)
        row = self.get(entity,key)
        if expected is None or row['row_version'] != expected:
            raise Conflict("Informe a row_version atual; a versão esperada está ausente ou obsoleta.")
        if set(incoming) & (set(self.pk(entity)) | {'row_version','criado_em'}):
            raise InvalidInput("Não altere chave primária ou metadados técnicos.")
        if not incoming:
            return {'action':'unchanged','row':row}
        # Hashes of snapshots are never silently changed in place.
        data = details.prepare(entity, application_rules.prepare(entity,canonical(incoming)))
        columns = {r['name'] for r in self.spec(entity)}
        if not set(data) <= columns:
            raise InvalidInput("Campo desconhecido na atualização.")
        data = {k:v for k,v in data.items() if row[k] != v}
        if not data:
            return {'action':'unchanged','row':row}
        for name,value in data.items():
            spec=next(r for r in self.spec(entity) if r['name']==name)
            if value is not None and ((spec['type']=='INTEGER' and not isinstance(value,int)) or (spec['type']=='TEXT' and not isinstance(value,str))):
                raise InvalidInput(f'Tipo inválido para {entity}.{name}.')
        if {'hash_conteudo','hash_declaracao'} & columns and set(data)-{'consolidado','item_importacao_id','localizador_origem'}:
            raise Conflict('Conteúdo versionado: use create com conteúdo novo, preservando a versão anterior.')
        clause, values = self.where(entity,self.key(entity,key))
        assignments = ','.join(f'"{k}"=?' for k in data)
        cursor = self.con.execute(f'UPDATE "{entity}" SET {assignments},row_version=row_version+1 WHERE {clause} AND row_version=?', list(data.values())+values+[expected])
        if cursor.rowcount != 1:
            raise Conflict("Registro alterado por outra operação.")
        return {'action':'updated','row':self.get(entity,key)}

    def validate(self) -> None:
        for field,parent in [('etapa_id','etapa_candidatura'),('evento_abertura_id','evento_candidatura'),('evento_resolucao_id','evento_candidatura')]:
            if self.con.execute(f'SELECT 1 FROM pendencia_candidatura p JOIN {parent} r ON r.id=p.{field} WHERE p.candidatura_id<>r.candidatura_id LIMIT 1').fetchone():
                raise IntegrityError('Pendência referencia etapa/evento de outra candidatura.')
        if self.con.execute('SELECT 1 FROM candidatura c JOIN evento_candidatura r ON r.retifica_evento_id=c.evento_atual_id WHERE r.consolidado=1 LIMIT 1').fetchone():
            raise IntegrityError('Retificação do estado atual exige adotar um estado consistente no mesmo lote.')
        if self.con.execute("SELECT 1 FROM observacao_candidatura o WHERE o.situacao_associacao='resolvido' AND NOT EXISTS(SELECT 1 FROM evento_observacao v WHERE v.observacao_id=o.id) LIMIT 1").fetchone():
            raise IntegrityError('Observação resolvida exige vínculo com evento.')
        if self.con.execute('SELECT 1 FROM oportunidade o WHERE NOT EXISTS(SELECT 1 FROM identificador_oportunidade i WHERE i.oportunidade_id=o.id) LIMIT 1').fetchone():
            raise IntegrityError("Oportunidade sem identificador estável; a transação foi desfeita.")
        if self.con.execute('SELECT 1 FROM grupo_requisito g JOIN revisao_anuncio r ON r.id=g.revisao_id WHERE r.consolidado=1 AND NOT EXISTS(SELECT 1 FROM requisito q WHERE q.grupo_id=g.id) LIMIT 1').fetchone():
            raise IntegrityError("Grupo consolidado sem requisito.")

    def _references(self, value: Any, aliases: dict[str, dict[str, Any]]) -> Any:
        if isinstance(value, dict) and set(value)=={'$ref'}:
            if not isinstance(value['$ref'],str):
                raise InvalidInput('$ref deve ser texto alias.campo.')
            alias, _, field = value['$ref'].partition('.')
            try:
                return aliases[alias][field or 'id']
            except KeyError as exc:
                raise InvalidInput(f"Referência local desconhecida: {value['$ref']}") from exc
        if isinstance(value, dict):
            return {k:self._references(v,aliases) for k,v in value.items()}
        if isinstance(value,list):
            return [self._references(v,aliases) for v in value]
        return value

    def batch(self, operations: list[dict[str, Any]], operation_key: str | None = None) -> dict[str, Any]:
        if not isinstance(operations,list) or not operations or len(operations)>10000:
            raise InvalidInput("Um batch deve conter entre 1 e 10000 operações CRUD.")
        payload_hash = digest(operations)
        try:
            with transaction(self.con):
                if operation_key:
                    receipt = self.con.execute('SELECT * FROM operation_receipt WHERE operation_key=?',(operation_key,)).fetchone()
                    if receipt:
                        if receipt['payload_hash'] != payload_hash:
                            raise Conflict("Chave de operação já utilizada com outro conteúdo.")
                        return json.loads(receipt['result_json'])
                results, aliases = [], {}
                for operation in operations:
                    if not isinstance(operation,dict) or not isinstance(operation.get('entity'),str):
                        raise InvalidInput('Cada operação exige um objeto com entity textual.')
                    if 'as' in operation and (not isinstance(operation['as'],str) or not operation['as']):
                        raise InvalidInput('Alias deve ser texto não vazio.')
                    entity = operation.get('entity','')
                    op = operation.get('op')
                    self.spec(entity,write=True)
                    data = self._references(operation.get('data',{}), aliases)
                    key = self._references(operation.get('key'), aliases)
                    if op == 'create':
                        result = self._create(entity,data)
                    elif op == 'update':
                        result = self._update(entity,key,data,operation.get('expected_version'))
                    elif op == 'delete':
                        row = self.get(entity,key)
                        if row['row_version'] != operation.get('expected_version'):
                            raise Conflict("Delete exige a row_version atual.")
                        clause,values = self.where(entity,self.key(entity,key))
                        self.con.execute(f'DELETE FROM "{entity}" WHERE {clause}',values)
                        result = {'action':'deleted','key':self.key(entity,key)}
                    else:
                        raise InvalidInput(f"Operação não permitida: {op}")
                    if 'as' in operation:
                        if operation['as'] in aliases or 'row' not in result:
                            raise InvalidInput("Alias repetido ou operação sem registro retornado.")
                        aliases[operation['as']] = result['row']
                    results.append(result)
                self.validate()
                response = {'results':results}
                if operation_key:
                    self.con.execute('INSERT INTO operation_receipt VALUES(?,?,?,?)',(operation_key,payload_hash,dumps(response),now()))
                return response
        except sqlite3.IntegrityError as exc:
            if 'immutable_snapshot' in str(exc):
                raise Conflict("Registro consolidado é imutável; crie uma nova versão.") from exc
            raise IntegrityError(str(exc)) from exc
