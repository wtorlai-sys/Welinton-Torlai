"""Motor de cálculo. Tudo aqui é leitura: nenhuma função altera dados.

Cada número relevante sai como Fig(valor, qualidade, origem):
  confirmed  = confirmado pelo usuário ou por documento oficial conferido
  imported   = importado de arquivo/extrato, não conferido manualmente
  estimated  = estimativa (média, inferência)
  projected  = projeção futura
  stale      = desatualizado (último dado mais antigo que CFO_STALE_DAYS)
  missing    = não há dado para calcular
"""
from __future__ import annotations

import calendar
import statistics
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta

from ..config import get_settings
from ..core.money import add_months, brl, month_of, safe_day
from ..core.obligations import bill_status, list_bills, list_liabilities, list_receivables
from ..core.reconcile import merchant_key
from ..core.wealth import accessible_value, list_assets, list_investments
from ..database.db import one, rows, today
from ..security.crypto import dec

CONSUMPTION_ACCOUNT = ("expense", "bill_payment", "fee")
CONSUMPTION_CARD = ("expense", "fee")
INCOME_KINDS = ("income", "salary")
FIXED_CATEGORIES = {"Casa", "Assinaturas", "Educação", "Dívidas"}


@dataclass
class Fig:
    value: int | float | None
    quality: str
    source: str = ""

    def d(self) -> dict:
        return asdict(self)


def _worst(*q: str) -> str:
    order = ["missing", "stale", "projected", "estimated", "imported", "confirmed"]
    return min(q, key=order.index) if q else "missing"


def _is_stale(d: str | None, ref: date) -> bool:
    return d is None or (ref - date.fromisoformat(d[:10])).days > get_settings().stale_days


# =========================================================== contas
def account_balances(conn, ref: date | None = None) -> list[dict]:
    ref = ref or today()
    out = []
    for a in rows(conn, "SELECT a.*, i.name AS institution FROM accounts a JOIN institutions i ON i.id=a.institution_id "
                  "WHERE a.active=1 ORDER BY i.name, a.name"):
        snap = one(conn, "SELECT * FROM balance_snapshots WHERE account_id=? AND date<=? ORDER BY date DESC LIMIT 1",
                   (a["id"], ref.isoformat()))
        if snap:
            base, base_date, q, src = snap["balance_cents"], snap["date"], "imported", f"saldo do extrato em {snap['date']}"
            if snap["origin"] == "manual":
                q = "confirmed"
        elif a["opening_balance_date"]:
            base, base_date, q, src = a["opening_balance_cents"], a["opening_balance_date"], "confirmed", \
                f"saldo inicial informado em {a['opening_balance_date']}"
        else:
            base, base_date, q, src = 0, None, "missing", "sem saldo inicial nem saldo de extrato"
        mov = one(conn, "SELECT COALESCE(SUM(amount_cents),0) s, MAX(date) last FROM transactions WHERE account_id=? "
                  "AND date>? AND date<=?", (a["id"], base_date or "0000-00-00", ref.isoformat()))
        last_data = max(filter(None, [base_date, mov["last"]]), default=None)
        bal = base + mov["s"]
        if q != "missing" and _is_stale(last_data, ref):
            q = "stale"
        out.append({"account_id": a["id"], "institution": a["institution"], "name": a["name"], "type": a["type"],
                    "balance": Fig(bal, q, src).d(), "reserved_cents": a["reserved_cents"],
                    "available_cents": max(0, bal - a["reserved_cents"]), "overdraft_cents": max(0, -bal),
                    "last_data_date": last_data})
    return out


# =========================================================== cartões
def _attributed_payments(conn, card_id: str, upto: str) -> list[dict]:
    return rows(conn, "SELECT date, amount_cents FROM transactions WHERE account_id IS NOT NULL AND kind='card_payment' "
                "AND settles_id=? AND transfer_group_id IS NULL AND date<=?", (card_id, upto))


