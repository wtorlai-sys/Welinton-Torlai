import os
import re
import stat
from pathlib import Path

import pytest

from cfo.config import get_settings


def test_database_file_is_encrypted_on_disk():
    from cfo.core.ledger import add_account
    from cfo.database.db import connect, encrypted_db_path
    c = connect()
    add_account(c, "BancoFicticio", "Conta Secreta XYZ", opening_balance_cents=123456, opening_balance_date="2026-12-01")
    c.close()
    p = encrypted_db_path(get_settings())
    raw = p.read_bytes()
    assert not raw.startswith(b"SQLite format 3")
    assert b"BancoFicticio" not in raw and b"Conta Secreta" not in raw
    assert stat.S_IMODE(p.stat().st_mode) == 0o600
    c2 = connect()  # reabre e lê
    assert c2.execute("SELECT opening_balance_cents FROM accounts").fetchone()[0] == 123456
    c2.close()


def test_wrong_key_cannot_open(monkeypatch):
    from cryptography.fernet import Fernet
    from cfo.database.db import connect
    from cfo.security import keys
    connect().close()
    keys.clear_cache()
    monkeypatch.setenv("CFO_MASTER_KEY", Fernet.generate_key().decode())
    with pytest.raises(Exception):
        connect()


def test_concurrent_write_detected():
    from cfo.core.ledger import get_or_create_institution
    from cfo.database.db import ConcurrentWriteError, connect
    connect().close()
    a, b = connect(), connect()
    get_or_create_institution(a, "A"); a.close()
    get_or_create_institution(b, "B")
    with pytest.raises(ConcurrentWriteError):
        b.persist()


def test_no_plaintext_sensitive_fields(conn):
    from cfo.core.ledger import TxIn, add_account, import_transactions
    acc = add_account(conn, "Nubank")
    import_transactions(conn, [TxIn("2026-12-01", -1000, "PIX ENVIADO - Fulano de Tal")], account_id=acc, origin="manual")
    row = conn.execute("SELECT description_enc FROM transactions").fetchone()[0]
    assert "Fulano" not in row


def test_secrets_are_scrubbed_before_storage(conn):
    from cfo.core.ledger import TxIn, add_account, import_transactions, list_transactions
    acc = add_account(conn, "Nubank")
    import_transactions(conn, [TxIn("2026-12-01", -1000, "compra senha: 123456 cartao 4111 1111 1111 1111")],
                        account_id=acc, origin="manual")
    d = list_transactions(conn)[0]["description"]
    assert "123456" not in d and "4111 1111 1111 1111" not in d and "****1111" in d


def test_card_stores_only_last4(conn):
    from cfo.core.ledger import add_card
    cid = add_card(conn, "Nubank", last4="5555 4444 3333 1111")
    assert conn.execute("SELECT last4 FROM cards WHERE id=?", (cid,)).fetchone()[0] == "1111"


def test_schema_has_no_credential_columns(conn):
    cols = " ".join(r[1] for t in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                    for r in conn.execute(f"PRAGMA table_info({t[0]})"))
    assert not re.search(r"password|senha|token|otp|cvv|pin\b|card_number", cols, re.I)


def test_anonymizer_removes_personal_data(monkeypatch):
    monkeypatch.setenv("CFO_OWNER_NAMES", "Maria Fictícia Souza")
    from cfo.security.anonymize import Anonymizer
    text = ("Funcionário: Maria Fictícia Souza  CPF 123.456.789-09  Matrícula 004512\n"
            "Rua das Flores, 123 apto 4 - CEP 01234-567  Agência 1234 Conta 98765-4\n"
            "PIX ENVIADO - João Pereira Lima  email joao@exemplo.com  tel (11) 98765-4321\n"
            "Salário líquido R$ 3.456,78  Vencimento 10/12/2026  Supermercado Bom Preço")
    an = Anonymizer()
    out = an.anonymize(text)
    for leaked in ("Maria", "123.456.789-09", "004512", "Flores", "01234-567", "98765-4", "João Pereira",
                   "joao@exemplo.com", "98765-4321"):
        assert leaked not in out, leaked
    assert "R$ 3.456,78" in out and "10/12/2026" in out and "Supermercado" in out
    assert an.anonymize("CPF 123.456.789-09") == "CPF [CPF_1]"  # marcador consistente


