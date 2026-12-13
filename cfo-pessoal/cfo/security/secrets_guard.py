"""Impede que senhas, tokens, códigos de autenticação e números completos de cartão sejam armazenados."""
from __future__ import annotations

import re

_SECRET_LABEL = re.compile(
    r"(?i)\b(senha|password|passcode|pin|token|c[óo]digo\s+de\s+(?:seguran[çc]a|verifica[çc][ãa]o|acesso|autentica[çc][ãa]o)|"
    r"cvv|cvc|otp|2fa|assinatura\s+eletr[ôo]nica|frase\s+secreta|chave\s+de\s+acesso|api[_\s-]?key|client[_\s-]?secret)"
    r"\s*[:=]\s*\S+")
_DIGITS = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")


def luhn_ok(num: str) -> bool:
    d = [int(c) for c in num][::-1]
    s = sum(d[0::2]) + sum(sum(divmod(2 * x, 10)) for x in d[1::2])
    return s % 10 == 0


def find_secrets(text: str) -> list[str]:
    found = [f"rótulo sensível: {m.group(1)}" for m in _SECRET_LABEL.finditer(text or "")]
    for m in _DIGITS.finditer(text or ""):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and luhn_ok(digits) and not digits.startswith(("8", "0")):
            found.append("possível número completo de cartão")
    return found


def scrub(text: str | None) -> str | None:
    """Remove segredos de um texto antes de armazenar."""
    if not text:
        return text
    text = _SECRET_LABEL.sub(lambda m: f"{m.group(1)}: [REMOVIDO]", text)

    def card(m):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and luhn_ok(digits) and not digits.startswith(("8", "0")):
            return "****" + digits[-4:]
        return m.group()
    return _DIGITS.sub(card, text)


def scrub_obj(obj):
    if isinstance(obj, str):
        return scrub(obj)
    if isinstance(obj, list):
        return [scrub_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k in ("barcode", "digitable") else scrub_obj(v)) for k, v in obj.items()
                if not re.search(r"(?i)senha|password|token|secret|cvv|otp", k)}
    return obj