def card_summary(conn, card: dict, ref: date | None = None) -> dict:
    ref = ref or today()
    r = ref.isoformat()
    since = card["opening_debt_date"] or "0000-00-00"
    txs = rows(conn, "SELECT * FROM transactions WHERE card_id=? AND date>? AND date<=? ORDER BY date",
               (card["id"], since, r))
    charges = -sum(t["amount_cents"] for t in txs if t["kind"] not in ("card_payment_received",))
    card_side_pay = sum(t["amount_cents"] for t in txs if t["kind"] == "card_payment_received")
    acc_pay = -sum(p["amount_cents"] for p in _attributed_payments(conn, card["id"], r) if p["date"] > since)
    payments_total = card_side_pay + acc_pay
    debt = card["opening_debt_cents"] + charges - payments_total

    # faturas: total por fatura e alocação dos pagamentos (FIFO por vencimento)
    stmts = rows(conn, "SELECT * FROM card_statements WHERE card_id=? ORDER BY ref_month", (card["id"],))
    pool = payments_total
    if card["opening_debt_cents"]:
        used = min(pool, card["opening_debt_cents"])
        pool -= used
    statements = []
    for s in stmts:
        st_tx = [t for t in txs if t["statement_id"] == s["id"]]
        computed = -sum(t["amount_cents"] for t in st_tx if t["kind"] != "card_payment_received")
        total = s["total_cents"] if s["total_cents"] is not None else computed
        alloc = min(pool, max(total, 0))
        pool -= alloc
        remaining = total - alloc
        if remaining <= 0:
            status = "paga"
        elif s["closing_date"] and r <= s["closing_date"]:
            status = "aberta"
        elif s["due_date"] and r > s["due_date"]:
            status = "vencida" if alloc == 0 else "paga parcialmente (vencida)"
        else:
            status = "fechada" if alloc == 0 else "paga parcialmente"
        statements.append({"ref_month": s["ref_month"], "closing_date": s["closing_date"], "due_date": s["due_date"],
                           "total_cents": total, "computed_from_transactions_cents": computed,
                           "issuer_total_cents": s["total_cents"], "paid_cents": alloc, "remaining_cents": remaining,
                           "status": status, "quality": "imported" if s["total_cents"] is not None else "estimated"})
    open_st = [s for s in statements if s["status"] == "aberta"]
    closed_unpaid = [s for s in statements if s["status"] not in ("aberta", "paga")]

    future = future_installments(conn, card["id"])
    future_total = sum(x["amount_cents"] for x in future)
    limit = card["credit_limit_cents"]
    recent = [{"date": t["date"], "description": dec(t["description_enc"]), "amount_cents": -t["amount_cents"],
               "category": t["category"], "installment": f"{t['installment_no']}/{t['installment_total']}"
               if t["installment_no"] else None} for t in txs if t["kind"] == "expense"][-10:]
    pays = [{"date": t["date"], "amount_cents": t["amount_cents"], "via": "cartão"} for t in txs
            if t["kind"] == "card_payment_received"]
    pays += [{"date": p["date"], "amount_cents": -p["amount_cents"], "via": "conta (sem lado do cartão importado)"}
             for p in _attributed_payments(conn, card["id"], r) if p["date"] > since]
    last_data = max([t["date"] for t in txs], default=card["opening_debt_date"])
    q = "imported" if txs else ("confirmed" if card["opening_debt_date"] else "missing")
    if q != "missing" and _is_stale(last_data, ref):
        q = "stale"
    inst = one(conn, "SELECT name FROM institutions WHERE id=?", (card["institution_id"],))["name"]
    return {
        "card_id": card["id"], "institution": inst, "name": card["name"], "last4": card["last4"],
        "closing_day": card["closing_day"], "due_day": card["due_day"],
        "debt_billed": Fig(max(debt, 0), q, "compras - pagamentos desde o início do acompanhamento").d(),
        "credit_balance_cents": max(-debt, 0),
        "open_statement_cents": sum(s["remaining_cents"] for s in open_st),
        "closed_unpaid_cents": sum(s["remaining_cents"] for s in closed_unpaid),
        "future_installments_cents": future_total,
        "total_commitment_cents": max(debt, 0) + future_total,
        "credit_limit": Fig(limit, "imported" if limit is not None else "missing", "limite informado (não é dinheiro)").d(),
        "available_limit": Fig(None if limit is None else limit - max(debt, 0) - future_total,
                               "estimated" if limit is not None else "missing",
                               "limite - dívida - parcelas futuras (o app do banco é a fonte oficial)").d(),
        "statements": statements, "future_installments": future, "recent_purchases": recent, "payments": pays,
        "last_data_date": last_data,
    }


def future_installments(conn, card_id: str | None = None) -> list[dict]:
    """Parcelas já contratadas que ainda não apareceram em fatura importada."""
    sql = "SELECT p.*, (SELECT MAX(installment_no) FROM transactions t WHERE t.installment_plan_id=p.id) AS last_no " \
          "FROM installment_plans p" + (" WHERE p.card_id=?" if card_id else "")
    out = []
    for p in rows(conn, sql, (card_id,) if card_id else ()):
        last_no = p["last_no"] or 0
        card = one(conn, "SELECT * FROM cards WHERE id=?", (p["card_id"],))
        for k in range(last_no + 1, p["total_installments"] + 1):
            ref_month = add_months(p["first_ref_month"], k - 1)
            due = safe_day(ref_month, card["due_day"]).isoformat() if card["due_day"] else ref_month + "-01"
            out.append({"plan_id": p["id"], "card_id": p["card_id"], "description": dec(p["description_enc"]),
                        "installment": f"{k}/{p['total_installments']}", "ref_month": ref_month, "due_date": due,
                        "amount_cents": p["installment_cents"], "category": p["category"], "quality": "projected"})
    return sorted(out, key=lambda x: x["due_date"])


