"""Caminhos e configuração. Segredos vêm de variáveis de ambiente ou de cfo-pessoal/.env (fora do Git)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Carrega KEY=VALUE de um .env sem sobrescrever variáveis já definidas."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    db_path: Path
    inbox: Path
    processed: Path
    reports: Path
    backups: Path
    env_path: Path
    # Parâmetros de análise (podem ser ajustados no .env)
    stale_days: int = 35                 # dado sem atualização há mais que isso = "desatualizado"
    alert_due_days: int = 5              # alertar vencimentos nos próximos N dias
    max_upload_mb: int = 25


def get_settings() -> Settings:
    env_path = Path(os.environ.get("CFO_ENV_FILE", PROJECT_ROOT / ".env"))
    _load_dotenv(env_path)
    data = Path(os.environ.get("CFO_DATA_DIR", PROJECT_ROOT / "data"))
    return Settings(
        data_dir=data,
        db_path=Path(os.environ.get("CFO_DB_PATH", data / "db" / "cfo.sqlite3")),
        inbox=data / "inbox",
        processed=data / "processed",
        reports=data / "reports",
        backups=data / "backups",
        env_path=env_path,
        stale_days=int(os.environ.get("CFO_STALE_DAYS", 35)),
        alert_due_days=int(os.environ.get("CFO_ALERT_DUE_DAYS", 5)),
        max_upload_mb=int(os.environ.get("CFO_MAX_UPLOAD_MB", 25)),
    )


def ensure_dirs(s: Settings) -> None:
    for p in (s.data_dir, s.db_path.parent, s.inbox, s.processed, s.reports, s.backups):
        p.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(p, 0o700)
        except OSError:
            pass
