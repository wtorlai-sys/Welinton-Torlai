"""Mascaramento e logs sem dados bancários sensíveis."""
from __future__ import annotations

import logging
import re

_CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
_CPF = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
_AGCONTA = re.compile(r"(?i)\b(ag[êe]ncia|conta|ag|cc)\s*[:.]?\s*\d[\d.\-/]{3,}")
_MONEY = re.compile(r"R\$\s?-?[\d.]+,\d{2}")


def last4(card_number: str | None) -> str | None:
    """Nunca armazenar número completo de cartão: guarda só os 4 últimos dígitos."""
    if not card_number:
        return None
    digits = re.sub(r"\D", "", card_number)
    return digits[-4:] if len(digits) >= 4 else None


def mask_text(text: str) -> str:
    text = _CARD.sub(lambda m: "****" + re.sub(r"\D", "", m.group())[-4:], text)
    text = _CPF.sub("***.***.***-**", text)
    text = _AGCONTA.sub(lambda m: m.group(1) + " ****", text)
    return text


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        record.msg = _MONEY.sub("R$ ***", mask_text(msg))
        record.args = ()
        return True


def get_logger(name: str = "cfo") -> logging.Logger:
    log = logging.getLogger(name)
    if not log.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        h.addFilter(RedactingFilter())
        log.addHandler(h)
        log.setLevel(logging.INFO)
    return log