def cards_overview(conn, ref: date | None = None) -> list[dict]:
    return [card_summary(conn, c, ref) for c in rows(conn, "SELECT * FROM cards WHERE active=1 ORDER BY created_at")]


# =========================================================== fluxos mensais
def _tx_month(t: dict, stmt_close: dict) -> str:
    if t["card_id"] and t["installment_no"] and t["statement_id"] in stmt_close and stmt_close[t["statement_id"]]:
        return stmt_close[t["statement_id"]][:7]
    return t["date"][:7]


def monthly_flows(conn, months: int = 12, ref: date | None = None) -> list[dict]:
    """Renda e gastos por mês, sem dupla contagem (pagamento de fatura, transferências e aplicações excluídos)."""
    ref = ref or today()
    start = add_months(month_of(ref), -(months - 1))
    stmt_close = {s["id"]: s["closing_date"] for s in rows(conn, "SELECT id, closing_date FROM card_statements")}
    acc: dict[str, dict] = {}
    for i in range(months):
        m = add_months(start, i)
        acc[m] = {"month": m, "income": 0, "expenses": 0, "fixed": 0, "variable": 0, "debt_service": 0,
                  "invested": 0, "redeemed": 0, "card_payments": 0, "by_category": defaultdict(int), "tx_count": 0}
    for t in rows(conn, "SELECT * FROM transactions WHERE date>=? AND date<=?", (start + "-01", ref.isoformat())):
        m = _tx_month(t, stmt_close)
        if m not in acc:
            continue
        a = acc[m]
        a["tx_count"] += 1
        k, amt = t["kind"], t["amount_cents"]
        is_card = t["card_id"] is not None
        if not is_card and k in INCOME_KINDS:
            a["income"] += amt
        elif (not is_card and k in CONSUMPTION_ACCOUNT) or (is_card and k in CONSUMPTION_CARD):
            v = -amt
            a["expenses"] += v
            a["by_category"][t["category"]] += v
            fixed = t["recurring"] or t["installment_no"] or t["category"] in FIXED_CATEGORIES or k == "bill_payment"
            a["fixed" if fixed else "variable"] += v
        elif is_card and k == "refund":
            a["expenses"] -= amt
            a["by_category"][t["category"]] -= amt
            a["variable"] -= amt
        elif not is_card and k == "loan_payment":
            a["debt_service"] += -amt
        elif not is_card and k == "investment_apply":
            a["invested"] += -amt
        elif not is_card and k == "investment_redeem":
            a["redeemed"] += amt
        elif not is_card and k == "card_payment":
            a["card_payments"] += -amt
    out = []
    for m in sorted(acc):
        a = acc[m]
        a["by_category"] = dict(sorted(a["by_category"].items(), key=lambda x: -x[1]))
        a["result"] = a["income"] - a["expenses"] - a["debt_service"]
        a["has_data"] = a["tx_count"] > 0
        out.append(a)
    return out


def _complete_months(flows: list[dict], ref: date, n: int = 3) -> list[dict]:
    cur = month_of(ref)
    done = [f for f in flows if f["month"] < cur and f["has_data"]]
    return done[-n:]


def payslip_income(conn, n: int = 3) -> dict:
    ps = rows(conn, "SELECT competence, net_cents, gross_cents, pay_date, validation_status FROM payslips "
              "WHERE kind='monthly' ORDER BY competence DESC LIMIT ?", (n,))
    if not ps:
        return {"avg_net": Fig(None, "missing", "nenhum holerite importado").d(), "min_net": None, "pay_day": None,
                "last": None, "count": 0}
    nets = [p["net_cents"] for p in ps]
    days = [int(p["pay_date"][8:10]) for p in ps if p["pay_date"]]
    return {"avg_net": Fig(round(statistics.mean(nets)), "estimated", f"média do líquido de {len(ps)} holerite(s)").d(),
            "min_net": min(nets), "max_net": max(nets), "pay_day": round(statistics.median(days)) if days else None,
            "last": ps[0], "count": len(ps)}


