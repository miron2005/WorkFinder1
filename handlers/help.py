"""
Дополнительные команды
"""

import logging
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("history"))
async def cmd_history(message: Message):
    """История поисков"""
    await message.answer("📈 История поисков (пока пуста, начните с /search).")
