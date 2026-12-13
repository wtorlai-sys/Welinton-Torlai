"""Origem da chave mestra. Ordem de prioridade:

1. CFO_MASTER_KEY_FILE  — arquivo com a chave FORA do projeto (recomendado; ex.: ~/.config/cfo-pessoal/master.key, chmod 600)
2. CFO_KEY_MODE=passphrase — chave derivada de senha (scrypt) digitada no terminal; nada da chave fica em disco
3. CFO_MASTER_KEY       — variável de ambiente (ou .env do projeto, chmod 600) — o modo mais fraco

A chave NUNCA vai para o banco, logs, relatórios ou para a IA.
"""
from __future__ import annotations

import base64
import getpass
import os
import stat
from pathlib import Path

from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


class KeyError_(RuntimeError):
    pass


def _check_private(path: Path) -> None:
    mode = path.stat().st_mode
    if mode & (stat.S_IRWXG | stat.S_IRWXO):
        raise KeyError_(f"Permissões inseguras em {path.name}: rode `chmod 600` nele")


def derive_from_passphrase(passphrase: str, salt: bytes) -> str:
    if len(passphrase) < 12:
        raise KeyError_("Senha mestra deve ter pelo menos 12 caracteres")
    kdf = Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1)
    return base64.urlsafe_b64encode(kdf.derive(passphrase.encode())).decode()


def key_source() -> str:
    if os.environ.get("CFO_MASTER_KEY_FILE"):
        return "file"
    if os.environ.get("CFO_KEY_MODE") == "passphrase":
        return "passphrase"
    if os.environ.get("CFO_MASTER_KEY"):
        return "env"
    return "none"


_cache: dict[str, str] = {}


def load_master_key() -> str:
    if "k" in _cache:
        return _cache["k"]
    src = key_source()
    if src == "file":
        p = Path(os.environ["CFO_MASTER_KEY_FILE"]).expanduser()
        if not p.exists():
            raise KeyError_("CFO_MASTER_KEY_FILE aponta para arquivo inexistente")
        _check_private(p)
        k = p.read_text().strip()
    elif src == "passphrase":
        from ..config import get_settings
        salt_p = get_settings().db_path.parent / "key.salt"
        if not salt_p.exists():
            salt_p.parent.mkdir(parents=True, exist_ok=True)
            salt_p.write_bytes(os.urandom(16))
            os.chmod(salt_p, 0o600)
        pw = os.environ.get("CFO_PASSPHRASE") or getpass.getpass("Senha mestra do CFO Pessoal: ")
        k = derive_from_passphrase(pw, salt_p.read_bytes())
    elif src == "env":
        k = os.environ["CFO_MASTER_KEY"]
    else:
        raise KeyError_("Nenhuma chave mestra configurada. Rode: ./cfo.sh init")
    _cache["k"] = k
    return k


def clear_cache() -> None:
    _cache.clear()