def averages(conn, ref: date | None = None, n: int = 3) -> dict:
    ref = ref or today()
    flows = monthly_flows(conn, 13, ref)
    base = _complete_months(flows, ref, n)
    ps = payslip_income(conn)
    if not base:
        return {"months_used": [], "income": Fig(ps["avg_net"]["value"], ps["avg_net"]["quality"], ps["avg_net"]["source"]).d(),
                "expenses": Fig(None, "missing", "sem mês completo de movimentações importadas").d(),
                "fixed": Fig(None, "missing").d(), "variable": Fig(None, "missing").d(),
                "debt_service": Fig(None, "missing").d(), "savings": Fig(None, "missing").d(),
                "flows": flows}

    def avg(k):
        return round(statistics.mean(f[k] for f in base))
    src = f"média de {len(base)} mês(es) completo(s): {', '.join(f['month'] for f in base)}"
    income_tx = avg("income")
    income = income_tx if income_tx else ps["avg_net"]["value"]
    inc_src = src if income_tx else ps["avg_net"]["source"]
    exp = avg("expenses")
    ds = avg("debt_service")
    return {"months_used": [f["month"] for f in base],
            "income": Fig(income, "estimated" if income is not None else "missing", inc_src).d(),
            "expenses": Fig(exp, "estimated", src).d(), "fixed": Fig(avg("fixed"), "estimated", src).d(),
            "variable": Fig(avg("variable"), "estimated", src).d(), "debt_service": Fig(ds, "estimated", src).d(),
            "savings": Fig(None if income is None else income - exp - ds, "estimated", src).d(),
            "flows": flows}


# =========================================================== balanço patrimonial
def balance_sheet(conn, ref: date | None = None) -> dict:
    ref = ref or today()
    accs = account_balances(conn, ref)
    cards = cards_overview(conn, ref)
    invs = list_investments(conn)
    assets = list_assets(conn)
    bills = [b for b in list_bills(conn, only_open=True)]
    liabs = list_liabilities(conn)

    cash = sum(max(a["balance"]["value"], 0) for a in accs)
    reserved = sum(min(a["reserved_cents"], max(a["balance"]["value"], 0)) for a in accs)
    overdraft = sum(a["overdraft_cents"] for a in accs)
    inv_total = sum(v["current_value_cents"] for v in invs)
    inv_accessible = sum(v["accessible_cents"] for v in invs)
    inv_blocked = sum(min(v["blocked_cents"], v["current_value_cents"]) for v in invs)
    inv_other_restricted = inv_total - inv_accessible - inv_blocked
    other_assets = sum(a["value_cents"] for a in assets)

    card_debt = sum(c["debt_billed"]["value"] or 0 for c in cards)
    card_future = sum(c["future_installments_cents"] for c in cards)
    bills_total = sum(b["amount_cents"] for b in bills)
    loans = sum(l["outstanding_cents"] for l in liabs)

    gross = cash + inv_total + other_assets
    liabilities = card_debt + card_future + bills_total + loans + overdraft
    net = gross - liabilities
    quals = [a["balance"]["quality"] for a in accs] + [c["debt_billed"]["quality"] for c in cards]
    missing = []
    if not accs:
        missing.append("Nenhuma conta bancária cadastrada")
    missing += [f"Saldo de {a['institution']} / {a['name']}" for a in accs if a["balance"]["quality"] == "missing"]
    missing += [f"Dados do cartão {c['institution']} / {c['name']} desatualizados ou ausentes" for c in cards
                if c["debt_billed"]["quality"] in ("missing", "stale")]
    stale_inv = [v for v in invs if _is_stale(v["value_date"], ref)]
    missing += [f"Valor atualizado de {v['product']} ({v['institution']}) — último em {v['value_date']}" for v in stale_inv]
    return {
        "ref_date": ref.isoformat(),
        "assets": {"cash_cents": cash, "cash_reserved_cents": reserved, "cash_free_cents": cash - reserved,
                   "investments_cents": inv_total, "investments_accessible_cents": inv_accessible,
                   "investments_blocked_cents": inv_blocked, "investments_illiquid_cents": inv_other_restricted,
                   "other_assets_cents": other_assets, "gross_cents": gross},
        "liabilities": {"cards_billed_cents": card_debt, "cards_future_installments_cents": card_future,
                        "bills_pending_cents": bills_total, "loans_cents": loans, "overdraft_cents": overdraft,
                        "total_cents": liabilities},
        "net_worth": Fig(net, _worst(*quals) if quals else "missing", "ativos - passivos").d(),
        "liquid_assets_cents": cash + inv_accessible,
        "restricted_assets_cents": inv_blocked + inv_other_restricted,
        "debt_ratio_pct": round(liabilities / gross * 100, 1) if gross else None,
        "credit_limits_not_counted_cents": sum(c["credit_limit"]["value"] or 0 for c in cards),
        "missing": missing,
    }


def emergency_reserve(conn, ref: date | None = None) -> dict:
    ref = ref or today()
    bs = balance_sheet(conn, ref)
    av = averages(conn, ref)
    cost = (av["expenses"]["value"] or 0) + (av["debt_service"]["value"] or 0)
    accessible = bs["assets"]["cash_free_cents"] + bs["assets"]["cash_reserved_cents"] + \
        bs["assets"]["investments_accessible_cents"]
    # obrigações já vencidas/curto prazo consomem a reserva primeiro
    short_term = bs["liabilities"]["bills_pending_cents"] + sum(
        c["closed_unpaid_cents"] for c in cards_overview(conn, ref))
    net_accessible = accessible - short_term
    return {"accessible_cents": accessible, "short_term_obligations_cents": short_term,
            "accessible_after_obligations_cents": net_accessible,
            "blocked_not_counted_cents": bs["assets"]["investments_blocked_cents"],
            "illiquid_not_counted_cents": bs["assets"]["investments_illiquid_cents"],
            "monthly_cost_cents": cost or None,
            "months_covered": round(net_accessible / cost, 1) if cost else None,
            "quality": "estimated" if cost else "missing",
            "explanation": "Reserva acessível = dinheiro em conta + investimentos de liquidez diária sem bloqueio "
                           "(ou valor de resgate informado), menos boletos e faturas fechadas a pagar. Valores dados "
                           "em garantia (ex.: Nu Limite Garantido) e aplicações com carência NÃO entram."}


