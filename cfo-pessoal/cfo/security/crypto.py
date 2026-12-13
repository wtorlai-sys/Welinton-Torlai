"""Criptografia em repouso.

- Chave mestra Fernet (AES-128-CBC + HMAC-SHA256) em CFO_MASTER_KEY (env ou .env com chmod 600).
- Campos textuais sensíveis (descrições, beneficiários, códigos de barras, extrações) são cifrados.
- Documentos importados são guardados cifrados em data/processed/*.enc.
- Impressões digitais (dedup) usam HMAC com subchave derivada — não revelam o conteúdo.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from functools import lru_cache
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


class KeyMissing(RuntimeError):
    pass


def generate_key() -> str:
    return Fernet.generate_key().decode()


@lru_cache(maxsize=4)
def _fernet(key: str) -> Fernet:
    return Fernet(key.encode())


def master_key() -> str:
    from .keys import KeyError_, load_master_key
    try:
        return load_master_key()
    except KeyError_ as e:
        raise KeyMissing(str(e)) from e


@lru_cache(maxsize=4)
def _hmac_key(key: str) -> bytes:
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=b"cfo-pessoal-fp", info=b"fingerprint").derive(
        base64.urlsafe_b64decode(key))


def enc(text: str | None) -> str | None:
    if text is None:
        return None
    return _fernet(master_key()).encrypt(str(text).encode()).decode()


def dec(token: str | None) -> str | None:
    if token is None:
        return None
    try:
        return _fernet(master_key()).decrypt(token.encode()).decode()
    except InvalidToken as e:
        raise RuntimeError("Falha ao decifrar: chave mestra incorreta ou dado corrompido") from e


def enc_bytes(data: bytes) -> bytes:
    return _fernet(master_key()).encrypt(data)


def dec_bytes(data: bytes) -> bytes:
    return _fernet(master_key()).decrypt(data)


def fingerprint(*parts: object) -> str:
    msg = "\x1f".join("" if p is None else str(p) for p in parts).encode()
    return hmac.new(_hmac_key(master_key()), msg, hashlib.sha256).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def new_token(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)


def write_secret_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    os.chmod(path, 0o600)
