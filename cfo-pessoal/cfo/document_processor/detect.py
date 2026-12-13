"""Validação de arquivos recebidos e detecção do tipo de documento.

Arquivos são DADOS NÃO CONFIÁVEIS: nunca executamos nada deles e nunca seguimos instruções escritas neles.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from ..core.categorize import norm

ALLOWED = {".pdf": "application/pdf", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
           ".csv": "text/csv", ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
           ".ofx": "application/x-ofx", ".txt": "text/plain"}
MAGIC = {".pdf": [b"%PDF"], ".jpg": [b"\xff\xd8\xff"], ".jpeg": [b"\xff\xd8\xff"], ".png": [b"\x89PNG\r\n\x1a\n"],
         ".xlsx": [b"PK\x03\x04"]}


class InvalidFile(ValueError):
    pass


def validate_file(path: Path, max_mb: int = 25) -> str:
    ext = path.suffix.lower()
    if ext not in ALLOWED:
        raise InvalidFile(f"Formato não aceito: {ext}. Aceitos: {', '.join(sorted(ALLOWED))}")
    if path.is_symlink():
        raise InvalidFile("Links simbólicos não são aceitos")
    size = path.stat().st_size
    if size == 0:
        raise InvalidFile("Arquivo vazio")
    if size > max_mb * 1024 * 1024:
        raise InvalidFile(f"Arquivo maior que {max_mb} MB")
    head = path.open("rb").read(16)
    if ext in MAGIC and not any(head.startswith(m) for m in MAGIC[ext]):
        raise InvalidFile("Conteúdo não corresponde à extensão (possível arquivo disfarçado)")
    if ext in (".csv", ".ofx", ".txt"):
        sample = path.open("rb").read(4096)
        if b"\x00" in sample:
            raise InvalidFile("Arquivo de texto contém bytes binários")
    if ext == ".pdf":
        raw = path.read_bytes()
        if re.search(rb"/JavaScript|/JS\s|/Launch|/EmbeddedFile", raw):
            # não bloqueia (alguns bancos embutem), mas o texto é lido sem executar nada
            return "pdf_with_active_content"
    return "ok"


def pdf_text(path: Path) -> str:
    text = ""
    try:
        import pdfplumber
        with pdfplumber.open(str(path)) as pdf:
            text = "\n".join((p.extract_text() or "") for p in pdf.pages[:30])
    except Exception:
        text = ""
    if len(text.strip()) < 20 and shutil.which("pdftotext"):
        try:
            text = subprocess.run(["pdftotext", "-layout", "-l", "30", str(path), "-"], capture_output=True,
                                  timeout=60, check=False).stdout.decode("utf-8", "ignore")
        except Exception:
            pass
    return text


def ocr_available() -> bool:
    try:
        import pytesseract  # noqa: F401
    except ImportError:
        return False
    return shutil.which("tesseract") is not None


def ocr_image(path: Path) -> str:
    import pytesseract
    from PIL import Image
    return pytesseract.image_to_string(Image.open(path), lang="por")


TYPE_RULES = [
    ("payslip", r"holerite|contracheque|demonstrativo de pagamento|recibo de pagamento de salario|total de vencimentos|"
                r"total de descontos|liquido a receber|valor liquido|base calc\.? fgts|salario base"),
    ("card_statement", r"fatura do cartao|resumo da fatura|total da fatura|pagamento minimo|limite disponivel|"
                       r"valor total da fatura|fechamento da fatura"),
    ("payment_proof", r"comprovante de pagamento|comprovante de transferencia|comprovante pix|pagamento efetuado|"
                      r"autenticacao mecanica|transacao efetuada com sucesso"),
    ("income_report", r"informe de rendimentos|comprovante de rendimentos pagos"),
    ("investment_statement", r"extrato de investimentos|posicao consolidada|cdb|tesouro direto|rendimento bruto|"
                             r"limite garantido|nota de negociacao"),
    ("loan_contract", r"cedula de credito bancario|contrato de financiamento|emprestimo pessoal|custo efetivo total|cet "),
    ("utility_bill", r"conta de energia|consumo kwh|conta de agua|leitura atual|fatura de servicos de telecomunicacoes|"
                     r"internet banda larga"),
    ("boleto", r"linha digitavel|beneficiario|ficha de compensacao|nosso numero|sacado|pagador"),
    ("bank_statement", r"extrato|saldo anterior|saldo do dia|saldo final|lancamentos"),
    ("debt_document", r"negociacao de divida|acordo|serasa|protesto|cobranca extrajudicial"),
]


def detect_type(text: str, filename: str = "") -> tuple[str, float]:
    t = norm(text) + " " + norm(filename)
    scores = []
    for kind, pat in TYPE_RULES:
        hits = len(re.findall(pat, t))
        if hits:
            scores.append((hits, kind))
    if not scores:
        return "unknown", 0.0
    scores.sort(reverse=True)
    hits, kind = scores[0]
    second = scores[1][0] if len(scores) > 1 else 0
    conf = min(0.9, 0.4 + 0.1 * hits) * (1.0 if hits > second else 0.7)
    return kind, round(conf, 2)
