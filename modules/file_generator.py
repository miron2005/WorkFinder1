"""
Генератор файлов: Excel и Word с результатами поиска вакансий
"""

import os
import logging
from datetime import datetime
from typing import List, Dict, Any

import openpyxl
from openpyxl.styles import Font, PatternFill
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from config import Config

logger = logging.getLogger(__name__)


def generate_excel(vacancies: List[Dict[str, Any]], profile: Dict[str, Any]) -> str:
    """
    Генерирует Excel файл с вакансиями и профилем
    """

    if not vacancies:
        logger.warning("⚠️ Нет вакансий для Excel")
        return ""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"vacancies_{timestamp}.xlsx"
    filepath = os.path.join(os.getcwd(), filename)

    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Вакансии"

        # Заголовок профиля
        ws.append(["📋 Ваш профиль"])
        ws.append([f"Профессия: {profile.get('main_keyword', 'Не указана')}"])
        ws.append([f"Навыки: {', '.join(profile.get('skills', []))}"])
        ws.append([f"Опыт: {profile.get('experience', 'Не указан')}"])
        ws.append([f"Бюджет: {profile.get('budget_min', 0)} - {profile.get('budget_max', 0)} руб."])
        ws.append([f"Локация: {profile.get('location', 'Не указана')}"])
        ws.append([])

        # Заголовки таблицы вакансий
        headers = ["Название", "Компания", "Зарплата (мин)", "Зарплата (макс)", "Источник", "Ссылка", "Релевант %",
                   "Описание"]
        ws.append(headers)

        # Стили: жирный шрифт для заголовков
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=10, column=col)
            cell.font = header_font
            cell.fill = header_fill

        # Заполняем вакансии
        max_results = len(vacancies)  # ← ИСПРАВЛЕНО: берем количество вакансий
        for i, vacancy in enumerate(vacancies[:max_results]):
            relevance = vacancy.get('relevance_score', 0)
            ws.append([
                vacancy.get("title", ""),
                vacancy.get("company", ""),
                vacancy.get("salary_min", ""),
                vacancy.get("salary_max", ""),
                vacancy.get("source", ""),
                vacancy.get("url", ""),
                f"{int(relevance / 10)}%" if relevance > 0 else "N/A",
                vacancy.get("description", "")[:100]
            ])

        # Автоподгонка ширины колонок
        for column in ws.columns:
            max_length = 0
            column_letter = openpyxl.utils.get_column_letter(column[0].column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # Сохраняем
        wb.save(filepath)
        logger.info(f"✅ Excel сохранен: {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"❌ Ошибка генерации Excel: {e}")
        return ""


def generate_word(vacancies: List[Dict[str, Any]], profile: Dict[str, Any]) -> str:
    """
    Генерирует Word файл с вакансиями и профилем
    Возвращает путь к файлу
    """

    if not vacancies:
        logger.warning("⚠️ Нет вакансий для Word")
        return ""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"vacancies_{timestamp}.docx"
    filepath = os.path.join(os.getcwd(), filename)

    try:
        # Создаем документ
        doc = Document()

        # Заголовок
        title = doc.add_heading("Результаты поиска вакансий", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Профиль
        doc.add_heading("Ваш профиль", level=1)
        doc.add_paragraph(f"Профессия: {profile.get('main_keyword', 'Не указана')}")
        doc.add_paragraph(f"Навыки: {', '.join(profile.get('skills', []))}")
        doc.add_paragraph(f"Опыт: {profile.get('experience', 'Не указан')} лет")
        doc.add_paragraph(f"Бюджет: {profile.get('budget_min', 0)} - {profile.get('budget_max', 0)} руб.")
        doc.add_paragraph(f"Локация: {profile.get('location', 'Не указана')}")
        doc.add_paragraph("")  # Пустой абзац

        # Вакансии
        doc.add_heading("Найденные вакансии", level=1)

        for i, vacancy in enumerate(vacancies[:10], start=1):  # Топ-10
            heading = doc.add_heading(f"{i}. {vacancy.get('title', '')}", level=2)

            p = doc.add_paragraph()
            p.add_run("Компания: ").bold = True
            p.add_run(vacancy.get("company", "Не указана"))

            p = doc.add_paragraph()
            p.add_run("Зарплата: ").bold = True
            salary = f"{vacancy.get('salary_min', 0)} - {vacancy.get('salary_max', 0)} руб."
            p.add_run(salary)

            p = doc.add_paragraph()
            p.add_run("Источник: ").bold = True
            p.add_run(vacancy.get("source", ""))

            p = doc.add_paragraph()
            p.add_run("Ссылка: ").bold = True
            run = p.add_run(vacancy.get("url", ""))
            run.underline = True  # Подчеркивание для ссылки

            p = doc.add_paragraph()
            p.add_run("Описание: ").bold = True
            p.add_run(vacancy.get("description", "")[:200])

            doc.add_paragraph("")  # Разделитель

        # Итог
        doc.add_heading("Итог", level=1)
        doc.add_paragraph(f"Всего найдено: {len(vacancies)} вакансий")
        doc.add_paragraph("Удачи в поиске! 🚀")

        # Сохраняем
        doc.save(filepath)
        logger.info(f"✅ Word сохранен: {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"❌ Ошибка генерации Word: {e}")
        return ""
