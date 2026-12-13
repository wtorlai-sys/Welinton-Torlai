"""Parsers determinísticos. Cada um devolve um dicionário no contrato `cfo.extraction.v1` (ver extraction.py)."""
from __future__ import annotations

import csv
import io
import re
from datetime import date
from pathlib import Path

from ..core.categorize import norm
from ..core.money import month_of, parse_brl, parse_date_br
from ..security.redact import last4
from . import boleto as boleto_mod

MONTHS_PT = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6, "jul": 7, "ago": 8, "set": 9, "out": 10,
             "nov": 11, "dez": 12}
MONTH_NAMES = {"janeiro": 1, "fevereiro": 2, "marco": 3, "abril": 4, "maio": 5, "junho": 6, "julho": 7, "agosto": 8,
               "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12}


def base(doc_type: str, extractor: str, confidence: float, **kw) -> dict:
    d = {"schema": "cfo.extraction.v1", "doc_type": doc_type, "extractor": extractor, "confidence": confidence,
         "warnings": []}
    d.update(kw)
    return d


def read_text_file(path: Path) -> str:
    raw = path.read_bytes()
    for encd in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(encd)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "ignore")


# ======================================================================= OFX
def _tag(block: str, tag: str) -> str | None:
    m = re.search(rf"<{tag}>\s*([^<\r\n]*)", block, re.I)
    return m.group(1).strip() if m else None


def parse_ofx(path: Path) -> dict:
    text = read_text_file(path)
    is_card = bool(re.search(r"<CREDITCARDMSGSRSV1>|<CCSTMTRS>", text, re.I))
    org = _tag(text, "ORG") or ""
    bankid = _tag(text, "BANKID") or ""
    institution = guess_institution(org + " " + bankid + " " + path.name)
    txs = []
    for blk in re.findall(r"<STMTTRN>(.*?)(?:</STMTTRN>|(?=<STMTTRN>)|(?=</BANKTRANLIST>))", text, re.I | re.S):
        amt = parse_brl(_tag(blk, "TRNAMT").replace(",", ".") if _tag(blk, "TRNAMT") else None)
        d = parse_date_br((_tag(blk, "DTPOSTED") or "")[:8])
        if amt is None or d is None:
            continue
        desc = " ".join(filter(None, [_tag(blk, "NAME"), _tag(blk, "MEMO")])) or (_tag(blk, "TRNTYPE") or "")
        txs.append({"date": d.isoformat(), "amount_cents": amt, "description": desc.strip(),
                    "external_id": _tag(blk, "FITID")})
    out = base("card_statement" if is_card else "bank_statement", "ofx", 0.97, institution=institution,
               transactions=txs)
    acct = _tag(text, "ACCTID")
    if is_card:
        out["card_last4"] = last4(acct)
    bal = re.search(r"<LEDGERBAL>(.*?)(?:</LEDGERBAL>|<AVAILBAL>|$)", text, re.I | re.S)
    if bal and not is_card:
        amt = parse_brl((_tag(bal.group(1), "BALAMT") or "").replace(",", "."))
        d = parse_date_br((_tag(bal.group(1), "DTASOF") or "")[:8])
        if amt is not None and d:
            out["balance"] = {"date": d.isoformat(), "amount_cents": amt}
    if not txs:
        out["warnings"].append("Nenhuma transação encontrada no OFX")
    return out


# ======================================================================= CSV / XLSX
def guess_institution(text: str) -> str | None:
    t = norm(text)
    if "nubank" in t or "nu pagamentos" in t or re.search(r"\b0?260\b", t) or "nu financeira" in t:
        return "Nubank"
    if "bradesco" in t or re.search(r"\b0?237\b", t):
        return "Bradesco"
    for name in ("itau", "santander", "inter", "caixa", "c6", "banco do brasil", "picpay", "mercado pago"):
        if name in t:
            return name.title()
    return None


def _rows_from_csv(text: str) -> list[list[str]]:
    sample = text[:4096]
    delim = ";" if sample.count(";") > sample.count(",") else ","
    return [r for r in csv.reader(io.StringIO(text), delimiter=delim)]


