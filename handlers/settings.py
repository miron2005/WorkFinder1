"""
Обработчики настроек (опционально)
"""

import logging
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("settings"))
async def show_settings(message: Message):
    """Показать текущие настройки"""
    await message.answer(
        "⚙️ Настройки:\n"
        "/search - Начать поиск вакансий\n"
        "/history - История поисков\n"
        "/help - Справка\n"
    )
