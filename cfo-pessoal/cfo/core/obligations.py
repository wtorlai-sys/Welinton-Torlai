"""Boletos/contas a pagar, dívidas (empréstimos/financiamentos), valores a receber e fila de pendências."""
from __future__ import annotations

import json
import sqlite3
from datetime import date

from ..database.db import audit, new_id, now_iso, one, rows, today, tx
from ..document_processor import boleto as boleto_mod
from ..security.crypto import dec, enc, fingerprint
from ..security.secrets_guard import scrub
from .categorize import classify, norm


# ---------------------------------------------------------------- fila de pendências
def queue(conn: sqlite3.Connection, kind: str, message: str, *, ref_table: str | None = None,
          ref_id: str | None = None, payload: dict | None = None) -> str | None:
    """Abre uma pendência para decisão humana. Idempotente por (kind, ref_table, ref_id)."""
    if ref_id and one(conn, "SELECT id FROM review_queue WHERE kind=? AND ref_table IS ? AND ref_id=? AND status='open'",
                      (kind, ref_table, ref_id)):
        return None
    qid = new_id("rq")
    conn.execute("INSERT INTO review_queue(id,kind,ref_table,ref_id,message,payload_enc,created_at) VALUES (?,?,?,?,?,?,?)",
                 (qid, kind, ref_table, ref_id, message, enc(json.dumps(payload, ensure_ascii=False)) if payload else None,
                  now_iso()))
    return qid


def open_queue(conn: sqlite3.Connection) -> list[dict]:
    out = []
    for r in rows(conn, "SELECT * FROM review_queue WHERE status='open' ORDER BY created_at"):
        r["payload"] = json.loads(dec(r.pop("payload_enc")) or "null") if r.get("payload_enc") else None
        out.append(r)
    return out


def resolve_queue(conn: sqlite3.Connection, qid: str, accept: bool, note: str = "") -> dict:
    """accept=True executa a ação proposta no payload (ex.: cadastrar boleto suspeito de duplicidade)."""
    item = one(conn, "SELECT * FROM review_queue WHERE id=?", (qid,))
    if not item or item["status"] != "open":
        raise ValueError("Pendência inexistente ou já resolvida")
    payload = json.loads(dec(item["payload_enc"])) if item["payload_enc"] else {}
    result: dict = {"id": qid, "accepted": accept}
    with tx(conn):
        if accept and payload.get("action") == "insert_bill":
            result["bill_id"] = add_bill(conn, **payload["data"], force=True)
        elif accept and payload.get("action") == "commit_document":
            from .commit import commit_document
            result["commit"] = commit_document(conn, payload["document_id"], confirmed_by_user=True)
        elif accept and payload.get("action") == "link_transfer":
            link_transfer(conn, payload["out_id"], payload["in_id"])
        elif accept and payload.get("action") == "mark_bill_paid":
            mark_bill_paid(conn, payload["bill_id"], payload["paid_date"], payload["amount_cents"], payload.get("tx_id"))
        elif not accept and payload.get("action") == "commit_document":
            conn.execute("UPDATE documents SET status='rejected' WHERE id=?", (payload["document_id"],))
        conn.execute("UPDATE review_queue SET status=?, resolution=?, resolved_at=? WHERE id=?",
                     ("resolved" if accept else "dismissed", note or ("aceito" if accept else "rejeitado"), now_iso(), qid))
        audit(conn, "resolve_queue", "review_queue", qid, {"accept": accept}, actor="user")
    return result