def test_vault_stores_encrypted_and_verifies(tmp_path):
    from cfo.security import vault
    src = tmp_path / "holerite_ficticio.pdf"
    src.write_bytes(b"%PDF-1.4 conteudo ficticio NOME SECRETO")
    dst = vault.store(src, "doc_test")
    assert b"NOME SECRETO" not in dst.read_bytes() and stat.S_IMODE(dst.stat().st_mode) == 0o600
    assert src.exists()  # padrão: original não é apagado sem autorização
    tmp = vault.open_temp("doc_test", ".pdf")
    assert tmp.read_bytes().endswith(b"NOME SECRETO")
    assert vault.wipe_tmp() == 1 and not tmp.exists()


def test_backup_roundtrip_with_passphrase(tmp_path):
    from cfo.core.ledger import add_account
    from cfo.database.db import connect
    from cfo.security import backup
    c = connect(); add_account(c, "BancoX"); c.close()
    info = backup.create(passphrase="senha-de-backup-longa")
    raw = Path(info["file"]).read_bytes()
    assert b"BancoX" not in raw and stat.S_IMODE(Path(info["file"]).stat().st_mode) == 0o600
    assert backup.verify(Path(info["file"]), "senha-de-backup-longa")["ok"]
    with pytest.raises(Exception):
        backup.verify(Path(info["file"]), "senha-errada-123456")
    out = backup.restore(Path(info["file"]), tmp_path / "restore", "senha-de-backup-longa")
    assert out["files"] >= 1
    with pytest.raises(FileExistsError):  # nunca sobrescreve
        backup.restore(Path(info["file"]), tmp_path / "restore", "senha-de-backup-longa")


def test_integrations_are_read_only():
    from cfo.integrations.base import BankConnector, ForbiddenOperation, ReadOnlyHTTP
    http = ReadOnlyHTTP("https://api.exemplo.invalid", auth_post_paths=("/auth",))
    for method, path in (("POST", "/payments"), ("PUT", "/accounts"), ("DELETE", "/x"), ("PATCH", "/y")):
        with pytest.raises(ForbiddenOperation):
            http.request(method, path)

    class Dummy(BankConnector):
        def list_accounts(self): return []
        def list_transactions(self, a, s, e): return []
    for op in ("pay_boleto", "send_pix", "transfer", "redeem_investment"):
        with pytest.raises(ForbiddenOperation):
            getattr(Dummy(), op)


def test_codebase_has_no_transaction_execution():
    root = Path(__file__).resolve().parent.parent / "cfo"
    bad = re.compile(r"def\s+(pay_\w*|\w*_pay|send_pix|make_pix|do_pix|\w*execute_(payment|transfer)\w*|make_transfer|"
                     r"transfer_funds|withdraw\w*|redeem_\w*|invest_now|apply_to_\w*|contract_\w*)\s*\(", re.I)
    offenders = [str(p) for p in root.rglob("*.py") if bad.search(p.read_text(encoding="utf-8"))]
    assert not offenders, offenders


def test_gitignore_covers_financial_data():
    import subprocess
    repo = Path(__file__).resolve().parents[2]
    probes = ["cfo-pessoal/.env", "cfo-pessoal/data/inbox/x.pdf", "cfo-pessoal/data/db/cfo.sqlite3.enc",
              "cfo-pessoal/data/backups/b.cfobak", "cfo-pessoal/data/processed/a.enc", "cfo-pessoal/data/tmp/t.png"]
    out = subprocess.run(["git", "-C", str(repo), "check-ignore", *probes], capture_output=True, text=True).stdout.split()
    assert set(out) == set(probes)


def test_key_file_permissions_enforced(tmp_path, monkeypatch):
    from cryptography.fernet import Fernet
    from cfo.security import keys
    kp = tmp_path / "master.key"
    kp.write_text(Fernet.generate_key().decode())
    os.chmod(kp, 0o644)
    monkeypatch.setenv("CFO_MASTER_KEY_FILE", str(kp))
    keys.clear_cache()
    with pytest.raises(keys.KeyError_):
        keys.load_master_key()
    os.chmod(kp, 0o600)
    assert keys.load_master_key()


def test_file_validation_rejects_disguised_files(tmp_path):
    from cfo.document_processor.detect import InvalidFile, validate_file
    fake = tmp_path / "fatura.pdf"
    fake.write_bytes(b"MZ\x90\x00 executavel disfarcado")
    with pytest.raises(InvalidFile):
        validate_file(fake)
    with pytest.raises(InvalidFile):
        (tmp_path / "x.exe").write_bytes(b"1"); validate_file(tmp_path / "x.exe")
