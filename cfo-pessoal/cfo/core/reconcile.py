"""Conciliação: evita contar duas vezes e liga as pontas de cada operação.

Regras aplicadas (todas idempotentes — pode rodar quantas vezes quiser):
1. Transferência entre contas próprias: saída em A + entrada em B, mesmo valor, até 2 dias -> não é renda nem despesa.
2. Pagamento de fatura: débito na conta (card_payment) + crédito no cartão ("pagamento recebido") -> liquidação,
   não despesa. Se o lado do cartão ainda não foi importado, o pagamento é atribuído ao cartão para abater a dívida.
3. Boleto pago: débito na conta com mesmo valor perto do vencimento -> boleto 'paid' (só com evidência).
4. Valores a receber: crédito com mesmo valor perto da data esperada -> 'received'.
5. Recorrências: mesma descrição em 3+ meses com valor parecido -> recurring=1.
6. Cobrança desconhecida: estabelecimento nunca visto, categoria 'Outros', valor >= R$ 50 -> fila de revisão.
"""
from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from datetime import date, timedelta

from ..database.db import audit, one, rows, tx
from ..security.crypto import dec
from .categorize import TRANSFER_HINT, norm
from .obligations import link_transfer, mark_bill_paid, queue


def _shift(d: str, n: int) -> str:
    return (date.fromisoformat(d) + timedelta(days=n)).isoformat()


def reconcile_all(conn: sqlite3.Connection) -> dict:
    with tx(conn):
        out = {
            "own_transfers": match_own_transfers(conn),
            "card_payments": match_card_payments(conn),
            "bills_paid": match_bill_payments(conn),
            "receivables": match_receivables(conn),
            "recurring": detect_recurring(conn),
            "unknown_charges": flag_unknown_charges(conn),
        }
        audit(conn, "reconcile", details=out)
    return out


def match_own_transfers(conn: sqlite3.Connection) -> int:
    n = 0
    outs = rows(conn, "SELECT * FROM transactions WHERE account_id IS NOT NULL AND amount_cents<0 AND transfer_group_id IS NULL"
                " AND kind IN ('transfer_out','expense') ORDER BY date")
    for o in outs:
        cands = rows(conn, "SELECT * FROM transactions WHERE account_id IS NOT NULL AND account_id!=? AND amount_cents=? "
                     "AND transfer_group_id IS NULL AND kind IN ('transfer_in','income') AND date BETWEEN ? AND ?",
                     (o["account_id"], -o["amount_cents"], _shift(o["date"], -2), _shift(o["date"], 2)))
        if not cands:
            continue
        i = cands[0]
        both_flagged = o["kind"] == "transfer_out" and i["kind"] == "transfer_in"
        hint = TRANSFER_HINT.search(norm(dec(o["description_enc"]))) and TRANSFER_HINT.search(norm(dec(i["description_enc"])))
        if len(cands) == 1 and (both_flagged or hint):
            link_transfer(conn, o["id"], i["id"])
            n += 1
        else:
            queue(conn, "possible_duplicate", "Possível transferência entre contas próprias (mesmo valor, datas próximas). "
                  "Se for, não é renda nem despesa.", ref_table="transactions", ref_id=o["id"],
                  payload={"action": "link_transfer", "out_id": o["id"], "in_id": i["id"]})
    return n


def _card_for_payment(conn, acc_tx: dict) -> str | None:
    cards = rows(conn, "SELECT c.id, i.name AS inst, c.institution_id FROM cards c JOIN institutions i ON i.id=c.institution_id "
                 "WHERE c.active=1")
    if not cards:
        return None
    if len(cards) == 1:
        return cards[0]["id"]
    d = norm(dec(acc_tx["description_enc"]))
    named = [c for c in cards if norm(c["inst"]) in d]
    if len(named) == 1:
        return named[0]["id"]
    acc = one(conn, "SELECT institution_id FROM accounts WHERE id=?", (acc_tx["account_id"],))
    same = [c for c in cards if c["institution_id"] == acc["institution_id"]]
    if len(same) == 1 and not named:
        return same[0]["id"]
    return None


