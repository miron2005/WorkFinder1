"""
__init__.py для modules: экспорт ключевых классов и функций
Глобальные экземпляры для удобства (db, llm_processor)
"""

# Абсолютные импорты (чтобы избежать relative import ошибок)
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.database import DatabaseManager
from modules.llm_processor import YandexGPTProcessor
from modules.file_generator import generate_excel, generate_word

# Глобальные экземпляры
db = DatabaseManager()
llm_processor = YandexGPTProcessor()

__all__ = [
    'DatabaseManager',
    'YandexGPTProcessor',
    'generate_excel',
    'generate_word',
    'db',
    'llm_processor'
]

# Логирование
import logging
logger = logging.getLogger(__name__)
logger.info("✅ Пакет modules загружен")