# =========================================================== projeção de caixa
SCENARIOS = {
    "conservador": {"income_factor": "min", "variable_factor": 1.15, "include_uncertain": False,
                    "include_probable": False, "desc": "Renda = menor líquido dos últimos holerites; gastos variáveis "
                    "+15%; só recebíveis confirmados."},
    "realista": {"income_factor": "avg", "variable_factor": 1.0, "include_uncertain": False, "include_probable": True,
                 "desc": "Renda = média dos últimos holerites; gastos variáveis = média histórica; compromissos conhecidos."},
    "otimista": {"income_factor": "max", "variable_factor": 0.9, "include_uncertain": True, "include_probable": True,
                 "desc": "Renda = maior líquido recente; gastos variáveis -10%; inclui recebíveis incertos. "
                 "Hipótese, não resultado."},
}
HORIZONS = [7, 15, 30, 60, 90, 365]


def _next_pay_dates(pay_day: int, start: date, end: date, already_paid_this_month: bool) -> list[date]:
    out, ym = [], month_of(start)
    while True:
        d = safe_day(ym, pay_day)
        if d > end:
            break
        if d >= start and not (already_paid_this_month and ym == month_of(start)):
            out.append(d)
        elif d < start and not already_paid_this_month and ym == month_of(start) and (start - d).days <= 5:
            out.append(start)  # salário do mês ainda não caiu (atrasado/não importado)
        ym = add_months(ym, 1)
    return out