def match_card_payments(conn: sqlite3.Connection) -> int:
    n = 0
    pays = rows(conn, "SELECT * FROM transactions WHERE account_id IS NOT NULL AND kind='card_payment' "
                "AND transfer_group_id IS NULL ORDER BY date")
    for p in pays:
        cands = rows(conn, "SELECT * FROM transactions WHERE card_id IS NOT NULL AND kind='card_payment_received' "
                     "AND transfer_group_id IS NULL AND amount_cents=? AND date BETWEEN ? AND ?",
                     (-p["amount_cents"], _shift(p["date"], -5), _shift(p["date"], 5)))
        target_card = _card_for_payment(conn, p)
        if target_card:
            cands = [c for c in cands if c["card_id"] == target_card] or cands
        if len(cands) >= 1:
            c = cands[0]
            gid = f"cardpay_{p['id']}"
            conn.execute("UPDATE transactions SET transfer_group_id=?, settles_id=? WHERE id IN (?,?)",
                         (gid, c["card_id"], p["id"], c["id"]))
            n += 1
        elif target_card:
            if p["settles_id"] != target_card:
                conn.execute("UPDATE transactions SET settles_id=? WHERE id=?", (target_card, p["id"]))
        else:
            queue(conn, "unmatched_payment", "Pagamento de fatura sem cartão identificado — informe de qual cartão é",
                  ref_table="transactions", ref_id=p["id"])
    return n


def match_bill_payments(conn: sqlite3.Connection) -> int:
    n = 0
    for b in rows(conn, "SELECT * FROM bills WHERE status='pending' ORDER BY due_date"):
        cands = rows(conn, "SELECT * FROM transactions WHERE account_id IS NOT NULL AND amount_cents=? "
                     "AND kind IN ('expense','bill_payment') AND settles_id IS NULL AND date BETWEEN ? AND ?",
                     (-b["amount_cents"], _shift(b["due_date"], -15), _shift(b["due_date"], 10)))
        if len(cands) == 1:
            mark_bill_paid(conn, b["id"], cands[0]["date"], b["amount_cents"], cands[0]["id"])
            n += 1
        elif len(cands) > 1:
            queue(conn, "unmatched_payment", f"{len(cands)} débitos podem ser o pagamento de um boleto; confirme qual",
                  ref_table="bills", ref_id=b["id"])
    return n


def match_receivables(conn: sqlite3.Connection) -> int:
    n = 0
    for r in rows(conn, "SELECT * FROM receivables WHERE status='expected'"):
        c = one(conn, "SELECT id FROM transactions WHERE account_id IS NOT NULL AND amount_cents=? AND kind IN "
                "('income','salary','transfer_in') AND date BETWEEN ? AND ? AND id NOT IN "
                "(SELECT received_transaction_id FROM receivables WHERE received_transaction_id IS NOT NULL)",
                (r["amount_cents"], _shift(r["expected_date"], -3), _shift(r["expected_date"], 7)))
        if c:
            conn.execute("UPDATE receivables SET status='received', received_transaction_id=? WHERE id=?", (c["id"], r["id"]))
            n += 1
    return n


_DIGITS = re.compile(r"[\d/*#-]+")


def merchant_key(desc: str | None) -> str:
    return _DIGITS.sub("", norm(desc)).strip()[:40]


def detect_recurring(conn: sqlite3.Connection) -> int:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for t in rows(conn, "SELECT id, date, amount_cents, description_enc, account_id, card_id FROM transactions "
                  "WHERE kind IN ('expense','bill_payment','income','salary') AND installment_no IS NULL"):
        groups[(merchant_key(dec(t["description_enc"])), t["amount_cents"] < 0)].append(t)
    n = 0
    for (key, _), ts in groups.items():
        if not key or len(ts) < 3:
            continue
        months = {t["date"][:7] for t in ts}
        amounts = sorted(abs(t["amount_cents"]) for t in ts)
        med = amounts[len(amounts) // 2]
        similar = all(abs(a - med) <= max(0.15 * med, 100) for a in amounts)
        if len(months) >= 3 and similar:
            ids = [t["id"] for t in ts]
            conn.execute(f"UPDATE transactions SET recurring=1 WHERE id IN ({','.join('?' * len(ids))})", ids)
            n += 1
    return n


def flag_unknown_charges(conn: sqlite3.Connection, min_cents: int = 5000) -> int:
    seen: dict[str, int] = defaultdict(int)
    alltx = rows(conn, "SELECT id, description_enc, category, amount_cents, kind, validation_status FROM transactions "
                 "WHERE kind='expense' ORDER BY date")
    for t in alltx:
        seen[merchant_key(dec(t["description_enc"]))] += 1
    n = 0
    for t in alltx:
        if (t["category"] == "Outros" and -t["amount_cents"] >= min_cents and t["validation_status"] != "confirmed"
                and seen[merchant_key(dec(t["description_enc"]))] == 1):
            if queue(conn, "unknown_charge", "Cobrança de estabelecimento nunca visto e sem categoria — confirme se "
                     "reconhece esta compra", ref_table="transactions", ref_id=t["id"]):
                n += 1
    return n
