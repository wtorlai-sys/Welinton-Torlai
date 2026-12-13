"""Cadastro de instituições, contas, cartões, lançamentos, faturas e parcelamentos.

Todas as escritas passam por aqui: deduplicação, cifragem de campos sensíveis e trilha de auditoria.
"""
from __future__ import annotations

import sqlite3
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, timedelta

from ..database.db import audit, new_id, now_iso, one, rows, tx
from ..security.crypto import dec, enc, fingerprint
from ..security.redact import last4 as only_last4
from ..security.secrets_guard import scrub
from .categorize import classify, norm, split_installment
from .money import add_months, month_of, safe_day

KNOWN_BANK_CODES = {"nubank": "260", "nu pagamentos": "260", "bradesco": "237", "itau": "341", "itaú": "341",
                    "banco do brasil": "001", "caixa": "104", "santander": "033", "inter": "077", "c6": "336"}


# ---------------------------------------------------------------- cadastros
def get_or_create_institution(conn: sqlite3.Connection, name: str) -> str:
    name = name.strip()
    r = one(conn, "SELECT id FROM institutions WHERE lower(name)=lower(?)", (name,))
    if r:
        return r["id"]
    iid = new_id("inst")
    conn.execute("INSERT INTO institutions(id,name,code,created_at) VALUES (?,?,?,?)",
                 (iid, name, KNOWN_BANK_CODES.get(name.lower()), now_iso()))
    audit(conn, "create", "institution", iid, {"name": name})
    return iid


def add_account(conn: sqlite3.Connection, institution: str, name: str = "Conta", type: str = "checking",
                opening_balance_cents: int = 0, opening_balance_date: str | None = None) -> str:
    iid = get_or_create_institution(conn, institution)
    r = one(conn, "SELECT id FROM accounts WHERE institution_id=? AND lower(name)=lower(?)", (iid, name))
    if r:
        return r["id"]
    aid = new_id("acc")
    conn.execute(
        "INSERT INTO accounts(id,institution_id,name,type,opening_balance_cents,opening_balance_date,created_at)"
        " VALUES (?,?,?,?,?,?,?)", (aid, iid, name, type, opening_balance_cents, opening_balance_date, now_iso()))
    audit(conn, "create", "account", aid, {"institution": institution, "type": type})
    return aid


def add_card(conn: sqlite3.Connection, institution: str, name: str = "Cartão", *, last4: str | None = None,
             closing_day: int | None = None, due_day: int | None = None, credit_limit_cents: int | None = None,
             opening_debt_cents: int = 0, opening_debt_date: str | None = None) -> str:
    iid = get_or_create_institution(conn, institution)
    r = one(conn, "SELECT id FROM cards WHERE institution_id=? AND lower(name)=lower(?)", (iid, name))
    if r:
        return r["id"]
    cid = new_id("card")
    conn.execute(
        "INSERT INTO cards(id,institution_id,name,last4,closing_day,due_day,credit_limit_cents,limit_updated_at,"
        "opening_debt_cents,opening_debt_date,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (cid, iid, name, only_last4(last4), closing_day, due_day, credit_limit_cents,
         now_iso() if credit_limit_cents is not None else None, opening_debt_cents, opening_debt_date, now_iso()))
    audit(conn, "create", "card", cid, {"institution": institution})
    return cid


def find_account(conn: sqlite3.Connection, institution: str, name: str | None = None) -> dict | None:
    sql = ("SELECT a.* FROM accounts a JOIN institutions i ON i.id=a.institution_id "
           "WHERE lower(i.name)=lower(?)")
    params: list = [institution]
    if name:
        sql += " AND lower(a.name)=lower(?)"
        params.append(name)
    found = rows(conn, sql + " ORDER BY a.created_at", tuple(params))
    return found[0] if found else None


def find_card(conn: sqlite3.Connection, institution: str, name: str | None = None) -> dict | None:
    sql = "SELECT c.* FROM cards c JOIN institutions i ON i.id=c.institution_id WHERE lower(i.name)=lower(?)"
    params: list = [institution]
    if name:
        sql += " AND lower(c.name)=lower(?)"
        params.append(name)
    found = rows(conn, sql + " ORDER BY c.created_at", tuple(params))
    return found[0] if found else None


# ---------------------------------------------------------------- faturas
def statement_month_for(card: dict, d: date) -> str:
    """Mês (de vencimento) da fatura em que uma compra feita em `d` cai, pelas datas de fechamento/vencimento."""
    closing = card.get("closing_day")
    due = card.get("due_day")
    if not closing or not due:
        return month_of(d)
    close_ym = month_of(d) if d <= safe_day(month_of(d), closing) else add_months(month_of(d), 1)
    # vencimento é depois do fechamento; se due_day < closing_day, vence no mês seguinte ao fechamento
    return close_ym if due > closing else add_months(close_ym, 1)


