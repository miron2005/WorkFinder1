import logging
import sys
from config import Config

# Настройка логирования
logging.basicConfig(
    level=Config.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)


def get_logger(name: str) -> logging.Logger:
    """Получить логгер с именем модуля"""
    return logging.getLogger(name)
