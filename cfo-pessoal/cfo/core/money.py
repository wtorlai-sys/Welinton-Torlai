"""Dinheiro em centavos inteiros e formatação pt-BR."""
from __future__ import annotations

import re
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def parse_brl(value: str | float | int | Decimal | None) -> int | None:
    """Converte "R$ 1.234,56", "-1234.56", "1,234.56", 1234.56 em centavos (int)."""
    if value is None:
        return None
    if isinstance(value, int):
        return value * 100
    if isinstance(value, (float, Decimal)):
        return int((Decimal(str(value)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    s = str(value).strip()
    if not s:
        return None
    neg = s.startswith("-") or s.endswith("-") or (s.startswith("(") and s.endswith(")"))
    s = re.sub(r"[^\d.,]", "", s)
    if not s:
        return None
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):   # 1.234,56
            s = s.replace(".", "").replace(",", ".")
        else:                             # 1,234.56
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    try:
        cents = int((Decimal(s) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except InvalidOperation:
        return None
    return -cents if neg else cents


def brl(cents: int | None, signed: bool = False) -> str:
    if cents is None:
        return "—"
    neg = cents < 0
    v = abs(cents)
    inteiro = f"{v // 100:,}".replace(",", ".")
    s = f"R$ {inteiro},{v % 100:02d}"
    if neg:
        return "-" + s
    return ("+" + s) if signed and cents > 0 else s


def parse_date_br(s: str | None) -> date | None:
    """Aceita dd/mm/aaaa, dd/mm/aa, aaaa-mm-dd, aaaammdd."""
    if not s:
        return None
    s = str(s).strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.match(r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})", s)
    if m:
        y = int(m[3])
        y = y + 2000 if y < 100 else y
        return date(y, int(m[2]), int(m[1]))
    m = re.match(r"^(\d{4})(\d{2})(\d{2})", s)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    return None


def month_of(d: date | str) -> str:
    if isinstance(d, str):
        return d[:7]
    return f"{d.year:04d}-{d.month:02d}"


def add_months(ym: str, n: int) -> str:
    y, m = int(ym[:4]), int(ym[5:7])
    t = y * 12 + (m - 1) + n
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def safe_day(ym: str, day: int) -> date:
    import calendar
    y, m = int(ym[:4]), int(ym[5:7])
    return date(y, m, min(day, calendar.monthrange(y, m)[1]))