def projection_events(conn, ref: date, days: int, scenario: str = "realista", extra_events: list[dict] | None = None,
                      overrides: dict | None = None) -> tuple[int, list[dict], dict]:
    sc = dict(SCENARIOS[scenario])
    sc.update(overrides or {})
    end = ref + timedelta(days=days)
    bs_accounts = account_balances(conn, ref)
    start_cash = sum(a["balance"]["value"] for a in bs_accounts)
    ev: list[dict] = []
    notes: dict = {"assumptions": [sc["desc"]], "missing": []}

    def add(d: date, amt: int, label: str, q: str, kind: str):
        ev.append({"date": max(d, ref).isoformat(), "amount_cents": amt, "label": label, "quality": q, "kind": kind})

    # renda (salário)
    ps = payslip_income(conn)
    salary = None
    if ps["count"]:
        salary = {"min": ps["min_net"], "avg": ps["avg_net"]["value"], "max": ps["max_net"]}[sc["income_factor"]]
        salary = round(salary * sc.get("income_multiplier", 1.0))
        pay_day = ps["pay_day"] or 5
        paid = one(conn, "SELECT 1 x FROM transactions WHERE account_id IS NOT NULL AND kind='salary' AND date>=? AND date<=?",
                   (month_of(ref) + "-01", ref.isoformat())) is not None
        delay = sc.get("salary_delay_days", 0)
        for d in _next_pay_dates(pay_day, ref, end, paid):
            add(d + timedelta(days=delay), salary, "Salário líquido (projeção pelos holerites)", "projected", "income")
    else:
        notes["missing"].append("Holerites — sem eles a renda futura não é projetada")
    # recebíveis
    for r in list_receivables(conn):
        if r["certainty"] == "uncertain" and not sc["include_uncertain"]:
            continue
        if r["certainty"] == "probable" and not sc["include_probable"]:
            continue
        d = date.fromisoformat(r["expected_date"])
        if d <= end:
            add(d, r["amount_cents"], f"A receber: {r['source']}", "projected" if r["certainty"] != "confirmed" else "imported",
                "income")
    # boletos pendentes (vencidos entram hoje)
    for b in list_bills(conn, only_open=True):
        d = date.fromisoformat(b["due_date"])
        if d <= end:
            add(d, -b["amount_cents"], f"Boleto: {b['payee']}" + (" (VENCIDO)" if d < ref else ""), b["validation_status"],
                "bill")
    # cartões
    for c in cards_overview(conn, ref):
        for s in c["statements"]:
            if s["remaining_cents"] > 0 and s["due_date"] and date.fromisoformat(s["due_date"]) <= end:
                add(date.fromisoformat(s["due_date"]), -s["remaining_cents"],
                    f"Fatura {c['institution']} {s['ref_month']} ({s['status']})", s["quality"], "card")
        if c["credit_balance_cents"] == 0 and c["debt_billed"]["value"] and not c["statements"]:
            notes["missing"].append(f"Datas da fatura do cartão {c['institution']} (fechamento/vencimento)")
        for f in c["future_installments"]:
            if date.fromisoformat(f["due_date"]) <= end and f["ref_month"] not in {s["ref_month"] for s in c["statements"]}:
                add(date.fromisoformat(f["due_date"]), -f["amount_cents"], f"Parcela {f['installment']} {f['description']}",
                    "projected", "card_installment")
    # empréstimos/financiamentos
    for l in list_liabilities(conn):
        if l["installment_cents"] and l["due_day"]:
            n_left = l["installments_remaining"] or 999
            ym = month_of(ref)
            while n_left > 0:
                d = safe_day(ym, l["due_day"])
                if d > end:
                    break
                if d >= ref:
                    add(d, -l["installment_cents"], f"Parcela {l['kind']}: {l['creditor']}", "projected", "loan")
                    n_left -= 1
                ym = add_months(ym, 1)
    # recorrências em conta (não ligadas a boleto já cadastrado)
    pending_bill_cats = defaultdict(set)
    for b in list_bills(conn, only_open=True):
        pending_bill_cats[b["due_date"][:7]].add(b["category"])
    rec = defaultdict(list)
    for t in rows(conn, "SELECT * FROM transactions WHERE account_id IS NOT NULL AND recurring=1 AND amount_cents<0 "
                  "AND kind IN ('expense','bill_payment') AND date>=?", ((ref - timedelta(days=120)).isoformat(),)):
        rec[merchant_key(dec(t["description_enc"]))].append(t)
    for key, ts in rec.items():
        amt = round(statistics.mean(-t["amount_cents"] for t in ts))
        day = round(statistics.median(int(t["date"][8:]) for t in ts))
        cat = ts[-1]["category"]
        last_m = max(t["date"][:7] for t in ts)
        ym = add_months(last_m, 1)
        while True:
            d = safe_day(ym, day)
            if d > end:
                break
            if d >= ref and cat not in pending_bill_cats[ym]:
                add(d, -amt, f"Recorrente: {key}", "projected", "recurring")
            ym = add_months(ym, 1)
    # gastos variáveis (média diária)
    av = averages(conn, ref)
    var_month = av["variable"]["value"]
    if var_month is None:
        notes["missing"].append("Histórico de gastos (extratos/faturas de pelo menos 1 mês completo)")
    else:
        daily = var_month * sc["variable_factor"] / 30.4
        total = 0
        for i in range(1, days + 1):
            target = round(daily * i)
            add(ref + timedelta(days=i), -(target - total), "Gastos variáveis (média histórica)", "projected", "variable")
            total = target
    for e in extra_events or []:
        add(date.fromisoformat(e["date"]), e["amount_cents"], e["label"], "projected", "simulation")
    ev.sort(key=lambda e: (e["date"], e["amount_cents"]))
    start_q = _worst(*[a["balance"]["quality"] for a in bs_accounts]) if bs_accounts else "missing"
    if not bs_accounts:
        notes["missing"].append("Saldo das contas bancárias")
    notes["start_quality"] = start_q
    return start_cash, ev, notes


def cash_flow_projection(conn, ref: date | None = None, scenario: str = "realista", days: int = 90,
                         extra_events: list[dict] | None = None, overrides: dict | None = None) -> dict:
    ref = ref or today()
    start, ev, notes = projection_events(conn, ref, days, scenario, extra_events, overrides)
    bal, series, by_day = start, [], defaultdict(int)
    for e in ev:
        by_day[e["date"]] += e["amount_cents"]
    min_bal, min_date, first_neg = start, ref.isoformat(), None
    for i in range(days + 1):
        d = (ref + timedelta(days=i)).isoformat()
        bal += by_day.get(d, 0)
        series.append({"date": d, "balance_cents": bal})
        if bal < min_bal:
            min_bal, min_date = bal, d
        if bal < 0 and first_neg is None:
            first_neg = d
    horizons = {}
    for h in HORIZONS:
        if h <= days:
            seg = series[: h + 1]
            horizons[str(h)] = {"end_balance_cents": seg[-1]["balance_cents"],
                                "min_balance_cents": min(s["balance_cents"] for s in seg),
                                "inflows_cents": sum(e["amount_cents"] for e in ev if e["amount_cents"] > 0
                                                     and e["date"] <= seg[-1]["date"]),
                                "outflows_cents": -sum(e["amount_cents"] for e in ev if e["amount_cents"] < 0
                                                       and e["date"] <= seg[-1]["date"])}
    return {"scenario": scenario, "ref_date": ref.isoformat(), "days": days, "start_balance_cents": start,
            "start_quality": notes["start_quality"], "end_balance_cents": bal, "min_balance_cents": min_bal,
            "min_balance_date": min_date, "first_negative_date": first_neg,
            "needed_extra_income_cents": max(0, -min_bal), "horizons": horizons, "series": series,
            "events": [e for e in ev if e["kind"] != "variable"], "assumptions": notes["assumptions"],
            "missing": notes["missing"], "quality": "projected"}


