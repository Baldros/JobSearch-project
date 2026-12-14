"""Canonical data and public errors shared by CRUD and import maintenance."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import datetime, timezone
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit


class StorageError(Exception):
    """An expected, actionable storage failure."""

    code = "storage_error"
    exit_code = 1


class InvalidInput(StorageError):
    code, exit_code = "invalid_input", 2


class NotFound(StorageError):
    code, exit_code = "not_found", 3


class Conflict(StorageError):
    code, exit_code = "conflict", 4


class IntegrityError(StorageError):
    code, exit_code = "integrity_error", 5


class Busy(StorageError):
    code, exit_code = "busy", 6


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def canonical(value: Any) -> Any:
    """Normalize representation, without discarding meaning or reordering lists."""
    if isinstance(value, str):
        text = unicodedata.normalize("NFC", value.replace("\r\n", "\n").replace("\r", "\n"))
        return "\n".join(line.rstrip() for line in text.split("\n")).strip()
    if isinstance(value, dict):
        return {str(key): canonical(item) for key, item in sorted(value.items())}
    if isinstance(value, (list, tuple)):
        return [canonical(item) for item in value]
    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, float):
        raise InvalidInput("Use inteiros com escala para valores exatos; não use ponto flutuante.")
    raise InvalidInput(f"Tipo de dado não suportado: {type(value).__name__}")


def dumps(value: Any) -> str:
    return json.dumps(canonical(value), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: Any) -> str:
    return hashlib.sha256(dumps(value).encode("utf-8")).hexdigest()


def normalize_url(url: str) -> str:
    """Keep citation identity; never keep tracking or authentication tokens."""
    parts = urlsplit(url)
    if parts.scheme not in {"https", "http"} or not parts.netloc or parts.username or parts.password:
        raise InvalidInput("URL citável deve ser HTTP(S), sem credenciais.")
    host = parts.hostname.lower() if parts.hostname else ""
    if host == 'linkedin.com' or host.endswith('.linkedin.com'):
        match = re.search(r"/(?:comm/)?jobs/view/(?:[^/?#]*-)?(\d+)", parts.path)
        if match:
            return f"https://www.linkedin.com/jobs/view/{match[1]}/"
    if host == "mail.google.com":
        query = parse_qs(parts.query)
        safe_query = urlencode({"authuser": query["authuser"][0]}) if "authuser" in query else ""
        if not re.fullmatch(r"(?:all|inbox|sent)/[a-fA-F0-9]+", parts.fragment):
            raise InvalidInput("Use um link Gmail citável de mensagem/thread, sem token.")
        return urlunsplit(("https", host, parts.path, safe_query, parts.fragment))
    if re.search(r"login|unsubscribe|magic[-_]?link|verify[-_]?email", parts.path, re.I):
        raise InvalidInput("Link de autenticação/unsubscribe não é uma fonte citável.")
    return urlunsplit((parts.scheme.lower(), host + (f":{parts.port}" if parts.port else ""), parts.path, "", ""))


def identifier(value: dict[str, Any]) -> dict[str, str]:
    if not isinstance(value,dict):
        raise InvalidInput('Identificador deve ser um objeto com provedor, escopo e valor.')
    if any(value.get(key) is None for key in ('provedor','escopo','valor')):
        raise InvalidInput('Identificador exige provedor, escopo e valor não nulos.')
    result = {key: str(value.get(key, "")).strip() for key in ("provedor", "escopo", "valor")}
    if not all(result.values()):
        raise InvalidInput("Identificador exige provedor, escopo e valor não vazios.")
    result["provedor"] = result["provedor"].lower()
    result["escopo"] = result["escopo"].lower()
    return result
