"""The shared public interface performs only CRUD and reads SQL views."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

from jobsearch.core import IntegrityError, InvalidInput, StorageError
from jobsearch.db.connection import database_path, open_database
from jobsearch.db.store import Store


def read_json(path: str) -> Any:
    try:
        text = sys.stdin.read() if path == '-' else Path(path).read_text(encoding='utf-8-sig')
        return json.loads(text)
    except (ValueError, OSError) as exc:
        raise InvalidInput(f"Entrada JSON inválida: {exc}") from exc


def json_value(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError as exc:
        raise InvalidInput("Chave/filtro deve ser JSON válido.") from exc


def emit(value: Any, *, machine: bool = False) -> None:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps({'ok':True,'data':value},ensure_ascii=False,sort_keys=True,
                     indent=None if machine else 2))


def error(exc: Exception) -> int:
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
    if not isinstance(exc, StorageError):
        exc = IntegrityError(str(exc)) if isinstance(exc,sqlite3.DatabaseError) else StorageError(str(exc))
    print(json.dumps({'ok':False,'error':{'code':exc.code,'message':str(exc)}},ensure_ascii=False),file=sys.stderr)
    return exc.exit_code


def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description='CRUD local de relatórios, sites e candidaturas JobSearch. Não coleta nem envia candidaturas.')
    parser.add_argument('--db',help='Caminho absoluto de uma base já inicializada')
    parser.add_argument('--json',action='store_true',help='Saída JSON compacta para programas')
    sub=parser.add_subparsers(dest='command',required=True)
    for command in ('create','get','list','update','delete'):
        p=sub.add_parser(command)
        p.add_argument('entity')
        if command in ('create','update'):
            p.add_argument('--file',required=True,help='Objeto JSON; - lê stdin')
        if command in ('get','update','delete'):
            p.add_argument('--key',required=True,help='PK em JSON; objeto JSON para PK composta')
        if command in ('update','delete'):
            p.add_argument('--expected-version',type=int,required=True)
        if command in ('create','update','delete'):
            p.add_argument('--operation-key')
        if command=='list':
            p.add_argument('--where',default='{}',help='Filtros de igualdade em um objeto JSON')
            p.add_argument('--limit',type=int,default=100)
            p.add_argument('--offset',type=int,default=0)
            p.add_argument('--order')
    p=sub.add_parser('batch')
    p.add_argument('--file',required=True,help='Lista JSON de operações CRUD')
    p.add_argument('--operation-key',required=True)
    args=parser.parse_args(argv)
    con=None
    try:
        con=open_database(database_path(args.db),readonly=args.command in ('get','list'))
        store=Store(con)
        if args.command=='get':
            result=store.get(args.entity,json_value(args.key))
        elif args.command=='list':
            where=json_value(args.where)
            if not isinstance(where,dict):
                raise InvalidInput('--where exige objeto JSON.')
            result=store.list(args.entity,where,limit=args.limit,offset=args.offset,order=args.order)
        elif args.command=='batch':
            result=store.batch(read_json(args.file),args.operation_key)
        else:
            operation={'op':args.command,'entity':args.entity}
            if hasattr(args,'key'):
                operation['key']=json_value(args.key)
            if hasattr(args,'file'):
                operation['data']=read_json(args.file)
            if hasattr(args,'expected_version'):
                operation['expected_version']=args.expected_version
            result=store.batch([operation],args.operation_key)
        emit(result,machine=args.json)
        return 0
    except (StorageError,sqlite3.DatabaseError,OSError) as exc:
        return error(exc)
    finally:
        if con:
            con.close()
