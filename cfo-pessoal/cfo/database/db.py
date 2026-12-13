"""Acesso ao SQLite: conexão, migração, auditoria e utilitários."""
from __future__ import annotations

import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Iterator

from ..config import Settings, ensure_dirs, get_settings

SCHEMA = Path(__file__).with_name("schema.sql")
SCHEMA_VERSION = "1"


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:20]}"


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def today() -> date:
    """Data de referência. CFO_TODAY permite reproduzir análises de uma data específica (testes/auditoria)."""
    t = os.environ.get("CFO_TODAY")
    return date.fromisoformat(t) if t else date.today()


class ConcurrentWriteError(RuntimeError):
    pass


class EncryptedConnection(sqlite3.Connection):
    """Banco SQLite que só existe cifrado em disco.

    O arquivo .enc é decifrado para a MEMÓRIA (sqlite deserialize); nada em texto puro é gravado.
    persist() serializa, cifra (Fernet/AES) e grava de forma atômica, com trava de arquivo e
    detecção de escrita concorrente (nunca sobrescreve silenciosamente outro processo).
    """
    enc_path: Path | None = None
    _loaded_digest: str | None = None
    _persisted_changes: int = 0

    def persist(self) -> None:
        if self.enc_path is None or self.total_changes == self._persisted_changes:
            return
        import fcntl
        import hashlib
        from ..security.crypto import enc_bytes
        lock = self.enc_path.with_suffix(".lock")
        with open(lock, "a") as lf:
            os.chmod(lock, 0o600)
            fcntl.flock(lf, fcntl.LOCK_EX)
            current = hashlib.sha256(self.enc_path.read_bytes()).hexdigest() if self.enc_path.exists() else None
            if current != self._loaded_digest:
                raise ConcurrentWriteError("O banco foi alterado por outro processo; reabra e repita a operação")
            blob = enc_bytes(self.serialize())
            tmp = self.enc_path.with_suffix(".tmp")
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(blob)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.enc_path)
            self._loaded_digest = hashlib.sha256(blob).hexdigest()
            self._persisted_changes = self.total_changes

    def close(self) -> None:
        try:
            self.persist()
        finally:
            super().close()


def encrypted_db_path(s: Settings) -> Path:
    p = s.db_path
    return p if p.suffix == ".enc" else p.with_name(p.name + ".enc")


def connect(settings: Settings | None = None, path: Path | None = None) -> sqlite3.Connection:
    """Abre o banco. path=':memory:' => banco efêmero (testes). Caso contrário, banco cifrado em disco."""
    import hashlib
    s = settings or get_settings()
    conn = sqlite3.connect(":memory:", isolation_level=None, factory=EncryptedConnection)
    conn.row_factory = sqlite3.Row
    if str(path) != ":memory:":
        ensure_dirs(s)
        enc_path = Path(path) if path else encrypted_db_path(s)
        if enc_path.exists():
            from ..security.crypto import dec_bytes
            blob = enc_path.read_bytes()
            conn.deserialize(dec_bytes(blob))
            conn._loaded_digest = hashlib.sha256(blob).hexdigest()
        conn.enc_path = enc_path
    conn.execute("PRAGMA foreign_keys = ON")
    migrate(conn)
    if conn.enc_path is not None and not conn.enc_path.exists():
        conn._persisted_changes = -1
        conn.persist()
    return conn


def plaintext_db_residue(s: Settings) -> list[Path]:
    """Bancos SQLite em texto puro esquecidos na pasta de dados (não deveriam existir)."""
    out = []
    for p in s.data_dir.rglob("*"):
        if p.is_file() and not p.name.endswith(".enc"):
            try:
                if p.open("rb").read(16).startswith(b"SQLite format 3"):
                    out.append(p)
            except OSError:
                pass
    return out


def migrate(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    conn.execute("INSERT OR IGNORE INTO meta(key, value) VALUES ('schema_version', ?)", (SCHEMA_VERSION,))


@contextmanager
def tx(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """Transação atômica: ou grava tudo, ou nada."""
    if conn.in_transaction:
        yield conn
        return
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
        conn.execute("COMMIT")
        if hasattr(conn, "persist"):
            conn.persist()
    except BaseException:
        conn.execute("ROLLBACK")
        raise


def audit(conn: sqlite3.Connection, action: str, entity: str | None = None, entity_id: str | None = None,
          details: dict | None = None, actor: str = "system") -> None:
    conn.execute(
        "INSERT INTO audit_log(ts, actor, action, entity, entity_id, details) VALUES (?,?,?,?,?,?)",
        (now_iso(), actor, action, entity, entity_id, json.dumps(details or {}, ensure_ascii=False)),
    )


def rows(conn: sqlite3.Connection, sql: str, params: tuple | dict = ()) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def one(conn: sqlite3.Connection, sql: str, params: tuple | dict = ()) -> dict | None:
    r = conn.execute(sql, params).fetchone()
    return dict(r) if r else None
