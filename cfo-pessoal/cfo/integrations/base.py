"""Base de todas as integrações bancárias: SOMENTE LEITURA, por construção.

- O cliente HTTP só permite GET. POST é aceito apenas para endpoints de autenticação do provedor
  listados explicitamente (troca de client_id/secret por token temporário, que fica só na memória).
- Não existe — e não deve existir — método para pagar, fazer PIX, transferir, contratar crédito,
  resgatar ou aplicar. Há um teste automatizado que falha se algo assim aparecer no código.
- Senha bancária, token de acesso e códigos de autenticação NUNCA são persistidos.
"""
from __future__ import annotations

import json
import urllib.request
from abc import ABC, abstractmethod
from urllib.parse import urlparse

FORBIDDEN_OPERATIONS = ("pagamento", "pix", "transferência", "contratação de crédito", "resgate", "aplicação",
                        "alteração cadastral bancária")


class ForbiddenOperation(PermissionError):
    pass


class ReadOnlyHTTP:
    def __init__(self, base_url: str, auth_post_paths: tuple[str, ...] = ()):
        if not base_url.startswith("https://"):
            raise ValueError("Integrações só por HTTPS")
        self.base_url = base_url.rstrip("/")
        self.host = urlparse(base_url).hostname
        self.auth_post_paths = auth_post_paths
        self._token: str | None = None   # só em memória

    def request(self, method: str, path: str, body: dict | None = None, headers: dict | None = None) -> dict:
        method = method.upper()
        if method == "POST" and path not in self.auth_post_paths:
            raise ForbiddenOperation(f"POST bloqueado em {path}: integrações são somente leitura")
        if method not in ("GET", "POST"):
            raise ForbiddenOperation(f"Método {method} bloqueado: integrações são somente leitura")
        url = self.base_url + path
        if urlparse(url).hostname != self.host:
            raise ForbiddenOperation("Host diferente do configurado")
        h = {"Accept": "application/json", "User-Agent": "cfo-pessoal"}
        if self._token:
            h["X-API-KEY"] = self._token
        h.update(headers or {})
        data = json.dumps(body).encode() if body is not None else None
        if data:
            h["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())


class BankConnector(ABC):
    """Contrato de um conector. Apenas leitura."""
    name: str = "base"
    read_only: bool = True

    @abstractmethod
    def list_accounts(self) -> list[dict]: ...

    @abstractmethod
    def list_transactions(self, account_id: str, start: str, end: str) -> list[dict]: ...

    def __getattr__(self, item: str):
        if any(w in item.lower() for w in ("pay", "pix", "transfer", "withdraw", "redeem", "invest", "loan", "boleto_pay")):
            raise ForbiddenOperation(f"Operação '{item}' não existe: o CFO Pessoal nunca executa transações")
        raise AttributeError(item)
