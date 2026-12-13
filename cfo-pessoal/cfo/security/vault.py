"""Cofre local de documentos originais.

- O original é guardado CIFRADO em data/processed/<doc_id>.enc (chmod 600), com verificação de integridade.
- O arquivo em texto puro na inbox só é removido se CFO_INBOX_REMOVE_PLAINTEXT=1 E a cópia cifrada
  for verificada (decifrar e comparar SHA-256). Padrão: NÃO remove (decisão do usuário).
- Para leitura, decifra para data/tmp/ (chmod 600) e o chamador deve limpar com wipe_tmp().
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

from ..config import get_settings
from .crypto import dec_bytes, enc_bytes


def _write_private(path: Path, data: bytes) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)


def store(src: Path, doc_id: str) -> Path:
    s = get_settings()
    s.processed.mkdir(parents=True, exist_ok=True)
    raw = src.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    dst = s.processed / f"{doc_id}.enc"
    _write_private(dst, enc_bytes(raw))
    if hashlib.sha256(dec_bytes(dst.read_bytes())).hexdigest() != digest:
        dst.unlink()
        raise RuntimeError("Falha na verificação da cópia cifrada; original mantido")
    if os.environ.get("CFO_INBOX_REMOVE_PLAINTEXT") == "1":
        _overwrite_and_remove(src)
    return dst


def tmp_dir() -> Path:
    d = get_settings().data_dir / "tmp"
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    return d


def open_temp(doc_id: str, ext: str) -> Path:
    """Decifra o original para leitura local temporária. Chame wipe_tmp() depois."""
    s = get_settings()
    data = dec_bytes((s.processed / f"{doc_id}.enc").read_bytes())
    out = tmp_dir() / f"{doc_id}{ext}"
    _write_private(out, data)
    return out


def _overwrite_and_remove(p: Path) -> None:
    """Melhor esforço: sobrescreve antes de remover (SSDs/journaling podem manter cópias)."""
    size = p.stat().st_size
    with open(p, "r+b") as f:
        f.write(b"\0" * size)
        f.flush()
        os.fsync(f.fileno())
    p.unlink()


def wipe_tmp() -> int:
    d = get_settings().data_dir / "tmp"
    n = 0
    if d.exists():
        for p in d.iterdir():
            if p.is_file():
                _overwrite_and_remove(p)
                n += 1
    return n