def statement_dates(card: dict, ref_month: str) -> tuple[str | None, str | None]:
    if not card.get("closing_day") or not card.get("due_day"):
        return None, None
    due = safe_day(ref_month, card["due_day"])
    close_ym = ref_month if card["due_day"] > card["closing_day"] else add_months(ref_month, -1)
    return safe_day(close_ym, card["closing_day"]).isoformat(), due.isoformat()


def get_or_create_statement(conn: sqlite3.Connection, card_id: str, ref_month: str, *, origin: str,
                            closing_date: str | None = None, due_date: str | None = None,
                            total_cents: int | None = None, minimum_cents: int | None = None,
                            document_id: str | None = None, ref_date: date | None = None) -> str:
    card = one(conn, "SELECT * FROM cards WHERE id=?", (card_id,))
    r = one(conn, "SELECT * FROM card_statements WHERE card_id=? AND ref_month=?", (card_id, ref_month))
    c_def, d_def = statement_dates(card, ref_month)
    closing_date = closing_date or c_def
    due_date = due_date or d_def
    if r:
        updates = {k: v for k, v in (("closing_date", closing_date), ("due_date", due_date),
                                      ("total_cents", total_cents), ("minimum_cents", minimum_cents),
                                      ("document_id", document_id)) if v is not None}
        if updates:
            conn.execute(f"UPDATE card_statements SET {', '.join(k + '=?' for k in updates)} WHERE id=?",
                         (*updates.values(), r["id"]))
        return r["id"]
    from ..database.db import today
    t = ref_date or today()
    status = "closed" if closing_date and t.isoformat() > closing_date else "open"
    sid = new_id("stmt")
    conn.execute(
        "INSERT INTO card_statements(id,card_id,ref_month,closing_date,due_date,total_cents,minimum_cents,status,"
        "origin,document_id,imported_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (sid, card_id, ref_month, closing_date, due_date, total_cents, minimum_cents, status, origin,
         document_id, now_iso()))
    return sid


# ---------------------------------------------------------------- lançamentos
@dataclass
class TxIn:
    date: str
    amount_cents: int
    description: str = ""
    counterparty: str | None = None
    category: str | None = None
    kind: str | None = None
    external_id: str | None = None
    ref_month: str | None = None          # fatura (cartão)
    notes: str | None = None
    validation_status: str = "imported"
    extra: dict = field(default_factory=dict)


@dataclass
class ImportResult:
    inserted: list[str] = field(default_factory=list)
    duplicates: int = 0
    queued: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {"inserted": len(self.inserted), "duplicates": self.duplicates, "queued_for_review": len(self.queued)}


def _fp(owner: str, t: TxIn, occurrence: int) -> str:
    if t.external_id:
        return fingerprint("ext", owner, t.external_id)
    base, n, total = split_installment(t.description or "")
    return fingerprint("tx", owner, t.date, t.amount_cents, norm(base), n, total, occurrence)


def import_transactions(conn: sqlite3.Connection, items: list[TxIn], *, account_id: str | None = None,
                        card_id: str | None = None, origin: str, document_id: str | None = None,
                        statement_ref_month: str | None = None) -> ImportResult:
    """Insere lançamentos com deduplicação. Exatamente um de account_id/card_id."""
    assert (account_id is None) != (card_id is None)
    owner = account_id or card_id
    card = one(conn, "SELECT * FROM cards WHERE id=?", (card_id,)) if card_id else None
    res = ImportResult()
    seen: Counter = Counter()
    with tx(conn):
        for t in items:
            key = (t.date, t.amount_cents, norm(t.description))
            seen[key] += 1
            fp = _fp(owner, t, seen[key])
            if one(conn, "SELECT 1 AS x FROM transactions WHERE fingerprint=?", (fp,)):
                res.duplicates += 1
                continue
            kind, cat = classify(t.description, t.amount_cents, is_card=card is not None, conn=conn)
            kind = t.kind or kind
            cat = t.category or cat
            stmt_id = plan_id = None
            inst_no = inst_total = None
            if card:
                base, inst_no, inst_total = split_installment(t.description or "")
                d = date.fromisoformat(t.date)
                ref = t.ref_month or statement_ref_month
                if inst_no and not ref:
                    ref = add_months(statement_month_for(card, d), inst_no - 1)
                ref = ref or statement_month_for(card, d)
                stmt_id = get_or_create_statement(conn, card["id"], ref, origin=origin)
                if inst_no and kind == "expense":
                    plan_id = _get_or_create_plan(conn, card["id"], base, t.date, -t.amount_cents,
                                                  inst_total, add_months(ref, -(inst_no - 1)), cat)
            tid = new_id("tx")
            conn.execute(
                "INSERT INTO transactions(id,account_id,card_id,date,amount_cents,description_enc,counterparty_enc,"
                "category,kind,statement_id,installment_plan_id,installment_no,installment_total,fingerprint,origin,"
                "document_id,external_id,validation_status,imported_at,notes_enc) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (tid, account_id, card_id, t.date, t.amount_cents, enc(scrub(t.description)), enc(scrub(t.counterparty)), cat,
                 kind, stmt_id, plan_id, inst_no, inst_total, fp, origin, document_id, t.external_id,
                 t.validation_status, now_iso(), enc(scrub(t.notes)) if t.notes else None))
            res.inserted.append(tid)
        audit(conn, "import_transactions", "account" if account_id else "card", owner,
              {"origin": origin, **res.as_dict()})
    return res