# ---------------------------------------------------------------- boletos
def add_bill(conn: sqlite3.Connection, payee: str, amount_cents: int | None = None, due_date: str | None = None, *,
             barcode: str | None = None, cnpj: str | None = None, description: str | None = None,
             category: str | None = None, recurring: bool = False, origin: str = "manual",
             document_id: str | None = None, validation_status: str = "imported", force: bool = False,
             status: str = "pending") -> str | None:
    """Cadastra uma obrigação. Retorna id, ou None se foi para a fila por suspeita de duplicidade."""
    bc_fp = None
    if barcode:
        info = boleto_mod.parse(barcode, ref=today())
        if info is None:
            raise ValueError("Linha digitável/código de barras com tamanho inválido")
        if not info.valid:
            raise ValueError("Linha digitável inválida: " + "; ".join(info.errors))
        if amount_cents is None:
            amount_cents = info.amount_cents
        elif info.amount_cents and info.amount_cents != amount_cents:
            queue(conn, "amount_outlier", "Valor do boleto difere do valor codificado no código de barras",
                  payload={"informado": amount_cents, "codigo": info.amount_cents})
        if due_date is None and info.due_date:
            due_date = info.due_date.isoformat()
        bc_fp = fingerprint("barcode", info.barcode44)
        dup = one(conn, "SELECT id FROM bills WHERE barcode_fp=?", (bc_fp,))
        if dup:
            return dup["id"]  # mesmo código de barras = mesmo boleto; não duplica
    if not amount_cents or not due_date:
        raise ValueError("Valor e vencimento são obrigatórios (não foi possível extraí-los)")
    payee_fp = fingerprint("payee", norm(payee))
    data = dict(payee=payee, amount_cents=amount_cents, due_date=due_date, barcode=barcode, cnpj=cnpj,
                description=description, category=category, recurring=recurring, origin=origin,
                document_id=document_id, validation_status=validation_status)
    if not force:
        dup = one(conn, "SELECT id FROM bills WHERE payee_fp=? AND amount_cents=? AND due_date=? AND status!='cancelled'",
                  (payee_fp, amount_cents, due_date))
        if dup:
            queue(conn, "possible_duplicate", "Boleto com mesmo beneficiário, valor e vencimento de um já cadastrado",
                  ref_table="bills", ref_id=dup["id"], payload={"action": "insert_bill", "data": data})
            return None
    if category is None:
        _, category = classify(f"{payee} {description or ''}", -amount_cents, is_card=False, conn=conn)
    bid = new_id("bill")
    conn.execute(
        "INSERT INTO bills(id,payee_enc,payee_fp,cnpj_enc,amount_cents,due_date,barcode_enc,barcode_fp,description_enc,"
        "category,status,recurring,origin,document_id,validation_status,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (bid, enc(scrub(payee)), payee_fp, enc(cnpj), amount_cents, due_date, enc(barcode), bc_fp, enc(scrub(description)),
         category, status, int(recurring), origin, document_id, validation_status, now_iso()))
    audit(conn, "create", "bill", bid, {"origin": origin})
    _check_bill_outlier(conn, bid, payee_fp, amount_cents)
    return bid


def _check_bill_outlier(conn, bid, payee_fp, amount) -> None:
    hist = [r["amount_cents"] for r in rows(conn, "SELECT amount_cents FROM bills WHERE payee_fp=? AND id!=? "
                                            "AND status!='cancelled' ORDER BY due_date DESC LIMIT 6", (payee_fp, bid))]
    if len(hist) >= 2:
        avg = sum(hist) / len(hist)
        if avg and abs(amount - avg) / avg > 0.30:
            queue(conn, "amount_outlier", f"Conta {round((amount / avg - 1) * 100)}% diferente da média dos últimos "
                  f"{len(hist)} documentos do mesmo beneficiário", ref_table="bills", ref_id=bid)


def mark_bill_paid(conn: sqlite3.Connection, bill_id: str, paid_date: str, amount_cents: int | None = None,
                   tx_id: str | None = None) -> None:
    b = one(conn, "SELECT * FROM bills WHERE id=?", (bill_id,))
    conn.execute("UPDATE bills SET status='paid', paid_date=?, paid_amount_cents=?, paid_transaction_id=? WHERE id=?",
                 (paid_date, amount_cents or b["amount_cents"], tx_id, bill_id))
    if tx_id:
        conn.execute("UPDATE transactions SET kind='bill_payment', category=?, settles_id=? WHERE id=?",
                     (b["category"], bill_id, tx_id))
    audit(conn, "bill_paid", "bill", bill_id, {"with_tx": bool(tx_id)})


def cancel_bill(conn: sqlite3.Connection, bill_id: str) -> None:
    conn.execute("UPDATE bills SET status='cancelled' WHERE id=?", (bill_id,))
    audit(conn, "bill_cancelled", "bill", bill_id, actor="user")


def bill_status(b: dict, ref: date | None = None) -> str:
    ref = ref or today()
    if b["status"] == "pending" and b["due_date"] < ref.isoformat():
        return "overdue"
    return b["status"]


