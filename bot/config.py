import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")

# База Telegram API. Нужна только если api.telegram.org недоступен
# из локальной сети (например, без VPN) — тогда задаётся reverse-proxy,
# например Cloudflare Worker: https://tg-proxy.<user>.workers.dev
TELEGRAM_API_BASE = os.getenv("TELEGRAM_API_BASE")
