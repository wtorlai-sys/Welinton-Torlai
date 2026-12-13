"""Holerites: cadastro, histórico e explicação da variação do líquido."""
from __future__ import annotations

import json
import sqlite3

from ..database.db import audit, new_id, now_iso, one, rows
from ..security.crypto import dec, enc
from .money import brl

FIELDS = ["gross_cents", "net_cents", "base_salary_cents", "overtime_cents", "additionals_cents", "benefits_cents",
          "inss_cents", "irrf_cents", "advances_cents", "other_discounts_cents"]

LABELS = {"base_salary_cents": "Salário base", "overtime_cents": "Horas extras", "additionals_cents": "Adicionais",
          "benefits_cents": "Benefícios", "inss_cents": "INSS", "irrf_cents": "Imposto de renda (IRRF)",
          "advances_cents": "Adiantamentos", "other_discounts_cents": "Outros descontos",
          "gross_cents": "Bruto", "net_cents": "Líquido"}
DEDUCTIONS = {"inss_cents", "irrf_cents", "advances_cents", "other_discounts_cents"}


def validate_payslip(p: dict) -> list[str]:
    """Consistência: líquido ≤ bruto; bruto - descontos ≈ líquido (tolerância R$ 1,00 quando rubricas completas)."""
    errs = []
    g, n = p.get("gross_cents"), p.get("net_cents")
    if g is None or n is None:
        errs.append("Bruto e líquido são obrigatórios")
        return errs
    if n > g + (p.get("benefits_cents") or 0):
        errs.append("Líquido maior que o bruto — verifique se bruto/líquido não foram trocados")
    ded = sum(p.get(k) or 0 for k in DEDUCTIONS)
    if ded and abs((g - ded) - n) > 100:
        errs.append(f"Bruto - descontos ({brl(g - ded)}) não bate com o líquido ({brl(n)}); "
                    "pode haver rubricas não extraídas")
    if not p.get("competence"):
        errs.append("Competência (mês de referência) ausente")
    return errs


def add_payslip(conn: sqlite3.Connection, p: dict, *, origin: str, document_id: str | None = None,
                validation_status: str = "imported") -> str:
    existing = one(conn, "SELECT id FROM payslips WHERE competence=? AND kind=? AND gross_cents=? AND net_cents=?",
                   (p["competence"], p.get("kind", "monthly"), p["gross_cents"], p["net_cents"]))
    if existing:
        return existing["id"]
    pid = new_id("pay")
    vals = {k: p.get(k) or 0 for k in FIELDS}
    vals["base_salary_cents"] = p.get("base_salary_cents")
    conn.execute(
        "INSERT INTO payslips(id,employer_enc,competence,kind,pay_date," + ",".join(FIELDS) +
        ",items_enc,origin,document_id,validation_status,created_at) VALUES (" + ",".join("?" * (5 + len(FIELDS) + 5)) + ")",
        (pid, enc(p.get("employer")), p["competence"], p.get("kind", "monthly"), p.get("pay_date"),
         *[vals[k] for k in FIELDS], enc(json.dumps(p.get("items", []), ensure_ascii=False)), origin, document_id,
         validation_status, now_iso()))
    audit(conn, "create", "payslip", pid, {"competence": p["competence"], "origin": origin})
    return pid


def history(conn: sqlite3.Connection) -> list[dict]:
    out = []
    for r in rows(conn, "SELECT * FROM payslips ORDER BY competence, kind"):
        r["employer"] = dec(r.pop("employer_enc"))
        r["items"] = json.loads(dec(r.pop("items_enc")) or "[]")
        out.append(r)
    return out


def explain_variation(prev: dict, cur: dict) -> dict:
    """Explica por que o líquido mudou, rubrica a rubrica (fatos do holerite, não opinião)."""
    delta_net = cur["net_cents"] - prev["net_cents"]
    drivers = []
    for k in FIELDS:
        if k in ("net_cents", "gross_cents"):
            continue
        a, b = prev.get(k) or 0, cur.get(k) or 0
        if a != b:
            effect = -(b - a) if k in DEDUCTIONS else (b - a)
            drivers.append({"item": LABELS[k], "antes": a, "depois": b, "efeito_no_liquido": effect})
    drivers.sort(key=lambda x: -abs(x["efeito_no_liquido"]))
    explained = sum(d["efeito_no_liquido"] for d in drivers if d["item"] != "Benefícios")
    lines = [f"Líquido passou de {brl(prev['net_cents'])} ({prev['competence']}) para "
             f"{brl(cur['net_cents'])} ({cur['competence']}): {brl(delta_net, signed=True)}."]
    for d in drivers:
        verbo = "aumentou" if d["depois"] > d["antes"] else "diminuiu"
        lines.append(f"- {d['item']} {verbo} de {brl(d['antes'])} para {brl(d['depois'])} "
                     f"(efeito no líquido: {brl(d['efeito_no_liquido'], signed=True)})")
    if abs(explained - delta_net) > 100:
        lines.append(f"- Diferença não explicada pelas rubricas extraídas: {brl(delta_net - explained, signed=True)} "
                     "(rubricas não mapeadas — conferir itens do holerite).")
    return {"delta_net_cents": delta_net, "drivers": drivers, "text": "\n".join(lines)}
