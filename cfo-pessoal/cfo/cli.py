"""CLI do CFO Pessoal. Saídas destinadas à IA passam pela anonimização (CFO_AI_SAFE_OUTPUT=1, padrão)."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

os.umask(0o077)  # tudo que o CFO criar nasce privado (700/600)

from .config import ensure_dirs, get_settings  # noqa: E402


def emit(obj, safe: bool = True) -> None:
    if safe and os.environ.get("CFO_AI_SAFE_OUTPUT", "1") == "1":
        from .security.anonymize import Anonymizer
        obj = Anonymizer().anonymize_obj(obj)
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


def cmd_init(a) -> None:
    from .security.crypto import generate_key, new_token, write_secret_file
    s = get_settings()
    ensure_dirs(s)
    keydir = Path(a.key_dir).expanduser()
    keydir.mkdir(parents=True, exist_ok=True)
    os.chmod(keydir, 0o700)
    kp = keydir / "master.key"
    if kp.exists():
        print(f"Chave já existe em {kp} (não foi alterada).")
    else:
        write_secret_file(kp, generate_key() + "\n")
        print(f"Chave mestra criada em {kp} (chmod 600). GUARDE UMA CÓPIA num gerenciador de senhas:"
              " sem ela os dados e backups NÃO podem ser recuperados.")
    tp = keydir / "dashboard.token"
    if not tp.exists():
        write_secret_file(tp, new_token() + "\n")
    if not s.env_path.exists():
        write_secret_file(s.env_path, "# Sem segredos aqui: apenas ponteiros e configuração\n"
                          f"CFO_MASTER_KEY_FILE={kp}\nCFO_DASHBOARD_TOKEN_FILE={tp}\nCFO_AI_SAFE_OUTPUT=1\n"
                          "CFO_INBOX_REMOVE_PLAINTEXT=0\n# CFO_OWNER_NAMES=Seu Nome Completo,Outro Nome\n")
        print(f"Configuração criada em {s.env_path} (chmod 600, fora do Git).")
    os.environ.setdefault("CFO_MASTER_KEY_FILE", str(kp))
    from .database.db import connect
    connect().close()
    print("Banco cifrado inicializado.")


def cmd_audit(a) -> None:
    from .security.audit import run_audit
    r = run_audit()
    if a.json:
        emit(r, safe=False)
        return
    print("AUDITORIA DE SEGURANÇA — CFO Pessoal\n")
    print("Ambiente:", r["ambiente"]["executando_em"])
    print("Origem da chave mestra:", r["chave"]["origem_da_chave"])
    print("Git remoto:", r["git"]["remote"], "| .gitignore cobre dados:", r["git"]["gitignore_ok"])
    print("Serviços externos configurados via env:", ", ".join(r["servicos_configurados_por_env"]) or "nenhum")
    print("Módulos com acesso à rede:", ", ".join(r["modulos_com_acesso_a_rede"]) or "nenhum")
    print("\nPastas:")
    for p in r["pastas"]:
        print(f"  {p['pasta']:<22} perm {p['permissao']}  arquivos {p['arquivos']}  em texto puro {p['texto_puro']}")
    print("\nAchados:")
    for x in r["achados"]:
        print(f"  [{x['severidade']}] {x['area']}: {x['achado']}" + (f"\n      -> {x['correcao']}" if x["correcao"] else ""))
    print("\nAPTO PARA DADOS REAIS:", "SIM" if r["aprovado_para_dados_reais"] else "NÃO")


def cmd_anon_test(a) -> None:
    from .security.anonymize import Anonymizer
    text = Path(a.arquivo).read_text(encoding="utf-8") if a.arquivo else a.texto
    an = Anonymizer()
    print(an.anonymize(text))
    print(f"\n-- {len(an.mapping)} dado(s) substituído(s); o mapa fica só na memória local --", file=sys.stderr)


def cmd_wipe_tmp(a) -> None:
    from .security.vault import wipe_tmp
    print(f"{wipe_tmp()} arquivo(s) temporário(s) apagado(s) com sobrescrita.")


def cmd_backup(a) -> None:
    from .security import backup
    pw = os.environ.get("CFO_BACKUP_PASSPHRASE")
    if a.acao == "criar":
        emit(backup.create(passphrase=pw), safe=False)
    elif a.acao == "listar":
        emit(backup.list_backups(), safe=False)
    elif a.acao == "verificar":
        emit(backup.verify(Path(a.arquivo), pw), safe=False)
    elif a.acao == "restaurar":
        emit(backup.restore(Path(a.arquivo), Path(a.destino), pw), safe=False)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="cfo", description="CFO Pessoal")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("init", help="cria chave mestra (fora do projeto) e banco cifrado")
    p.add_argument("--key-dir", default="~/.config/cfo-pessoal")
    p.set_defaults(fn=cmd_init)
    seg = sp.add_parser("seguranca", help="auditoria e ferramentas de privacidade").add_subparsers(dest="sub", required=True)
    p = seg.add_parser("auditoria"); p.add_argument("--json", action="store_true"); p.set_defaults(fn=cmd_audit)
    p = seg.add_parser("testar-anonimizacao"); p.add_argument("--arquivo"); p.add_argument("--texto", default="")
    p.set_defaults(fn=cmd_anon_test)
    p = seg.add_parser("limpar-tmp"); p.set_defaults(fn=cmd_wipe_tmp)
    p = sp.add_parser("backup", help="backups cifrados")
    p.add_argument("acao", choices=["criar", "listar", "verificar", "restaurar"])
    p.add_argument("arquivo", nargs="?"); p.add_argument("destino", nargs="?")
    p.set_defaults(fn=cmd_backup)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
