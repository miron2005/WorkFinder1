"""
Инициализация handlers - ПРАВИЛЬНЫЙ ПОРЯДОК
"""

from .start import router as start_router
from .search import router as search_router
from .callbacks import router as callbacks_router

def setup_handlers(dp):
    """Подключить все обработчики"""
    # 1. Start команды ПЕРВЫМИ
    dp.include_router(start_router)
    # 2. Search (FSM состояния)
    dp.include_router(search_router)
    # 3. Callbacks ПОСЛЕДНИМИ
    dp.include_router(callbacks_router)