def _get_or_create_plan(conn, card_id, base_desc, purchase_date, installment_cents, total, first_ref, cat) -> str:
    pfp = fingerprint("plan", card_id, norm(base_desc), installment_cents, total, first_ref)
    r = one(conn, "SELECT id FROM installment_plans WHERE plan_fp=?", (pfp,))
    if r:
        return r["id"]
    pid = new_id("plan")
    conn.execute(
        "INSERT INTO installment_plans(id,card_id,plan_fp,description_enc,purchase_date,installment_cents,"
        "total_installments,first_ref_month,category,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (pid, card_id, pfp, enc(base_desc), purchase_date, installment_cents, total, first_ref, cat, now_iso()))
    return pid


def add_balance_snapshot(conn: sqlite3.Connection, account_id: str, d: str, balance_cents: int, origin: str,
                         document_id: str | None = None) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO balance_snapshots(id,account_id,date,balance_cents,origin,document_id,imported_at)"
        " VALUES (?,?,?,?,?,?,?)", (new_id("bal"), account_id, d, balance_cents, origin, document_id, now_iso()))
    audit(conn, "balance_snapshot", "account", account_id, {"date": d, "origin": origin})


def update_card_limit(conn: sqlite3.Connection, card_id: str, limit_cents: int) -> None:
    conn.execute("UPDATE cards SET credit_limit_cents=?, limit_updated_at=? WHERE id=?",
                 (limit_cents, now_iso(), card_id))
    audit(conn, "update_limit", "card", card_id)


def recategorize(conn: sqlite3.Connection, tx_id: str, category: str, kind: str | None = None,
                 learn_pattern: str | None = None) -> None:
    with tx(conn):
        if kind:
            conn.execute("UPDATE transactions SET category=?, kind=?, validation_status='confirmed' WHERE id=?",
                         (category, kind, tx_id))
        else:
            conn.execute("UPDATE transactions SET category=?, validation_status='confirmed' WHERE id=?",
                         (category, tx_id))
        if learn_pattern:
            conn.execute("INSERT OR REPLACE INTO category_rules(id,pattern,category,kind,priority,created_at) "
                         "VALUES (?,?,?,?,?,?)", (new_id("rule"), norm(learn_pattern), category, kind, 10, now_iso()))
        audit(conn, "recategorize", "transaction", tx_id, {"category": category, "kind": kind}, actor="user")


def tx_view(r: dict) -> dict:
    """Linha de transação com campos decifrados (para exibição)."""
    out = dict(r)
    out["description"] = dec(out.pop("description_enc", None))
    out["counterparty"] = dec(out.pop("counterparty_enc", None))
    out["notes"] = dec(out.pop("notes_enc", None))
    out.pop("fingerprint", None)
    return out


def list_transactions(conn: sqlite3.Connection, start: str | None = None, end: str | None = None,
                      account_id: str | None = None, card_id: str | None = None) -> list[dict]:
    sql, p = "SELECT * FROM transactions WHERE 1=1", []
    if start:
        sql += " AND date>=?"; p.append(start)
    if end:
        sql += " AND date<=?"; p.append(end)
    if account_id:
        sql += " AND account_id=?"; p.append(account_id)
    if card_id:
        sql += " AND card_id=?"; p.append(card_id)
    return [tx_view(r) for r in rows(conn, sql + " ORDER BY date, imported_at", tuple(p))]


def days_between(a: str, b: str) -> int:
    return abs((date.fromisoformat(a) - date.fromisoformat(b)).days)


def date_window(d: str, days: int) -> tuple[str, str]:
    x = date.fromisoformat(d)
    return (x - timedelta(days=days)).isoformat(), (x + timedelta(days=days)).isoformat()
