"""Investimentos (incluindo Nu Limite Garantido) e bens."""
from __future__ import annotations

import sqlite3

from ..database.db import audit, new_id, now_iso, one, rows
from ..security.crypto import dec, enc
from .ledger import get_or_create_institution


def add_investment(conn: sqlite3.Connection, institution: str, product: str, kind: str, *,
                   principal_cents: int = 0, current_value_cents: int | None = None, value_date: str | None = None,
                   indexer: str | None = None, rate_desc: str | None = None, liquidity: str = "unknown",
                   application_date: str | None = None, maturity_date: str | None = None, taxes_cents: int = 0,
                   blocked_cents: int = 0, available_redeem_cents: int | None = None,
                   guarantee_card_id: str | None = None, is_emergency_reserve: bool = False,
                   origin: str = "manual", validation_status: str = "confirmed") -> str:
    iid = get_or_create_institution(conn, institution)
    inv_id = new_id("inv")
    cur = principal_cents if current_value_cents is None else current_value_cents
    conn.execute(
        "INSERT INTO investments(id,institution_id,product,kind,indexer,rate_desc,liquidity,application_date,maturity_date,"
        "principal_cents,current_value_cents,value_date,taxes_cents,blocked_cents,available_redeem_cents,guarantee_card_id,"
        "is_emergency_reserve,origin,validation_status,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (inv_id, iid, product, kind, indexer, rate_desc, liquidity, application_date, maturity_date, principal_cents, cur,
         value_date or application_date, taxes_cents, blocked_cents, available_redeem_cents, guarantee_card_id,
         int(is_emergency_reserve), origin, validation_status, now_iso()))
    if principal_cents:
        add_event(conn, inv_id, application_date or (value_date or now_iso()[:10]), "deposit", principal_cents, origin)
    audit(conn, "create", "investment", inv_id, {"kind": kind})
    return inv_id


def add_limite_garantido(conn: sqlite3.Connection, *, deposited_cents: int, applied_cents: int | None = None,
                         guarantee_cents: int | None = None, available_redeem_cents: int | None = None,
                         related_limit_cents: int | None = None, maturity_date: str | None = None,
                         value_date: str | None = None, card_id: str | None = None, rate_desc: str | None = None) -> str:
    """Nu Limite Garantido: dinheiro aplicado que serve de garantia do limite do cartão.

    - O valor usado como garantia é BLOQUEADO (não é reserva de emergência acessível).
    - O limite de crédito relacionado NÃO é patrimônio; fica só registrado no cartão.
    - Se o valor em garantia não for informado, assume-se conservadoramente que TODO o aplicado está bloqueado.
    """
    applied = deposited_cents if applied_cents is None else applied_cents
    blocked = applied if guarantee_cents is None else guarantee_cents
    if card_id and related_limit_cents is not None:
        conn.execute("UPDATE cards SET credit_limit_cents=?, limit_updated_at=? WHERE id=?",
                     (related_limit_cents, now_iso(), card_id))
    return add_investment(conn, "Nubank", "Nu Limite Garantido", "limite_garantido", principal_cents=deposited_cents,
                          current_value_cents=applied, value_date=value_date, indexer="CDI", rate_desc=rate_desc,
                          liquidity="restricted", maturity_date=maturity_date, blocked_cents=blocked,
                          available_redeem_cents=available_redeem_cents, guarantee_card_id=card_id)


def add_event(conn: sqlite3.Connection, inv_id: str, d: str, kind: str, amount_cents: int, origin: str = "manual",
              document_id: str | None = None) -> None:
    conn.execute("INSERT INTO investment_events(id,investment_id,date,kind,amount_cents,origin,document_id,created_at) "
                 "VALUES (?,?,?,?,?,?,?,?)", (new_id("ive"), inv_id, d, kind, amount_cents, origin, document_id, now_iso()))


