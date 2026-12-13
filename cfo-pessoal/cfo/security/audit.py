"""Auditoria de segurança e privacidade, executável a qualquer momento: ./cfo.sh seguranca auditoria

Só LÊ: lista nomes/permissões de arquivos (nunca o conteúdo), variáveis de ambiente (só os NOMES)
e configuração. Não exclui nem altera nada.
"""
from __future__ import annotations

import os
import re
import stat
import subprocess
from pathlib import Path

from ..config import PROJECT_ROOT, get_settings

REPO_ROOT = PROJECT_ROOT.parent
SERVICE_ENV_HINTS = {
    "ANTHROPIC_API_KEY": "API da Anthropic (modelos Claude)",
    "OPENAI_API_KEY": "API da OpenAI",
    "PLUGGY_CLIENT_ID": "Pluggy (Open Finance)", "PLUGGY_CLIENT_SECRET": "Pluggy (Open Finance)",
    "BELVO_SECRET_ID": "Belvo (Open Finance)",
    "GOOGLE_APPLICATION_CREDENTIALS": "Google Cloud",
    "AWS_ACCESS_KEY_ID": "AWS",
}


def _mode(p: Path) -> str:
    return oct(p.stat().st_mode & 0o777)


def _too_open(p: Path) -> bool:
    return bool(p.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO))


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(REPO_ROOT), *args], capture_output=True, text=True, timeout=20).stdout
    except Exception:
        return ""


