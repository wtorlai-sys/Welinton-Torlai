"""Testes usam SOMENTE dados fictícios e uma pasta temporária isolada — nunca data/ real."""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    from cryptography.fernet import Fernet
    from cfo.security import keys
    keys.clear_cache()
    for k in ("CFO_MASTER_KEY_FILE", "CFO_KEY_MODE", "CFO_OWNER_NAMES", "CFO_INBOX_REMOVE_PLAINTEXT"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("CFO_ENV_FILE", str(tmp_path / "none.env"))
    monkeypatch.setenv("CFO_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("CFO_MASTER_KEY", Fernet.generate_key().decode())
    monkeypatch.setenv("CFO_TODAY", "2026-12-13")
    yield
    keys.clear_cache()


@pytest.fixture
def conn():
    from cfo.database.db import connect
    c = connect(path=":memory:")
    yield c
    c.close()
