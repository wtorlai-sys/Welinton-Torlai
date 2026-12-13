"""Anonimização ANTES de qualquer texto ir para a IA (Claude/Anthropic ou outro modelo).

Substitui dados pessoais por marcadores consistentes ([CPF_1], [CONTA_1], [NOME_1]…).
O mapa marcador->valor real fica só na memória local e nunca é enviado.
Mantém o que é necessário para a análise financeira: valores, datas, nome de empresas/estabelecimentos.

Limitação honesta: é baseado em padrões. Nomes de pessoas fora dos padrões conhecidos podem escapar —
por isso o titular deve cadastrar seus nomes em CFO_OWNER_NAMES e o texto anonimizado deve ser
conferido por amostragem (./cfo.sh seguranca testar-anonimizacao).
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

_NAME = r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+|[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}"
_PERSON = rf"(?:{_NAME})(?:\s+(?:d[aeo]s?\s+)?(?:{_NAME})){{1,5}}"

# ordem importa: padrões mais longos/específicos primeiro
PATTERNS: list[tuple[str, re.Pattern]] = [
    ("BOLETO", re.compile(r"(?<!\d)(?:\d[\d.\s-]{45,60}\d)(?!\d)")),
    ("CARTAO", re.compile(r"(?<!\d)(?:\d{4}[ .-]?){3}\d{1,7}(?!\d)")),
    ("CARTAO", re.compile(r"(?i)(?:final|terminado em|\*{2,}\s?)\s*\d{4}")),
    ("CHAVE_PIX", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("CNPJ", re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")),
    ("CPF", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{3}\.?\*{3}\.?\*{3}-?\d{2}\b|\*{3}\.\d{3}\.\d{3}-\*{2}")),
    ("CPF", re.compile(r"(?i)(?<=cpf)[:\s]*\d{11}\b")),
    ("PIS", re.compile(r"\b\d{3}\.\d{5}\.\d{2}-\d\b")),
    ("RG", re.compile(r"(?i)\bRG[:\s]*[\d.xX-]{5,14}")),
    ("AGENCIA", re.compile(r"(?i)\b(?:ag[êe]ncia|ag\.?)\s*[:nº°]?\s*\d{3,5}(?:-\d)?")),
    ("CONTA", re.compile(r"(?i)\b(?:conta(?:\s+corrente|\s+poupan[çc]a)?|c/?c|cc)\s*[:nº°]?\s*\d[\d.\-]{3,14}")),
    ("MATRICULA", re.compile(r"(?i)\b(?:matr[ií]cula|registro|cod\.?\s*func(?:ion[áa]rio)?|chapa)\s*[:nº°]?\s*\d{2,12}")),
    ("TELEFONE", re.compile(r"(?<!\d)(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}-?\d{4}(?!\d)")),
    ("CEP", re.compile(r"\b\d{5}-\d{3}\b")),
    ("ENDERECO", re.compile(r"(?i)\b(?:rua|r\.|avenida|av\.|travessa|alameda|al\.|rodovia|estrada|praça|praca|"
                            r"largo|vila|quadra|qd\.?|lote|condom[ií]nio)\s+[^\n,;\[]{2,60}(?:,\s*(?:n[º°o.]?\s*)?\d+[^\n;\[]{0,25})?")),
    ("NOSSO_NUMERO", re.compile(r"(?i)nosso\s+n[úu]mero\s*[:]?\s*[\d./-]{5,25}")),
    ("NASCIMENTO", re.compile(r"(?i)nascimento\s*[:]?\s*\d{2}/\d{2}/\d{4}")),
    ("NOME", re.compile(rf"(?i:pix\s+(?:enviado|recebido)|transfer[êe]ncia\s+(?:enviada|recebida)|ted\s+(?:enviada|recebida)|"
                        rf"para|de|favorecido|pagador|sacado|titular|nome|funcion[áa]rio|colaborador)\s*[:\-–]?\s*({_PERSON})")),
]


@dataclass
class Anonymizer:
    owner_names: list[str] = field(default_factory=lambda: [n.strip() for n in
                                   os.environ.get("CFO_OWNER_NAMES", "").split(",") if n.strip()])
    mapping: dict[str, str] = field(default_factory=dict)
    counters: dict[str, int] = field(default_factory=dict)

    def _token(self, kind: str, value: str) -> str:
        key = f"{kind}:{value.strip().lower()}"
        if key not in self.mapping:
            self.counters[kind] = self.counters.get(kind, 0) + 1
            self.mapping[key] = f"[{kind}_{self.counters[kind]}]"
        return self.mapping[key]

    def anonymize(self, text: str) -> str:
        if not text:
            return text
        for name in sorted(self.owner_names, key=len, reverse=True):
            text = re.sub(re.escape(name), "[TITULAR]", text, flags=re.I)
            for part in name.split():
                if len(part) > 3:
                    text = re.sub(rf"\b{re.escape(part)}\b", "[TITULAR]", text, flags=re.I)
        for kind, pat in PATTERNS:
            if kind == "NOME":
                text = pat.sub(lambda m: m.group(0).replace(m.group(1), self._token(kind, m.group(1))), text)
            else:
                text = pat.sub(lambda m: self._token(kind, m.group(0)), text)
        return text

    def anonymize_obj(self, obj):
        if isinstance(obj, str):
            return self.anonymize(obj)
        if isinstance(obj, list):
            return [self.anonymize_obj(x) for x in obj]
        if isinstance(obj, dict):
            return {k: (v if k in SAFE_KEYS else self.anonymize_obj(v)) for k, v in obj.items()}
        return obj


# chaves cujo conteúdo é estrutural/numérico e não precisa ser anonimizado
SAFE_KEYS = {"date", "due_date", "closing_date", "ref_month", "competence", "pay_date", "kind", "category",
             "status", "quality", "validation_status", "doc_type", "month", "id", "account_id", "card_id"}


def anonymize(text: str) -> str:
    return Anonymizer().anonymize(text)
