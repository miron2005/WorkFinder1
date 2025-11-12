"""
Callback кнопки - с навигацией "Назад"
"""

import logging
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

router = Router()
logger = logging.getLogger(__name__)


def main_menu_keyboard():
    """Главное меню"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Поиск вакансий", callback_data="search_start")],
        [InlineKeyboardButton(text="📚 Информация", callback_data="how_it_works")],
        [InlineKeyboardButton(text="📖 Справка", callback_data="help_menu")],
    ])


def back_menu_keyboard():
    """Кнопка назад"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="← Назад в меню", callback_data="back_to_menu")],
    ])


@router.callback_query(F.data == "search_start")
async def callback_search(callback: CallbackQuery, state: FSMContext):
    """Начать поиск через кнопку"""
    await callback.answer()

    from .search import SearchStates
    await state.set_state(SearchStates.waiting_for_description)

    await callback.message.edit_text(
        "Опишите свой профиль:\n\n"
        "• Профессия и опыт работы\n"
        "• Ключевые навыки\n"
        "• Желаемая зарплата\n"
        "• Город или удаленно\n\n"
        "Например:\n"
        '"Я Python разработчик, 3 года, React, Docker, ищу удаленную работу от 200к"'
    )


@router.callback_query(F.data == "how_it_works")
async def callback_how(callback: CallbackQuery):
    """Как работает"""
    await callback.answer()

    keyboard = back_menu_keyboard()

    await callback.message.edit_text(
        "КАК ЭТО РАБОТАЕТ\n\n"
        "1. Вы описываете свой профиль\n"
        "2. YandexGPT анализирует информацию\n"
        "3. Бот ищет вакансии на HH.ru\n"
        "4. Фильтрует по локации, навыкам, зарплате\n"
        "5. Сортирует по релевантности\n"
        "6. Экспортирует в Excel и Word\n\n"
        "Время обработки: 3-5 секунд\n\n",
        reply_markup=keyboard
    )


@router.callback_query(F.data == "help_menu")
async def callback_help(callback: CallbackQuery):
    """Справка"""
    await callback.answer()

    keyboard = back_menu_keyboard()

    await callback.message.edit_text(
        "СПРАВКА\n\n"
        "Укажите при описании профиля:\n\n"
        "Профессия: Python разработчик\n"
        "Опыт: 2-5 лет\n"
        "Навыки: Python, Django, PostgreSQL\n"
        "Зарплата: от 150к до 250к\n"
        "Локация: Москва / Удаленно\n\n"
        "Команды:\n"
        "/start - главное меню\n"
        "/search - новый поиск\n"
        "/help - справка",
        reply_markup=keyboard
    )


@router.callback_query(F.data == "support")
async def callback_support(callback: CallbackQuery):
    """Поддержка"""
    await callback.answer()

    keyboard = back_menu_keyboard()

    await callback.message.edit_text(
        "ПОДДЕРЖКА\n\n"
        "Возникла проблема?\n"
        "Напишите в чате или используйте /help\n\n"
        "Бот поддерживает:\n"
        "• Python, JavaScript, Java разработчиков\n"
        "• Frontend, Backend, Fullstack специалистов\n"
        "• DevOps, QA, маркетологов\n"
        "• Другие направления",
        reply_markup=keyboard
    )


@router.callback_query(F.data == "back_to_menu")
async def callback_back(callback: CallbackQuery):
    """Вернуться в главное меню"""
    await callback.answer()

    await callback.message.edit_text(
        "Выберите действие:",
        reply_markup=main_menu_keyboard()
    )


@router.callback_query(F.data == "main_menu")
async def callback_main_menu(callback: CallbackQuery):
    """Главное меню"""
    await callback.answer()

    await callback.message.edit_text(
        "Главное меню\n\nВыберите действие:",
        reply_markup=main_menu_keyboard()
    )