def scenarios(conn, ref: date | None = None, days: int = 365) -> dict:
    return {name: cash_flow_projection(conn, ref, name, days) for name in SCENARIOS}


# =========================================================== resumo do mês
def month_summary(conn, ref: date | None = None) -> dict:
    """Resposta-padrão: salário, obrigações do mês, faturas, boletos, saldo previsto e quanto precisa receber."""
    ref = ref or today()
    last_day = date(ref.year, ref.month, calendar.monthrange(ref.year, ref.month)[1])
    days = (last_day - ref).days
    proj = cash_flow_projection(conn, ref, "realista", max(days, 0))
    ev = proj["events"]
    ps = payslip_income(conn)
    cards = cards_overview(conn, ref)
    month_cards = []
    for c in cards:
        due_now = sum(-e["amount_cents"] for e in ev if e["kind"] in ("card", "card_installment")
                      and e["label"].startswith(f"Fatura {c['institution']}"))
        month_cards.append({"institution": c["institution"], "name": c["name"], "due_this_month_cents": due_now,
                            "open_statement_cents": c["open_statement_cents"],
                            "debt_billed_cents": c["debt_billed"]["value"], "quality": c["debt_billed"]["quality"]})
    bills = -sum(e["amount_cents"] for e in ev if e["kind"] == "bill")
    loans = -sum(e["amount_cents"] for e in ev if e["kind"] == "loan")
    recurring = -sum(e["amount_cents"] for e in ev if e["kind"] == "recurring")
    card_total = -sum(e["amount_cents"] for e in ev if e["kind"] in ("card", "card_installment"))
    commitments = bills + loans + card_total + recurring
    income_left = sum(e["amount_cents"] for e in ev if e["amount_cents"] > 0)
    start = proj["start_balance_cents"]
    after = start + income_left - commitments
    return {
        "ref_date": ref.isoformat(), "month": month_of(ref),
        "last_net_salary": Fig(ps["last"]["net_cents"] if ps["last"] else None,
                               ps["last"]["validation_status"] if ps["last"] else "missing",
                               f"holerite {ps['last']['competence']}" if ps["last"] else "sem holerite").d(),
        "cash_now": Fig(start, proj["start_quality"], "saldo das contas").d(),
        "cards": month_cards, "bills_pending_cents": bills, "loans_cents": loans, "recurring_cents": recurring,
        "commitments_until_month_end_cents": commitments,
        "expected_income_until_month_end": Fig(income_left, "projected", "salário/recebíveis previstos até o fim do mês").d(),
        "balance_after_commitments": Fig(after, "projected", "saldo + entradas previstas - compromissos (sem gastos variáveis)").d(),
        "end_of_month_with_variable": Fig(proj["end_balance_cents"], "projected", "inclui gastos variáveis médios").d(),
        "min_income_needed_cents": max(0, commitments - start),
        "missing": proj["missing"],
    }


