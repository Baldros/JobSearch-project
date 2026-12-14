"""Open only deliberate databases; own the transaction policy explicitly."""
from __future__ import annotations

import hashlib
import os
import sqlite3
import tomllib
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from jobsearch.core import Busy, Conflict, InvalidInput, now

PROJECT = Path(__file__).resolve().parents[2]
MIGRATIONS = PROJECT / "migrations"
APPLICATION_ID = 0x4A4F4253


def database_path(explicit: str | Path | None = None) -> Path:
    value = explicit or os.environ.get("JOBSEARCH_DB")
    if not value:
        config = PROJECT / "jobsearch.local.toml"
        if config.exists():
            value = tomllib.loads(config.read_text(encoding="utf-8")).get("database", {}).get("path")
    if not value:
        raise InvalidInput("Informe --db, JOBSEARCH_DB ou database.path em jobsearch.local.toml.")
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise InvalidInput("O caminho do banco deve ser absoluto.")
    return path.resolve()


def migration_files(directory: Path = MIGRATIONS) -> list[tuple[int, Path, str, str]]:
    result = []
    for path in sorted(directory.glob("[0-9][0-9][0-9]_*.sql")):
        text = path.read_text(encoding="utf-8")
        result.append((int(path.name.split("_", 1)[0]), path, text, hashlib.sha256(text.encode()).hexdigest()))
    if not result or len({row[0] for row in result}) != len(result):
        raise Conflict("Histórico de migrações ausente ou com versões repetidas.")
    return result


def open_database(path: Path, *, readonly: bool = False, check_schema: bool = True,
                  timeout: float = 5.0) -> sqlite3.Connection:
    if not path.is_file():
        raise InvalidInput(f"Banco inexistente: {path}. Inicialize-o explicitamente pela manutenção.")
    uri = path.as_uri() + ("?mode=ro" if readonly else "?mode=rw")
    con = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=timeout,
                          autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    con.execute(f"PRAGMA busy_timeout={int(timeout * 1000)}")
    try:
        if con.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
            raise Conflict("O arquivo não é uma base JobSearch reconhecida.")
        if check_schema:
            verify_schema(con)
    except Exception:
        con.close()
        raise
    return con


def verify_schema(con: sqlite3.Connection, directory: Path = MIGRATIONS) -> None:
    expected = {n: (path.name, checksum) for n, path, _, checksum in migration_files(directory)}
    try:
        actual = {row["version"]: (row["name"], row["checksum"]) for row in con.execute("SELECT * FROM schema_migrations")}
    except sqlite3.DatabaseError as exc:
        raise Conflict("Schema não inicializado ou inválido.") from exc
    if actual != expected:
        raise Conflict("Schema pendente, mais novo ou checksum alterado. Use a manutenção; não grave nesta base.")


@contextmanager
def transaction(con: sqlite3.Connection) -> Iterator[None]:
    if con.in_transaction:
        raise Conflict("Transação aninhada não é permitida.")
    try:
        con.execute("BEGIN IMMEDIATE")
        yield
        con.execute("COMMIT")
    except sqlite3.OperationalError as exc:
        if con.in_transaction:
            con.execute("ROLLBACK")
        if "locked" in str(exc).lower() or "busy" in str(exc).lower():
            raise Busy("Banco ocupado; tente novamente com a mesma chave de operação.") from exc
        raise
    except BaseException:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise


def _statements(text: str) -> Iterator[str]:
    pending = ""
    for line in text.splitlines(keepends=True):
        pending += line
        if sqlite3.complete_statement(pending):
            yield pending
            pending = ""
    if pending.strip() and not all(line.lstrip().startswith("--") or not line.strip() for line in pending.splitlines()):
        raise InvalidInput("Migração SQL incompleta.")


def migrate(con: sqlite3.Connection, directory: Path = MIGRATIONS) -> list[int]:
    files = migration_files(directory)
    with transaction(con):
        con.execute("CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY,name TEXT NOT NULL,checksum TEXT NOT NULL,applied_at TEXT NOT NULL) STRICT")
        actual = {row["version"]: row for row in con.execute("SELECT * FROM schema_migrations")}
        known = {n for n, *_ in files}
        if set(actual) - known:
            raise Conflict("A base usa schema mais novo que este programa.")
        applied = []
        for number, path, text, checksum in files:
            if number in actual:
                if actual[number]["checksum"] != checksum or actual[number]["name"] != path.name:
                    raise Conflict(f"Migração já aplicada foi alterada: {path.name}")
                continue
            for statement in _statements(text):
                con.execute(statement)
            con.execute("INSERT INTO schema_migrations VALUES(?,?,?,?)", (number, path.name, checksum, now()))
            applied.append(number)
        con.execute(f"PRAGMA application_id={APPLICATION_ID}")
    return applied


def initialize(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb"):
        pass
    con = sqlite3.connect(path, isolation_level=None)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("PRAGMA journal_mode=DELETE")
        migrate(con)
    except BaseException:
        con.close()
        path.unlink(missing_ok=True)  # Only the file exclusively created above is owned here.
        raise
    finally:
        con.close()


def check(con: sqlite3.Connection) -> dict[str, object]:
    integrity = [row[0] for row in con.execute("PRAGMA integrity_check")]
    foreign_keys = [tuple(row) for row in con.execute("PRAGMA foreign_key_check")]
    return {"ok": integrity == ["ok"] and not foreign_keys, "integrity": integrity, "foreign_keys": foreign_keys}


def backup(con: sqlite3.Connection, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb"):
        pass
    target = sqlite3.connect(destination)
    try:
        con.backup(target)
        target.row_factory = sqlite3.Row
        if not check(target)["ok"]:
            raise Conflict("Backup não passou na verificação de integridade.")
    finally:
        target.close()
