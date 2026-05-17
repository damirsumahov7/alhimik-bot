import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")


BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()

_db_file = Path(__file__).resolve().parent / "alhimik.db"
DB_URL = os.environ.get("DATABASE_URL", f"sqlite+aiosqlite:///{_db_file}")

LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()


class _Settings:
    bot_token = BOT_TOKEN
    db_url = DB_URL
    log_level = LOG_LEVEL


settings = _Settings()
