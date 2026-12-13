"""Backups cifrados: banco (.enc) + documentos (.enc) + manifesto, empacotados e cifrados de novo.

- Arquivo: data/backups/cfo-backup-AAAAMMDD-HHMMSS.cfobak (chmod 600)
- Pode usar uma SENHA DE BACKUP separada (CFO_BACKUP_PASSPHRASE ou digitada): assim o backup
  continua protegido mesmo que a chave mestra vaze, e pode ser restaurado em outro computador.
- Restaurar NUNCA sobrescreve dados existentes: extrai para uma pasta nova.
- Nenhum backup é apagado automaticamente.
"""
from __future__ import annotations

import getpass
import hashlib
import io
import json
import os
import tarfile
from datetime import datetime
from pathlib import Path

from cryptography.fernet import Fernet

from ..config import get_settings
from .crypto import dec_bytes, enc_bytes
from .keys import derive_from_passphrase

MAGIC = b"CFOBAK1"


def _fernet_for(passphrase: str | None, salt: bytes) -> Fernet | None:
    if not passphrase:
        return None
    return Fernet(derive_from_passphrase(passphrase, salt).encode())


def create(passphrase: str | None = None, out_dir: Path | None = None) -> dict:
    s = get_settings()
    from ..database.db import encrypted_db_path
    files = []
    dbp = encrypted_db_path(s)
    if dbp.exists():
        files.append(("db/" + dbp.name, dbp))
    for p in sorted(s.processed.glob("*.enc")):
        files.append(("processed/" + p.name, p))
    buf = io.BytesIO()
    manifest = {"created_at": datetime.now().isoformat(timespec="seconds"), "files": []}
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for arc, p in files:
            data = p.read_bytes()
            manifest["files"].append({"path": arc, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)})
            ti = tarfile.TarInfo(arc)
            ti.size = len(data)
            ti.mode = 0o600
            tar.addfile(ti, io.BytesIO(data))
        m = json.dumps(manifest).encode()
        ti = tarfile.TarInfo("manifest.json")
        ti.size = len(m)
        tar.addfile(ti, io.BytesIO(m))
    salt = os.urandom(16)
    payload = enc_bytes(buf.getvalue())             # camada 1: chave mestra
    f2 = _fernet_for(passphrase, salt)
    mode = b"P" if f2 else b"K"
    if f2:
        payload = f2.encrypt(payload)               # camada 2: senha de backup (opcional)
    out_dir = out_dir or s.backups
    out_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(out_dir, 0o700)
    out = out_dir / f"cfo-backup-{datetime.now():%Y%m%d-%H%M%S}.cfobak"
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(MAGIC + mode + salt + payload)
    return {"file": str(out), "files": len(files), "with_backup_passphrase": bool(f2),
            "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}


def _open(path: Path, passphrase: str | None) -> tarfile.TarFile:
    raw = path.read_bytes()
    if not raw.startswith(MAGIC):
        raise ValueError("Não é um backup do CFO Pessoal")
    mode, salt, payload = raw[7:8], raw[8:24], raw[24:]
    if mode == b"P":
        pw = passphrase or os.environ.get("CFO_BACKUP_PASSPHRASE") or getpass.getpass("Senha do backup: ")
        payload = _fernet_for(pw, salt).decrypt(payload)
    return tarfile.open(fileobj=io.BytesIO(dec_bytes(payload)), mode="r:gz")


def verify(path: Path, passphrase: str | None = None) -> dict:
    with _open(path, passphrase) as tar:
        manifest = json.loads(tar.extractfile("manifest.json").read())
        bad = [f["path"] for f in manifest["files"]
               if hashlib.sha256(tar.extractfile(f["path"]).read()).hexdigest() != f["sha256"]]
    return {"ok": not bad, "files": len(manifest["files"]), "corrupted": bad, "created_at": manifest["created_at"]}


def restore(path: Path, target: Path, passphrase: str | None = None) -> dict:
    if target.exists() and any(target.iterdir()):
        raise FileExistsError("Pasta de destino não está vazia; a restauração nunca sobrescreve dados")
    target.mkdir(parents=True, exist_ok=True)
    os.chmod(target, 0o700)
    with _open(path, passphrase) as tar:
        manifest = json.loads(tar.extractfile("manifest.json").read())
        for f in manifest["files"]:
            if ".." in f["path"] or f["path"].startswith("/"):
                raise ValueError("Caminho inválido no backup")
            dst = target / f["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as fh:
                fh.write(tar.extractfile(f["path"]).read())
    return {"restored_to": str(target), "files": len(manifest["files"])}


def list_backups() -> list[dict]:
    s = get_settings()
    return [{"file": p.name, "size": p.stat().st_size, "mtime": datetime.fromtimestamp(p.stat().st_mtime).isoformat()}
            for p in sorted(s.backups.glob("*.cfobak"))]
