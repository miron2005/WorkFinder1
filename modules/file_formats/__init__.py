"""
__init__.py для modules: экспорт ключевых классов и функций
"""

# Импорты из подмодулей
from .database import DatabaseManager  # ← ИСПРАВЛЕНИЕ: DatabaseManager вместо Database
from .llm_processor import YandexGPTProcessor
from .file_generator import generate_excel, generate_word

# Глобальные экземпляры (опционально, для удобства)
db = DatabaseManager()
llm_processor = YandexGPTProcessor()

# Другие импорты, если нужны (из вашего оригинального кода)
# from .filters import VacancyFilter  # Если используете

__all__ = [
    'DatabaseManager',
    'YandexGPTProcessor',
    'generate_excel',
    'generate_word',
    'db',
    'llm_processor'
]

# Логирование при импорте пакета
import logging
logger = logging.getLogger(__name__)
logger.info("✅ Пакет modules загружен")
