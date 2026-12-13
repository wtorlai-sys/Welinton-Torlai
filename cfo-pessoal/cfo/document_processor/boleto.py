"""Decodificação e validação de linha digitável / código de barras (FEBRABAN).

- Boleto bancário: linha digitável de 47 dígitos (código de barras de 44).
- Arrecadação (contas de consumo/tributos, começa com 8): 48 dígitos (44 no código de barras).

O fator de vencimento foi reiniciado em 22/02/2025 (fator 1000). Para um fator F, os candidatos são
07/10/1997 + F e 22/02/2025 + (F - 1000); escolhe-se o mais próximo da data de referência.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta

BASE_OLD = date(1997, 10, 7)
BASE_NEW = date(2025, 2, 22)


@dataclass
class BoletoInfo:
    kind: str                 # bancario | arrecadacao
    barcode44: str
    digitable: str | None
    valid: bool
    amount_cents: int | None
    due_date: date | None
    bank_code: str | None
    errors: list[str]


def only_digits(s: str) -> str:
    return re.sub(r"\D", "", s or "")


def mod10(num: str) -> int:
    total, weight = 0, 2
    for ch in reversed(num):
        p = int(ch) * weight
        total += p // 10 + p % 10
        weight = 1 if weight == 2 else 2
    return (10 - total % 10) % 10


def mod11_bank(num: str) -> int:
    total, weight = 0, 2
    for ch in reversed(num):
        total += int(ch) * weight
        weight = 2 if weight == 9 else weight + 1
    r = 11 - total % 11
    return 1 if r in (0, 10, 11) else r


def mod11_arrec(num: str) -> int:
    total, weight = 0, 2
    for ch in reversed(num):
        total += int(ch) * weight
        weight = 2 if weight == 9 else weight + 1
    r = total % 11
    return 0 if r in (0, 1) else (1 if r == 10 else 11 - r)


def due_from_factor(factor: int, ref: date) -> date | None:
    if factor == 0:
        return None
    cands = [BASE_OLD + timedelta(days=factor)]
    if factor >= 1000:
        cands.append(BASE_NEW + timedelta(days=factor - 1000))
    return min(cands, key=lambda d: abs((d - ref).days))


def factor_for(d: date) -> int:
    """Fator de vencimento para gerar boletos de teste."""
    f = (d - BASE_OLD).days
    return f if f <= 9999 else (d - BASE_NEW).days + 1000


def parse(code: str, ref: date | None = None) -> BoletoInfo | None:
    ref = ref or date.today()
    d = only_digits(code)
    if len(d) == 47:
        return _bank_from_digitable(d, ref)
    if len(d) == 48:
        return _arrec_from_digitable(d, ref)
    if len(d) == 44:
        return _arrec_barcode(d, None, ref, []) if d[0] == "8" else _bank_barcode(d, None, ref, [])
    return None


def _bank_from_digitable(d: str, ref: date) -> BoletoInfo:
    errors = []
    f1, dv1, f2, dv2, f3, dv3 = d[0:9], d[9], d[10:20], d[20], d[21:31], d[31]
    for i, (f, dv) in enumerate(((f1, dv1), (f2, dv2), (f3, dv3)), 1):
        if mod10(f) != int(dv):
            errors.append(f"DV do campo {i} inválido")
    barcode = d[0:4] + d[32] + d[33:47] + f1[4:9] + f2 + f3
    return _bank_barcode(barcode, d, ref, errors)


def _bank_barcode(b: str, digitable: str | None, ref: date, errors: list[str]) -> BoletoInfo:
    dv = int(b[4])
    if mod11_bank(b[:4] + b[5:]) != dv:
        errors.append("DV geral inválido")
    factor = int(b[5:9])
    amount = int(b[9:19])
    return BoletoInfo("bancario", b, digitable, not errors, amount or None, due_from_factor(factor, ref),
                      b[:3], errors)


def _arrec_from_digitable(d: str, ref: date) -> BoletoInfo:
    errors = []
    blocks = [d[i * 12:(i + 1) * 12] for i in range(4)]
    use10 = d[2] in "67"
    for i, blk in enumerate(blocks, 1):
        calc = mod10(blk[:11]) if use10 else mod11_arrec(blk[:11])
        if calc != int(blk[11]):
            errors.append(f"DV do bloco {i} inválido")
    barcode = "".join(blk[:11] for blk in blocks)
    return _arrec_barcode(barcode, d, ref, errors)


def _arrec_barcode(b: str, digitable: str | None, ref: date, errors: list[str]) -> BoletoInfo:
    ident = b[2]
    use10 = ident in "67"
    body = b[:3] + b[4:]
    calc = mod10(body) if use10 else mod11_arrec(body)
    if calc != int(b[3]):
        errors.append("DV geral inválido")
    amount = int(b[4:15]) if ident in "68" else None   # 6/8 = valor efetivo em reais
    due = None
    m = re.match(r"(20\d{2})(\d{2})(\d{2})", b[19:27])  # data AAAAMMDD costuma vir no campo livre
    if m:
        try:
            due = date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            due = None
    return BoletoInfo("arrecadacao", b, digitable, not errors, amount or None, due, None, errors)


def make_bank_digitable(bank: str, due: date, amount_cents: int, free: str = "0" * 25) -> str:
    """Gera uma linha digitável VÁLIDA (só para testes com dados fictícios)."""
    assert len(bank) == 3 and len(free) == 25
    head = bank + "9"
    tail = f"{factor_for(due):04d}{amount_cents:010d}" + free
    dv = mod11_bank(head + tail)
    barcode = head + str(dv) + tail
    f1 = barcode[0:4] + barcode[19:24]
    f2 = barcode[24:34]
    f3 = barcode[34:44]
    return (f1 + str(mod10(f1)) + f2 + str(mod10(f2)) + f3 + str(mod10(f3)) + barcode[4] + barcode[5:19])