def _find_header(rows_: list[list[str]]) -> tuple[int, dict] | None:
    for i, r in enumerate(rows_[:40]):
        cols = [norm(c) for c in r]
        idx = {}
        for j, c in enumerate(cols):
            if c in ("date", "data", "data lancamento", "data do lancamento", "data movimento", "dt lancamento") \
                    or c.startswith("data"):
                idx.setdefault("date", j)
            elif c in ("title", "descricao", "historico", "lancamento", "description", "estabelecimento", "memo") \
                    or c.startswith("descri") or c.startswith("hist"):
                idx.setdefault("desc", j)
            elif c in ("amount", "valor", "valor (r$)", "value") or c.startswith("valor"):
                idx.setdefault("amount", j)
            elif c.startswith("credito") or c.startswith("entrada"):
                idx.setdefault("credit", j)
            elif c.startswith("debito") or c.startswith("saida"):
                idx.setdefault("debit", j)
            elif c.startswith("saldo"):
                idx.setdefault("balance", j)
            elif c in ("identificador", "id", "fitid"):
                idx.setdefault("id", j)
        if "date" in idx and ("amount" in idx or "credit" in idx or "debit" in idx):
            return i, idx
    return None


def parse_table(rows_: list[list[str]], filename: str, extractor: str, hint_text: str = "") -> dict:
    found = _find_header(rows_)
    institution = guess_institution(filename + " " + hint_text)
    if not found:
        return base("unknown", extractor, 0.0, institution=institution,
                    warnings=["Cabeçalho com data e valor não encontrado"])
    h, idx = found
    header = [norm(c) for c in rows_[h]]
    # Fatura Nubank (date,title,amount): valores positivos = compras -> inverter sinal
    nubank_card = header[:3] == ["date", "title", "amount"]
    is_card = nubank_card or "fatura" in norm(filename) or "cartao" in norm(filename)
    if nubank_card:
        institution = institution or "Nubank"
    txs, last_balance = [], None
    for r in rows_[h + 1:]:
        if len(r) <= idx["date"]:
            continue
        d = parse_date_br(r[idx["date"]])
        if not d:
            continue
        desc = r[idx["desc"]].strip() if "desc" in idx and len(r) > idx["desc"] else ""
        if norm(desc) in ("saldo anterior", "saldo do dia", "saldo final", "s a l d o"):
            if "balance" in idx and len(r) > idx["balance"]:
                b = parse_brl(r[idx["balance"]])
                if b is not None:
                    last_balance = {"date": d.isoformat(), "amount_cents": b}
            continue
        if "amount" in idx:
            amt = parse_brl(r[idx["amount"]]) if len(r) > idx["amount"] else None
        else:
            cr = parse_brl(r[idx["credit"]]) if "credit" in idx and len(r) > idx["credit"] else None
            db = parse_brl(r[idx["debit"]]) if "debit" in idx and len(r) > idx["debit"] else None
            amt = (abs(cr) if cr else 0) - (abs(db) if db else 0) if (cr or db) else None
        if amt is None or amt == 0:
            continue
        if nubank_card:
            amt = -amt
        t = {"date": d.isoformat(), "amount_cents": amt, "description": desc}
        if "id" in idx and len(r) > idx["id"] and r[idx["id"]].strip():
            t["external_id"] = r[idx["id"]].strip()
        txs.append(t)
        if "balance" in idx and len(r) > idx["balance"]:
            b = parse_brl(r[idx["balance"]])
            if b is not None:
                last_balance = {"date": d.isoformat(), "amount_cents": b}
    out = base("card_statement" if is_card else "bank_statement", extractor, 0.95 if txs else 0.2,
               institution=institution, transactions=txs)
    if last_balance and not is_card:
        out["balance"] = last_balance
    if is_card:
        m = re.search(r"(\d{4})-(\d{2})-(\d{2})", filename)
        if m:  # Nubank exporta "Nubank_AAAA-MM-DD.csv" com a data de vencimento
            out["statement"] = {"ref_month": f"{m[1]}-{m[2]}", "due_date": f"{m[1]}-{m[2]}-{m[3]}"}
    if not institution:
        out["warnings"].append("Instituição não identificada — informe com --instituicao")
    return out


def parse_csv(path: Path) -> dict:
    text = read_text_file(path)
    return parse_table(_rows_from_csv(text), path.name, "csv", text[:2000])


def parse_xlsx(path: Path) -> dict:
    import openpyxl
    wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    ws = wb.active
    rws = []
    for r in ws.iter_rows(values_only=True):
        rws.append(["" if v is None else (v.strftime("%d/%m/%Y") if hasattr(v, "strftime") else
                                          (f"{v:.2f}" if isinstance(v, float) else str(v))) for v in r])
    wb.close()
    return parse_table(rws, path.name, "xlsx", " ".join(" ".join(r) for r in rws[:10]))


