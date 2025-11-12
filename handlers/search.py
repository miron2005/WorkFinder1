"""
Обработчик поиска вакансий - ИСПРАВЛЕННЫЙ
"""

import os
import asyncio
import logging
from typing import Dict, Any
from aiogram import Router
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import State, StatesGroup

from modules import db, llm_processor, generate_excel, generate_word
from parsers.vacancy_aggregator import VacancyAggregator

router = Router()
logger = logging.getLogger(__name__)


class SearchStates(StatesGroup):
    waiting_for_description = State()


@router.message(Command("search"))
async def start_search(message: Message, state: FSMContext):
    """Начать поиск"""
    logger.info(f"🔍 /search из {message.from_user.id}")

    await state.set_state(SearchStates.waiting_for_description)

    await message.answer(
        "Опишите свой профиль:\n\n"
        "• Профессия и опыт работы\n"
        "• Ключевые навыки\n"
        "• Желаемая зарплата\n"
        "• Город или удаленно\n\n"
        "Например:\n"
        '"Я Python разработчик, 3 года, React, Docker, ищу удаленную работу от 200к"'
    )


@router.message(StateFilter(SearchStates.waiting_for_description))
async def process_description(message: Message, state: FSMContext):
    """Обработка профиля"""
    user_id = message.from_user.id
    text = message.text

    logger.info(f"📝 Профиль от {user_id}: {text[:60]}...")

    # Сохраняем
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, db.save_user_description, user_id, text)

    await message.answer("⏳ Анализирую профиль...")

    try:
        # YandexGPT парсинг
        profile: Dict[str, Any] = await llm_processor.parse_user_skills(text)
        logger.info(f"✓ Профиль: {profile.get('main_keyword')}")

        await loop.run_in_executor(None, db.save_user_profile, user_id, profile)

        # Чистые навыки
        clean_skills = [s for s in profile.get('skills', []) if s and s.lower() not in ('null', 'none', '')]

        # Показываем профиль
        profile_msg = f"""ВАШЕ РЕЗЮМЕ

Специалист: {profile.get('main_keyword')}
Уровень: {profile.get('level')}
Опыт: {profile.get('experience')}
Навыки: {', '.join(clean_skills) if clean_skills else 'Не указаны'}
Зарплата: {profile.get('budget_min', 0):,} - {profile.get('budget_max', 0):,} руб
Локация: {profile.get('location')}
Формат: {'Удаленно' if profile.get('remote') == 'Да' else 'Офис'}

⏳ Поиск вакансий..."""

        await message.answer(profile_msg)

        # Поиск
        aggregator = VacancyAggregator()
        vacancies = await aggregator.search_all(profile)
        logger.info(f"📊 Найдено: {len(vacancies)} вакансий")

        if not vacancies:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔍 Новый поиск", callback_data="search_start")],
                [InlineKeyboardButton(text="📋 Меню", callback_data="back_to_menu")],
            ])
            await message.answer("Вакансий не найдено", reply_markup=keyboard)
            await state.clear()
            return

        # Сохраняем
        await loop.run_in_executor(None, db.save_search_results, user_id, profile, vacancies)

        # Файлы
        excel_path = generate_excel(vacancies, profile)
        word_path = generate_word(vacancies, profile)

        # Результаты
        results_msg = f"""РЕЗУЛЬТАТЫ ПОИСКА

Найдено вакансий: {len(vacancies)}

ТОП-3 ПО РЕЛЕВАНТНОСТИ:
"""

        for i, v in enumerate(vacancies[:3], 1):
            relevance = v.get('relevance_score', 0)
            relevance_pct = int(relevance / 10)
            results_msg += f"""
{i}. {v.get('title', 'N/A')}
   Компания: {v.get('company', 'N/A')}
   Зарплата: {v.get('salary_min', 0):,} руб
   Релевантность: {relevance_pct}%
"""

        results_msg += "\nПолный список в Excel и Word"
        await message.answer(results_msg)

        # Отправляем файлы
        if excel_path and os.path.exists(excel_path):
            from aiogram.types import FSInputFile
            try:
                excel_file = FSInputFile(excel_path)
                await message.answer_document(excel_file, caption=f"Вакансии в Excel ({len(vacancies)} шт)")
                os.remove(excel_path)
            except Exception as e:
                logger.error(f"Excel: {e}")

        if word_path and os.path.exists(word_path):
            from aiogram.types import FSInputFile
            try:
                word_file = FSInputFile(word_path)
                await message.answer_document(word_file, caption=f"Отчет в Word ({len(vacancies)} шт)")
                os.remove(word_path)
            except Exception as e:
                logger.error(f"Word: {e}")

        # Меню
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔍 Новый поиск", callback_data="search_start")],
            [InlineKeyboardButton(text="📋 Меню", callback_data="back_to_menu")],
        ])
        await message.answer("Нужен еще поиск?", reply_markup=keyboard)
        await state.clear()

    except Exception as e:
        logger.error(f"❌ Ошибка: {e}", exc_info=True)
        await message.answer("Ошибка обработки")
        await state.clear()
