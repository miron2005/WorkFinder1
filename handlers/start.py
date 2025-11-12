"""
Главное меню - с кнопками
"""

import logging
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Главное меню"""
    logger.info(f"👋 Новый пользователь: {message.from_user.id}")

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Поиск вакансий", callback_data="search_start")],
        [InlineKeyboardButton(text="📚 Информация", callback_data="how_it_works")],
        [InlineKeyboardButton(text="📖 Справка", callback_data="help_menu")],
    ])

    welcome_text = f"""Привет, {message.from_user.first_name or 'друже'}!

Я помогу найти идеальную работу за несколько секунд.

Просто опиши свой профиль:
• Профессия и опыт работы
• Ключевые навыки  
• Желаемая зарплата
• Локация (город или удаленно)

Пример: "Я Python разработчик, 3 года опыта, ищу удаленную работу от 150к"

Готовы? Нажмите кнопку ниже."""

    await message.answer(welcome_text, reply_markup=keyboard)


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Справка"""
    help_text = """СПРАВКА

Как использовать бот:
1. Нажмите "Поиск вакансий"
2. Опишите свой профиль
3. Получите список релевантных вакансий

Что нужно указать:
• Профессия/должность
• Опыт в годах
• Ключевые навыки (через запятую)
• Диапазон зарплаты (например: от 100к до 200к)
• Локация: город, удаленно или оба варианта

Боту требуется информация, чтобы точнее подобрать вакансии.

Команды:
/search - начать поиск
/menu - главное меню  
/help - справка"""

    await message.answer(help_text)


@router.message(Command("menu"))
async def cmd_menu(message: Message):
    """Меню"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Новый поиск", callback_data="search_start")],
        [InlineKeyboardButton(text="📚 Информация", callback_data="how_it_works")],
        [InlineKeyboardButton(text="📞 Помощь", callback_data="help_menu")],
    ])

    await message.answer("Выберите действие:", reply_markup=keyboard)