def update_value(conn: sqlite3.Connection, inv_id: str, value_cents: int, value_date: str, *,
                 blocked_cents: int | None = None, available_redeem_cents: int | None = None,
                 origin: str = "manual") -> None:
    inv = one(conn, "SELECT * FROM investments WHERE id=?", (inv_id,))
    conn.execute("UPDATE investments SET current_value_cents=?, value_date=?, blocked_cents=COALESCE(?, blocked_cents),"
                 " available_redeem_cents=COALESCE(?, available_redeem_cents) WHERE id=?",
                 (value_cents, value_date, blocked_cents, available_redeem_cents, inv_id))
    add_event(conn, inv_id, value_date, "valuation", value_cents, origin)
    audit(conn, "valuation", "investment", inv_id, {"date": value_date, "prev_date": inv["value_date"]})


def contribute(conn: sqlite3.Connection, inv_id: str, d: str, amount_cents: int) -> None:
    """Aporte (positivo) ou resgate (negativo) registrado manualmente."""
    conn.execute("UPDATE investments SET principal_cents=principal_cents+?, current_value_cents=current_value_cents+? "
                 "WHERE id=?", (amount_cents, amount_cents, inv_id))
    add_event(conn, inv_id, d, "deposit" if amount_cents > 0 else "redeem", amount_cents)


def list_investments(conn: sqlite3.Connection, active_only: bool = True) -> list[dict]:
    out = rows(conn, "SELECT v.*, i.name AS institution FROM investments v JOIN institutions i ON i.id=v.institution_id"
               + (" WHERE v.status='active'" if active_only else "") + " ORDER BY i.name, v.product")
    for v in out:
        v["accessible_cents"] = accessible_value(v)
    return out


def accessible_value(v: dict) -> int:
    """Quanto deste investimento é acessível numa emergência (curto prazo, sem bloqueio).

    - available_redeem_cents informado pela instituição tem prioridade.
    - Liquidez diária: valor atual - bloqueado - impostos estimados.
    - Liquidez no vencimento / restrita / desconhecida: 0 (não presumir acesso).
    """
    if v.get("available_redeem_cents") is not None:
        return max(0, v["available_redeem_cents"])
    if v["liquidity"] == "daily":
        return max(0, v["current_value_cents"] - v["blocked_cents"] - v["taxes_cents"])
    return 0


def add_asset(conn: sqlite3.Connection, name: str, kind: str, value_cents: int, value_date: str, value_source: str) -> str:
    """Bens só com valor informado pelo usuário e com a fonte do valor — nunca valores fictícios."""
    if not value_source:
        raise ValueError("Informe a fonte do valor do bem (ex.: tabela FIPE consultada em DD/MM)")
    aid = new_id("asset")
    conn.execute("INSERT INTO assets(id,name_enc,kind,value_cents,value_date,value_source,created_at) VALUES (?,?,?,?,?,?,?)",
                 (aid, enc(name), kind, value_cents, value_date, value_source, now_iso()))
    conn.execute("INSERT INTO asset_valuations(id,asset_id,date,value_cents,source) VALUES (?,?,?,?,?)",
                 (new_id("av"), aid, value_date, value_cents, value_source))
    audit(conn, "create", "asset", aid, {"kind": kind})
    return aid


def revalue_asset(conn: sqlite3.Connection, asset_id: str, value_cents: int, value_date: str, source: str) -> None:
    conn.execute("UPDATE assets SET value_cents=?, value_date=?, value_source=? WHERE id=?",
                 (value_cents, value_date, source, asset_id))
    conn.execute("INSERT INTO asset_valuations(id,asset_id,date,value_cents,source) VALUES (?,?,?,?,?)",
                 (new_id("av"), asset_id, value_date, value_cents, source))


def list_assets(conn: sqlite3.Connection) -> list[dict]:
    out = rows(conn, "SELECT * FROM assets WHERE active=1")
    for a in out:
        a["name"] = dec(a.pop("name_enc"))
    return out
