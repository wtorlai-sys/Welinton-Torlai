"""Classificação automática de lançamentos (categoria + tipo contábil).

As regras do usuário (tabela category_rules) têm prioridade sobre as regras padrão.
A classificação de TIPO é o que evita erros contábeis: pagamento de fatura, transferência
própria, aplicação/resgate não são despesa nem renda.
"""
from __future__ import annotations

import re
import sqlite3
import unicodedata

CATEGORIES = [
    "Alimentação", "Mercado", "Combustível", "Transporte", "Lazer", "Assinaturas",
    "Compras pessoais", "Saúde", "Casa", "Educação", "Impostos e taxas", "Dívidas",
    "Salário", "Renda extra", "Investimentos", "Transferências", "Pagamento de cartão", "Outros",
]

# (padrão, categoria) — padrões em minúsculo e sem acento
DEFAULT_CATEGORY_RULES: list[tuple[str, str]] = [
    (r"ifood|rappi|restaurante|lanchonete|padaria|pizzaria|burger|mcdonald|bk |subway|cafe|churrascaria|food", "Alimentação"),
    (r"supermercado|mercado|atacadao|assai|carrefour|extra hiper|pao de acucar|hortifruti|sacolao|dia brasil|zaffari|big bompreco", "Mercado"),
    (r"posto|combustivel|shell|ipiranga|petrobras|br mania|gasolina|etanol", "Combustível"),
    (r"uber|99 ?app|99pop|99 tecnologia|cabify|onibus|metro|bilhete unico|passagem|estacionamento|pedagio|sem parar|conectcar|veloe", "Transporte"),
    (r"netflix|spotify|disney|hbo|max\.com|prime video|amazon prime|youtube premium|deezer|globoplay|apple\.com|google one|icloud|paramount|crunchyroll|chatgpt|openai|anthropic|claude\.ai", "Assinaturas"),
    (r"farmacia|drogaria|drogasil|droga raia|pague menos|panvel|hospital|clinica|laboratorio|unimed|amil|hapvida|sulamerica|odonto|medic", "Saúde"),
    (r"aluguel|condominio|enel|cemig|light s|copel|celesc|coelba|cpfl|energisa|equatorial|neoenergia|sabesp|copasa|cedae|sanepar|embasa|agua|energia|gas natural|comgas|internet|vivo|claro|tim |oi fibra|net servicos|leroy|telhanorte", "Casa"),
    (r"cinema|ingresso|show|bar |boteco|steam|playstation|xbox|nintendo|viagem|hotel|airbnb|booking|decolar", "Lazer"),
    (r"escola|faculdade|curso|udemy|alura|livraria|mensalidade escolar", "Educação"),
    (r"iof|tarifa|anuidade|juros|multa|encargo|iptu|ipva|darf|das |licenciamento", "Impostos e taxas"),
    (r"amazon|mercado ?livre|mercadolivre|shopee|magalu|magazine|americanas|shein|aliexpress|renner|riachuelo|c&a|centauro|netshoes|zara", "Compras pessoais"),
]

# (padrão, kind, categoria)
DEFAULT_KIND_RULES: list[tuple[str, str, str]] = [
    (r"pagamento (de )?fatura|pagto fatura|pag fatura|fatura (do )?cartao|pagamento cartao( de credito)?|nubank fatura|bradesco cartoes|pgto cartao", "card_payment", "Pagamento de cartão"),
    (r"pagamento recebido|pagamento efetuado|pgto recebido|credito de pagamento", "card_payment_received", "Pagamento de cartão"),
    (r"salario|pagto salario|pagamento de salario|folha de pagamento|proventos|vencimentos", "salary", "Salário"),
    (r"aplicacao|aplic\.|deposito (no|em) (cdb|caixinha|limite garantido)|guardado na caixinha|dinheiro guardado|tesouro direto compra", "investment_apply", "Investimentos"),
    (r"resgate|dinheiro resgatado|resg\.|rendimento resgatado", "investment_redeem", "Investimentos"),
    (r"estorno|reembolso|devolucao|chargeback|cancelamento de compra", "refund", "Outros"),
    (r"pagamento de boleto|pagto boleto|pag boleto|pagamento de titulo|pagamento conta", "bill_payment", "Outros"),
    (r"emprestimo|financiamento|consignado|parcela (do )?credito pessoal", "loan_payment", "Dívidas"),
    (r"tarifa|iof|anuidade|juros|encargos", "fee", "Impostos e taxas"),
]

TRANSFER_HINT = re.compile(r"transf|pix|ted|doc |transferencia")


def norm(text: str | None) -> str:
    if not text:
        return ""
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", t).strip()


def user_rules(conn: sqlite3.Connection | None) -> list[dict]:
    if conn is None:
        return []
    return [dict(r) for r in conn.execute("SELECT pattern, category, kind FROM category_rules ORDER BY priority, pattern")]


def classify(description: str | None, amount_cents: int, *, is_card: bool,
             conn: sqlite3.Connection | None = None) -> tuple[str, str]:
    """Retorna (kind, category) para um lançamento."""
    d = norm(description)
    for r in user_rules(conn):
        if r["pattern"] in d:
            kind = r["kind"] or _default_kind(amount_cents, is_card)
            return kind, r["category"]
    for pat, kind, cat in DEFAULT_KIND_RULES:
        if re.search(pat, d):
            if is_card:
                if kind in ("card_payment", "card_payment_received"):
                    return "card_payment_received", "Pagamento de cartão"
                if kind == "refund":
                    return "refund", _category(d)
                if kind == "fee":
                    return "fee", "Impostos e taxas"
                continue
            if kind == "card_payment_received":
                continue
            if kind == "refund" and amount_cents < 0:
                continue
            if kind == "salary" and amount_cents < 0:
                continue
            if kind == "investment_apply" and amount_cents > 0:
                kind = "investment_redeem"
            if kind == "investment_redeem" and amount_cents < 0:
                kind = "investment_apply"
            return kind, cat if kind not in ("bill_payment", "refund") else _category(d)
    kind = _default_kind(amount_cents, is_card)
    if not is_card and TRANSFER_HINT.search(d):
        kind = "transfer_in" if amount_cents > 0 else "transfer_out"
        return kind, "Transferências"
    cat = _category(d)
    if kind == "income" and cat == "Outros":
        cat = "Renda extra"
    return kind, cat


def _default_kind(amount_cents: int, is_card: bool) -> str:
    if is_card:
        return "expense" if amount_cents < 0 else "refund"
    return "expense" if amount_cents < 0 else "income"


def _category(d: str) -> str:
    for pat, cat in DEFAULT_CATEGORY_RULES:
        if re.search(pat, d):
            return cat
    return "Outros"


_INSTALLMENT = re.compile(r"(?:parcela|parc\.?|pcl)?\s*\(?(\d{1,2})\s*(?:/|de)\s*(\d{1,2})\)?\s*$", re.I)


def split_installment(description: str) -> tuple[str, int | None, int | None]:
    """'Loja X - Parcela 2/10' -> ('Loja X', 2, 10). Retorna (desc, None, None) se não for parcela."""
    m = _INSTALLMENT.search(description.strip())
    if not m:
        return description.strip(), None, None
    n, total = int(m[1]), int(m[2])
    if total < 2 or n < 1 or n > total:
        return description.strip(), None, None
    base = description[: m.start()].strip().rstrip("-–:|").strip()
    return base or description.strip(), n, total