def list_bills(conn: sqlite3.Connection, only_open: bool = False) -> list[dict]:
    sql = "SELECT * FROM bills" + (" WHERE status='pending'" if only_open else "") + " ORDER BY due_date"
    out = []
    for b in rows(conn, sql):
        b["payee"] = dec(b.pop("payee_enc"))
        b["description"] = dec(b.pop("description_enc"))
        b["barcode"] = dec(b.pop("barcode_enc"))
        b["cnpj"] = dec(b.pop("cnpj_enc"))
        b["effective_status"] = bill_status(b)
        out.append(b)
    return out


# ---------------------------------------------------------------- dívidas
def add_liability(conn: sqlite3.Connection, creditor: str, kind: str, outstanding_cents: int, outstanding_date: str, *,
                  installment_cents: int | None = None, installments_remaining: int | None = None,
                  due_day: int | None = None, rate_desc: str | None = None, description: str | None = None,
                  origin: str = "manual", document_id: str | None = None) -> str:
    lid = new_id("liab")
    conn.execute(
        "INSERT INTO liabilities(id,creditor_enc,kind,description_enc,outstanding_cents,outstanding_date,installment_cents,"
        "installments_remaining,due_day,rate_desc,origin,document_id,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (lid, enc(creditor), kind, enc(description), outstanding_cents, outstanding_date, installment_cents,
         installments_remaining, due_day, rate_desc, origin, document_id, now_iso()))
    audit(conn, "create", "liability", lid, {"kind": kind})
    return lid


def update_liability_balance(conn: sqlite3.Connection, lid: str, outstanding_cents: int, as_of: str,
                             installments_remaining: int | None = None) -> None:
    conn.execute("UPDATE liabilities SET outstanding_cents=?, outstanding_date=?, "
                 "installments_remaining=COALESCE(?, installments_remaining) WHERE id=?",
                 (outstanding_cents, as_of, installments_remaining, lid))
    audit(conn, "update_balance", "liability", lid, {"as_of": as_of})


def settle_liability(conn: sqlite3.Connection, lid: str, evidence: str) -> None:
    """Quitação só com evidência (ex.: id do documento de quitação)."""
    if not evidence or not evidence.strip():
        raise ValueError("Informe a evidência da quitação (documento, comprovante)")
    conn.execute("UPDATE liabilities SET status='settled', outstanding_cents=0, settled_evidence=? WHERE id=?",
                 (evidence, lid))
    audit(conn, "settled", "liability", lid, actor="user")


def list_liabilities(conn: sqlite3.Connection, active_only: bool = True) -> list[dict]:
    out = []
    for r in rows(conn, "SELECT * FROM liabilities" + (" WHERE status='active'" if active_only else "")):
        r["creditor"] = dec(r.pop("creditor_enc"))
        r["description"] = dec(r.pop("description_enc"))
        out.append(r)
    return out


# ---------------------------------------------------------------- a receber
def add_receivable(conn: sqlite3.Connection, source: str, amount_cents: int, expected_date: str,
                   certainty: str = "confirmed") -> str:
    rid = new_id("recv")
    conn.execute("INSERT INTO receivables(id,source_enc,amount_cents,expected_date,status,certainty,created_at) "
                 "VALUES (?,?,?,?,?,?,?)", (rid, enc(source), amount_cents, expected_date, "expected", certainty, now_iso()))
    audit(conn, "create", "receivable", rid, {"certainty": certainty})
    return rid


def list_receivables(conn: sqlite3.Connection, open_only: bool = True) -> list[dict]:
    out = []
    for r in rows(conn, "SELECT * FROM receivables" + (" WHERE status='expected'" if open_only else "") +
                  " ORDER BY expected_date"):
        r["source"] = dec(r.pop("source_enc"))
        out.append(r)
    return out


# ---------------------------------------------------------------- transferências
def link_transfer(conn: sqlite3.Connection, out_id: str, in_id: str) -> str:
    gid = new_id("xfer")
    conn.execute("UPDATE transactions SET kind='transfer_out', category='Transferências', transfer_group_id=? WHERE id=?",
                 (gid, out_id))
    conn.execute("UPDATE transactions SET kind='transfer_in', category='Transferências', transfer_group_id=? WHERE id=?",
                 (gid, in_id))
    audit(conn, "link_transfer", "transaction", gid)
    return gid
