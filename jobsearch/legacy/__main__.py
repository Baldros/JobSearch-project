"""Maintenance entry point for preparation and loading of reviewed bundles."""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from jobsearch.cli import emit,error
from jobsearch.core import StorageError
from jobsearch.db.connection import database_path,open_database
from jobsearch.legacy.prepare import prepare_project
from jobsearch.legacy.load import load_directory


def main() -> int:
    parser=argparse.ArgumentParser(description='Migração explícita de relatórios; não pesquisa nem altera fontes.')
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare')
    p.add_argument('--project',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p=sub.add_parser('load')
    p.add_argument('--db',required=True)
    p.add_argument('--input',required=True,type=Path)
    p.add_argument('--backup-dir',type=Path)
    args=parser.parse_args()
    con=None
    try:
        if args.command=='prepare':
            result=prepare_project(args.project.resolve(),args.output.resolve())
        else:
            con=open_database(database_path(args.db))
            result=load_directory(con,args.input.resolve(),backup_directory=args.backup_dir or database_path(args.db).parent/'backups')
        emit(result,machine=True)
        return 0
    except (StorageError,sqlite3.DatabaseError,OSError,ValueError) as exc:
        return error(exc)
    finally:
        if con:
            con.close()


if __name__=='__main__':
    raise SystemExit(main())