def run_audit() -> dict:
    s = get_settings()
    findings: list[dict] = []

    def f(sev: str, area: str, msg: str, fix: str = ""):
        findings.append({"severidade": sev, "area": area, "achado": msg, "correcao": fix})

    # 1. onde o código está rodando
    remote = bool(os.environ.get("CLAUDE_CODE_REMOTE"))
    env = {"executando_em": "container na nuvem (Claude Code remoto, infraestrutura Anthropic)" if remote
           else "computador local", "remoto": remote}
    if remote:
        f("CRÍTICO", "ambiente", "Este ambiente é um container na nuvem, não o seu computador. Qualquer documento "
          "colocado aqui sai do seu computador, e o container é temporário (dados podem ser perdidos).",
          "Importar documentos reais SOMENTE numa instalação no seu próprio computador.")

    # 2. pastas e arquivos acessíveis (nomes e permissões, nunca conteúdo)
    inventory = []
    for d in (s.data_dir, s.inbox, s.processed, s.reports, s.backups, s.db_path.parent, s.data_dir / "tmp"):
        if d.exists():
            files = [p for p in d.iterdir() if p.is_file() and p.name != ".gitkeep"]
            inventory.append({"pasta": str(d.relative_to(PROJECT_ROOT)) if d.is_relative_to(PROJECT_ROOT) else str(d),
                              "permissao": _mode(d), "arquivos": len(files),
                              "texto_puro": sum(1 for p in files if not p.name.endswith((".enc", ".cfobak", ".lock", ".salt")))})
            if _too_open(d):
                f("ALTO", "permissões", f"Pasta {d.name} acessível a outros usuários ({_mode(d)})", f"chmod 700 {d}")
            for p in files:
                if _too_open(p):
                    f("ALTO", "permissões", f"Arquivo em {d.name}/ com permissão {_mode(p)}", "chmod 600 no arquivo")
    if (s.data_dir / "tmp").exists() and any((s.data_dir / "tmp").iterdir()):
        f("MÉDIO", "documentos", "Há documentos decifrados temporários em data/tmp", "./cfo.sh seguranca limpar-tmp")
    if s.inbox.exists():
        n = len([p for p in s.inbox.iterdir() if p.is_file() and p.name != ".gitkeep"])
        if n:
            f("MÉDIO", "documentos", f"{n} arquivo(s) em texto puro na inbox aguardando importação",
              "Importar (gera cópia cifrada) e, se desejar, ativar CFO_INBOX_REMOVE_PLAINTEXT=1")
    from ..database.db import plaintext_db_residue
    for p in plaintext_db_residue(s):
        f("ALTO", "banco", f"Banco SQLite em texto puro encontrado: {p.name}", "Migrar para o banco cifrado")

    # 3. chave e segredos
    from .keys import key_source
    ks = key_source()
    keyinfo = {"origem_da_chave": ks}
    if ks == "none":
        f("INFO", "chaves", "Chave mestra ainda não criada (sistema não inicializado)", "./cfo.sh init")
    elif ks == "env":
        inside = s.env_path.exists() and "CFO_MASTER_KEY=" in s.env_path.read_text()
        f("MÉDIO", "chaves", "Chave mestra em variável de ambiente" + (" gravada no .env DENTRO do projeto" if inside else ""),
          "Usar CFO_MASTER_KEY_FILE fora do projeto ou CFO_KEY_MODE=passphrase")
    elif ks == "file":
        kp = Path(os.environ["CFO_MASTER_KEY_FILE"]).expanduser()
        keyinfo["arquivo_dentro_do_projeto"] = kp.resolve().is_relative_to(REPO_ROOT)
        if keyinfo["arquivo_dentro_do_projeto"]:
            f("ALTO", "chaves", "Arquivo da chave mestra está dentro do repositório", "Mover para ~/.config/cfo-pessoal/")
        if kp.exists() and _too_open(kp):
            f("ALTO", "chaves", "Arquivo da chave com permissão aberta", f"chmod 600 {kp}")
    if s.env_path.exists() and _too_open(s.env_path):
        f("ALTO", "chaves", f".env com permissão {_mode(s.env_path)}", "chmod 600 cfo-pessoal/.env")
    services = sorted({v for k, v in SERVICE_ENV_HINTS.items() if os.environ.get(k)})

    # 4. Git (repositório público?)
    tracked = _git("ls-files").splitlines()
    leaked = [t for t in tracked if re.search(r"(^|/)\.env$|\.sqlite3?$|\.db$|\.enc$|\.cfobak$|\.ofx$|master\.key|"
                                              r"cfo-pessoal/data/(?!.*\.gitkeep$)", t)]
    if leaked:
        f("CRÍTICO", "git", f"{len(leaked)} arquivo(s) sensível(is) versionado(s) no Git", "Remover do índice e do histórico")
    probes = ["cfo-pessoal/.env", "cfo-pessoal/data/inbox/x.pdf", "cfo-pessoal/data/db/cfo.sqlite3.enc",
              "cfo-pessoal/data/backups/b.cfobak", "cfo-pessoal/data/processed/a.enc", "cfo-pessoal/data/reports/r.pdf",
              "cfo-pessoal/data/tmp/t.png", "extrato.ofx"]
    ignored = set(_git("check-ignore", *probes).split())
    not_ignored = [p for p in probes if p not in ignored]
    if not_ignored:
        f("CRÍTICO", "git", "Caminhos sensíveis NÃO cobertos pelo .gitignore: " + ", ".join(not_ignored), "Ajustar .gitignore")
    remote_url = _git("remote", "get-url", "origin").strip()
    gitinfo = {"remote": re.sub(r"//[^@/]+@", "//", remote_url), "arquivos_sensiveis_versionados": leaked,
               "gitignore_ok": not not_ignored}

    # 5. código que acessa rede
    net = []
    for p in (PROJECT_ROOT / "cfo").rglob("*.py"):
        txt = p.read_text(encoding="utf-8")
        if re.search(r"\burllib\.request|\brequests\b|\bhttpx\b|http\.client|socket\.", txt):
            net.append(str(p.relative_to(PROJECT_ROOT)))
    # 6. regras de permissão do Claude Code
    cc = REPO_ROOT / ".claude" / "settings.json"
    deny = []
    if cc.exists():
        import json
        deny = json.loads(cc.read_text()).get("permissions", {}).get("deny", [])
    if not any("data" in d for d in deny):
        f("ALTO", "claude-code", "Claude Code sem regras que bloqueiem leitura direta de cfo-pessoal/data",
          "Adicionar permissions.deny em .claude/settings.json")
    sev_order = {"CRÍTICO": 0, "ALTO": 1, "MÉDIO": 2, "INFO": 3}
    findings.sort(key=lambda x: sev_order[x["severidade"]])
    return {"ambiente": env, "pastas": inventory, "chave": keyinfo, "servicos_configurados_por_env": services,
            "git": gitinfo, "modulos_com_acesso_a_rede": net, "claude_code_deny": deny, "achados": findings,
            "aprovado_para_dados_reais": not any(x["severidade"] in ("CRÍTICO", "ALTO") for x in findings)}