# =========================================================== saúde financeira
def health(conn, ref: date | None = None) -> dict:
    """Indicadores objetivos com critérios explícitos. Sem nota arbitrária: status geral = pior indicador relevante."""
    ref = ref or today()
    av = averages(conn, ref)
    bs = balance_sheet(conn, ref)
    er = emergency_reserve(conn, ref)
    inc = av["income"]["value"]
    exp = av["expenses"]["value"]
    ds = av["debt_service"]["value"] or 0
    ind = []

    def item(key, label, value, unit, status, rule, quality):
        ind.append({"key": key, "label": label, "value": value, "unit": unit, "status": status, "criteria": rule,
                    "quality": quality})

    if inc and exp is not None:
        res = inc - exp - ds
        pct = res / inc * 100
        item("cash_flow", "Fluxo de caixa mensal", res, "cents",
             "saudavel" if pct >= 0 else ("atencao" if pct >= -5 else "critico"),
             "Saudável: renda ≥ gastos. Atenção: déficit até 5% da renda. Crítico: déficit > 5%.", "estimated")
        sav = pct
        item("savings_rate", "Capacidade de poupança", round(sav, 1), "%",
             "saudavel" if sav >= 10 else ("atencao" if sav >= 0 else "critico"),
             "Saudável: sobra ≥ 10% da renda. Atenção: 0–10%. Crítico: negativa.", "estimated")
        fixed = (av["fixed"]["value"] or 0) + ds
        fc = fixed / inc * 100
        item("committed_income", "Renda comprometida com custos fixos e dívidas", round(fc, 1), "%",
             "saudavel" if fc <= 50 else ("atencao" if fc <= 70 else "critico"),
             "Saudável: ≤ 50% da renda líquida. Atenção: 50–70%. Crítico: > 70%.", "estimated")
        card_inst = sum(f["amount_cents"] for f in future_installments(conn) if f["ref_month"] == add_months(month_of(ref), 1))
        dsr = (ds + card_inst) / inc * 100
        item("debt_service", "Parcelas de dívidas e parcelamentos / renda", round(dsr, 1), "%",
             "saudavel" if dsr <= 30 else ("atencao" if dsr <= 40 else "critico"),
             "Saudável: ≤ 30%. Atenção: 30–40%. Crítico: > 40%. Inclui parcelas de cartão do próximo mês.", "estimated")
    else:
        item("cash_flow", "Fluxo de caixa mensal", None, "cents", "sem_dados",
             "Precisa de renda (holerites/extratos) e de ao menos 1 mês completo de gastos.", "missing")
    mc = er["months_covered"]
    item("emergency_reserve", "Reserva de emergência acessível", mc, "meses",
         "sem_dados" if mc is None else ("saudavel" if mc >= 6 else ("atencao" if mc >= 3 else "critico")),
         "Meses de custo de vida cobertos pela reserva ACESSÍVEL (sem garantia/bloqueios). "
         "Saudável: ≥ 6. Atenção: 3–6. Crítico: < 3.", er["quality"])
    snaps = rows(conn, "SELECT month, liabilities_cents, net_worth_cents FROM net_worth_snapshots ORDER BY month DESC LIMIT 3")
    if len(snaps) >= 2:
        trend = snaps[0]["liabilities_cents"] - snaps[1]["liabilities_cents"]
        item("debt_trend", "Evolução das dívidas (mês a mês)", trend, "cents",
             "saudavel" if trend <= 0 else ("atencao" if trend <= 0.05 * max(snaps[1]["liabilities_cents"], 1) else "critico"),
             "Saudável: dívidas caindo ou estáveis. Atenção: subiram até 5%. Crítico: subiram mais de 5%.", "imported")
    else:
        item("debt_trend", "Evolução das dívidas", None, "cents", "sem_dados",
             "Precisa de 2 fechamentos mensais (./cfo.sh fechamento) para comparar.", "missing")
    nw = bs["net_worth"]["value"]
    item("net_worth", "Patrimônio líquido", nw, "cents",
         "sem_dados" if bs["net_worth"]["quality"] == "missing" else ("saudavel" if nw > 0 else "critico"),
         "Saudável: positivo. Crítico: negativo (dívidas maiores que tudo que você tem).", bs["net_worth"]["quality"])
    relevant = [i["status"] for i in ind if i["status"] != "sem_dados"]
    overall = "sem_dados" if not relevant else ("critico" if "critico" in relevant else
                                                ("atencao" if "atencao" in relevant else "saudavel"))
    return {"overall": overall, "rule": "Status geral = pior status entre os indicadores com dados.",
            "indicators": ind, "missing": [i["label"] for i in ind if i["status"] == "sem_dados"]}


def dashboard_data(conn, ref: date | None = None) -> dict:
    ref = ref or today()
    bs = balance_sheet(conn, ref)
    cards = cards_overview(conn, ref)
    av = averages(conn, ref)
    proj = cash_flow_projection(conn, ref, "realista", 90)
    ms = month_summary(conn, ref)
    bills = list_bills(conn, only_open=True)
    nws = rows(conn, "SELECT month, net_worth_cents, liabilities_cents, invested_cents, liquid_cents FROM net_worth_snapshots "
               "ORDER BY month")
    inv_hist = rows(conn, "SELECT substr(date,1,7) month, investment_id, amount_cents FROM investment_events "
                    "WHERE kind='valuation' ORDER BY date")
    return {
        "ref_date": ref.isoformat(),
        "summary": {"net_worth": bs["net_worth"], "cash_available_cents": bs["assets"]["cash_free_cents"],
                    "invested_cents": bs["assets"]["investments_cents"], "debts_cents": bs["liabilities"]["total_cents"],
                    "open_statements_cents": sum(c["open_statement_cents"] + c["closed_unpaid_cents"] for c in cards),
                    "bills_due_cents": sum(b["amount_cents"] for b in bills),
                    "end_of_month": ms["end_of_month_with_variable"]},
        "balance_sheet": bs, "cards": cards, "bills": bills, "averages": {k: v for k, v in av.items() if k != "flows"},
        "flows": av["flows"], "projection": {k: proj[k] for k in ("series", "events", "min_balance_cents",
                                                                    "first_negative_date", "missing", "assumptions")},
        "net_worth_history": nws, "investment_history": inv_hist, "health": health(conn, ref),
        "investments": list_investments(conn), "month_summary": ms,
    }
