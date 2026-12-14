"""Explicit application-legacy maintenance; operational writes use the CRUD CLI."""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from jobsearch.cli import emit,error
from jobsearch.core import StorageError
from jobsearch.db.connection import database_path,open_database
from jobsearch.applications.prepare import prepare_project
from jobsearch.applications.load import load_file


def main() -> int:
    parser=argparse.ArgumentParser(description='Preparação/carga explícita do histórico de candidaturas; não envia nem consulta contas.')
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare');p.add_argument('--project',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
    p=sub.add_parser('load');p.add_argument('--db',required=True);p.add_argument('--file',required=True,type=Path)
    args=parser.parse_args();con=None
    try:
        if args.command=='prepare':result=prepare_project(args.project.resolve(),args.output.resolve())
        else:
            path=database_path(args.db);con=open_database(path)
            result=load_file(con,args.file,path.parent/'backups')
        emit(result,machine=True);return 0
    except (StorageError,OSError,ValueError,sqlite3.DatabaseError) as exc:return error(exc)
    finally:
        if con:con.close()


if __name__=='__main__':raise SystemExit(main())
