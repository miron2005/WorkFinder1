"""
Конфигурация бота: токены, пути, параметры
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram
    BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    if not BOT_TOKEN:
        raise ValueError("❌ TELEGRAM_BOT_TOKEN не в .env")

    # YandexGPT (опционально)
    YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID", "")
    YANDEX_API_KEY = os.getenv("YANDEX_API_KEY", "")
    YANDEX_IAM_TOKEN = os.getenv("YANDEX_IAM_TOKEN", "")
    YANDEX_GPT_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"  # ← ДОБАВЛЕНО

    # Database
    DATABASE_PATH = os.getenv("DATABASE_PATH", "db.sqlite3")

    # Parser settings
    MAX_RESULTS_PER_SOURCE = int(os.getenv("MAX_RESULTS_PER_SOURCE", 10))
    MAX_TOTAL_RESULTS = int(os.getenv("MAX_TOTAL_RESULTS", 20))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # API URLs
    HH_API_URL = "https://hh.ru"
    KWORK_BASE_URL = "https://kwork.ru"
    FL_BASE_URL = "https://fl.ru"

    # File export
    EXPORT_DIR = os.getenv("EXPORT_DIR", "exports")