# ======================================================================= PDFs (heurísticos -> sempre revisão)
_MONEY = r"(-?\s?R?\$?\s?\d{1,3}(?:\.\d{3})*,\d{2}-?)"


def _money_after(label: str, text: str) -> int | None:
    m = re.search(label + r"[^\d\-\n]{0,40}" + _MONEY, text, re.I)
    return abs(parse_brl(m.group(1))) if m else None


def _date_after(label: str, text: str) -> date | None:
    m = re.search(label + r"[^\d\n]{0,30}(\d{2}/\d{2}/\d{2,4})", text, re.I)
    return parse_date_br(m.group(1)) if m else None


def parse_payslip_text(text: str) -> dict:
    t = norm(text)
    p: dict = {"items": []}
    p["gross_cents"] = _money_after(r"total (de |dos )?(vencimentos|proventos)", t) or _money_after(r"salario bruto", t)
    p["net_cents"] = _money_after(r"(valor |total )?liquido( a receber)?", t)
    p["base_salary_cents"] = _money_after(r"salario base|salario mensal|salario contratual", t)
    p["inss_cents"] = _money_after(r"\binss\b", t) or 0
    p["irrf_cents"] = _money_after(r"\bi\.?r\.?r\.?f\.?\b|imposto de renda", t) or 0
    p["overtime_cents"] = _money_after(r"horas? extras?|h\.? ?extra", t) or 0
    p["advances_cents"] = _money_after(r"adiantamento", t) or 0
    total_desc = _money_after(r"total (de |dos )?descontos", t)
    known = p["inss_cents"] + p["irrf_cents"] + p["advances_cents"]
    if total_desc is not None and total_desc > known:
        p["other_discounts_cents"] = total_desc - known
    comp = re.search(r"(?:referencia|competencia|mes/ano|periodo)[^\d\n]{0,20}(\d{2})[/-](\d{4})", t)
    if comp:
        p["competence"] = f"{comp[2]}-{comp[1]}"
    else:
        m = re.search(r"(" + "|".join(MONTH_NAMES) + r")\s*(?:de\s*)?/?\s*(\d{4})", t)
        if m:
            p["competence"] = f"{m[2]}-{MONTH_NAMES[m[1]]:02d}"
    pd_ = _date_after(r"data (de |do )?(pagamento|credito)", t)
    if pd_:
        p["pay_date"] = pd_.isoformat()
    if "adiantamento" in t[:300] and "quinzenal" in t:
        p["kind"] = "advance"
    elif "13" in t[:400] and "decimo terceiro" in t:
        p["kind"] = "13th"
    elif "ferias" in t[:400]:
        p["kind"] = "vacation"
    found = sum(1 for k in ("gross_cents", "net_cents", "competence") if p.get(k))
    out = base("payslip", "pdf_payslip", 0.3 + 0.2 * found, payslip=p)
    if found < 3:
        out["warnings"].append("Holerite com campos essenciais ausentes — confirmar manualmente ou extrair com o Claude")
    return out


_LINHA = re.compile(r"(?<!\d)(\d{5}[.\s]?\d{5}\s?\d{5}[.\s]?\d{6}\s?\d{5}[.\s]?\d{6}\s?\d\s?\d{14}|"
                    r"\d{11,12}[\s-]?\d\s?\d{11}[\s-]?\d\s?\d{11}[\s-]?\d\s?\d{11}[\s-]?\d)(?!\d)")


