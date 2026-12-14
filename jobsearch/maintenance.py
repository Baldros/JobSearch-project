"""Explicit database administration, separate from the CRUD interface."""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path
from uuid import uuid4

from jobsearch.cli import emit, error
from jobsearch.core import Conflict, StorageError, now
from jobsearch.db.connection import backup, check, database_path, initialize, migrate, open_database, verify_schema
from jobsearch.db.store import TABLES


def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description='Manutenção explícita da base JobSearch; não executa pesquisas.')
    parser.add_argument('--db')
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('init')
    sub.add_parser('check')
    sub.add_parser('migrate')
    p=sub.add_parser('backup')
    p.add_argument('--destination',required=True)
    args=parser.parse_args(argv)
    con=None
    try:
        path=database_path(args.db)
        if args.command=='init':
            initialize(path)
            result={'database':str(path),'initialized':True}
        else:
            con=open_database(path,readonly=args.command in ('backup','check'),check_schema=args.command!='migrate')
            if args.command=='check':
                result=check(con)
                result['counts']={table:con.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0] for table in sorted(TABLES)}
                if not result['ok']:
                    raise Conflict(f"Integridade inválida: {result}")
            elif args.command=='backup':
                target=Path(args.destination).expanduser()
                if not target.is_absolute():
                    raise Conflict('Destino de backup deve ser absoluto.')
                backup(con,target)
                result={'backup':str(target),'verified':True}
            else:
                try:
                    verify_schema(con)
                except Conflict:
                    stamp=now().replace(':','').replace('.','')
                    target=path.parent/'backups'/f'pre-migration-{stamp}-{uuid4().hex[:8]}.sqlite3'
                    backup(con,target)
                    result={'applied':migrate(con),'backup':str(target)}
                else:
                    result={'applied':[]}
        emit(result,machine=True)
        return 0
    except (StorageError,sqlite3.DatabaseError,OSError) as exc:
        return error(exc)
    finally:
        if con:
            con.close()


if __name__=='__main__':
    raise SystemExit(main())