def parse_boleto_text(text: str, ref: date) -> dict:
    t = norm(text)
    out = base("boleto", "pdf_boleto", 0.3)
    bill: dict = {}
    for m in _LINHA.finditer(text):
        info = boleto_mod.parse(m.group(1), ref)
        if info and info.valid:
            bill["barcode"] = boleto_mod.only_digits(m.group(1))
            bill["amount_cents"] = info.amount_cents
            if info.due_date:
                bill["due_date"] = info.due_date.isoformat()
            out["confidence"] = 0.8
            break
    if "amount_cents" not in bill or bill.get("amount_cents") is None:
        v = _money_after(r"valor (do documento|cobrado|a pagar|total)", t) or _money_after(r"total a pagar", t)
        if v:
            bill["amount_cents"] = v
    if "due_date" not in bill:
        d = _date_after(r"vencimento", t)
        if d:
            bill["due_date"] = d.isoformat()
    m = re.search(r"benefici[aá]rio[^\n]*\n?\s*([^\n]{3,80})", text, re.I)
    if m:
        payee = re.sub(r"\s*(cnpj|cpf).*$", "", m.group(1), flags=re.I).strip(" :-")
        bill["payee"] = payee
    cn = re.search(r"\b(\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})\b", text)
    if cn:
        bill["cnpj"] = cn.group(1)
    if not bill.get("payee"):
        bill["payee"] = guess_institution(text) or "Beneficiário não identificado"
        out["warnings"].append("Beneficiário não identificado")
    if bill.get("barcode") and bill.get("payee") and bill.get("amount_cents") and bill.get("due_date") \
            and "nao identificado" not in norm(bill["payee"]):
        out["confidence"] = 0.92
    out["bill"] = bill
    return out


def parse_card_statement_text(text: str, ref: date) -> dict:
    t = norm(text)
    st: dict = {}
    st["total_cents"] = _money_after(r"(valor )?total (da|desta) fatura|total a pagar", t)
    st["minimum_cents"] = _money_after(r"pagamento minimo", t)
    d = _date_after(r"vencimento", t)
    if d:
        st["due_date"] = d.isoformat()
        st["ref_month"] = month_of(d)
    c = _date_after(r"fechamento", t)
    if c:
        st["closing_date"] = c.isoformat()
    lim = _money_after(r"limite total", t)
    if lim:
        st["credit_limit_cents"] = lim
    txs = []
    year = d.year if d else ref.year
    for m in re.finditer(r"^\s*(\d{2})[ /](\d{2}|[a-z]{3})\s+(.{3,80}?)\s+" + _MONEY + r"\s*$", t, re.M):
        mon = MONTHS_PT.get(m[2]) if not m[2].isdigit() else int(m[2])
        if not mon:
            continue
        y = year - 1 if d and mon > d.month else year
        try:
            dt = date(y, mon, int(m[1]))
        except ValueError:
            continue
        amt = parse_brl(m[4])
        desc = m[3].strip()
        if re.search(r"pagamento|credito|estorno", desc):
            txs.append({"date": dt.isoformat(), "amount_cents": abs(amt), "description": desc})
        else:
            txs.append({"date": dt.isoformat(), "amount_cents": -abs(amt), "description": desc})
    found = sum(1 for k in ("total_cents", "due_date") if st.get(k))
    out = base("card_statement", "pdf_card", 0.3 + 0.2 * found + (0.1 if txs else 0),
               institution=guess_institution(text), statement=st, transactions=txs)
    if st.get("total_cents") and txs:
        computed = -sum(x["amount_cents"] for x in txs)
        if abs(computed - st["total_cents"]) > 100:
            out["warnings"].append("Soma das compras lidas não bate com o total da fatura — leitura incompleta; "
                                   "recomenda-se extração assistida (Claude) ou CSV/OFX do banco")
    return out


def parse_bank_statement_text(text: str) -> dict:
    txs = []
    for m in re.finditer(r"^\s*(\d{2}/\d{2}/\d{2,4})\s+(.{3,90}?)\s+" + _MONEY + r"(?:\s+" + _MONEY + r")?\s*$",
                         text, re.M):
        d = parse_date_br(m[1])
        amt = parse_brl(m[3])
        if d and amt:
            txs.append({"date": d.isoformat(), "amount_cents": amt, "description": m[2].strip()})
    out = base("bank_statement", "pdf_bank", 0.5 if txs else 0.1, institution=guess_institution(text),
               transactions=txs)
    out["warnings"].append("Extrato em PDF: sinais (entrada/saída) podem ter sido inferidos incorretamente; prefira OFX/CSV")
    return out


def parse_payment_proof_text(text: str) -> dict:
    t = norm(text)
    pp: dict = {}
    v = _money_after(r"valor( pago| do pagamento| total)?", t)
    if v:
        pp["amount_cents"] = v
    d = _date_after(r"data (do pagamento|da transacao|de pagamento|do debito)", t) or _date_after(r"pago em", t)
    if d:
        pp["date"] = d.isoformat()
    for m in _LINHA.finditer(text):
        pp["barcode"] = boleto_mod.only_digits(m.group(1))
        break
    return base("payment_proof", "pdf_proof", 0.6 if len(pp) >= 2 else 0.3, payment_proof=pp)
