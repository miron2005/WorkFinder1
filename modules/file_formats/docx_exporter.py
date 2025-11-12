"""
Экспорт вакансий в Word (DOCX) формат
"""

import logging
from typing import List, Dict
from datetime import datetime
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


class DOCXExporter:
    """Экспорт вакансий в Word"""

    @staticmethod
    def export(vacancies: List[Dict], profile: Dict = None) -> bytes:
        """
        Экспортировать вакансии в Word

        Args:
            vacancies: Список вакансий
            profile: Профиль пользователя

        Returns:
            Bytes Word файла
        """

        logger.info(f"📝 Экспортирую {len(vacancies)} вакансий в Word")

        doc = Document()

        # Заголовок
        title = doc.add_heading("Подборка вакансий", level=1)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Информация о поиске
        if profile:
            info_section = doc.add_heading("Критерии поиска", level=2)

            info_data = [
                ("Направление", profile.get("main_keyword", "")),
                ("Локация", profile.get("location", "")),
                ("Удаленно", "Да" if profile.get("remote") == "Да" else "Нет"),
                ("Зарплата", f"{profile.get('budget_min', 0)} - {profile.get('budget_max', 0)} RUB"),
                ("Навыки", ", ".join(profile.get("skills", []))),
                ("Опыт", profile.get("experience", "")),
                ("Найдено вакансий", str(len(vacancies))),
            ]

            table = doc.add_table(rows=len(info_data) + 1, cols=2)
            table.style = "Light Grid Accent 1"

            # Заголовки таблицы информации
            header_cells = table.rows[0].cells
            header_cells[0].text = "Параметр"
            header_cells[1].text = "Значение"

            for row_idx, (key, value) in enumerate(info_data, 1):
                cells = table.rows[row_idx].cells
                cells[0].text = key
                cells[1].text = str(value)

            doc.add_paragraph()  # Пустая строка

        # Вакансии
        doc.add_heading("Вакансии", level=2)

        for idx, vac in enumerate(vacancies, 1):
            # Заголовок вакансии
            vac_title = doc.add_heading(
                f"{idx}. {vac.get('title', 'Без названия')}",
                level=3
            )

            # Данные вакансии
            table = doc.add_table(rows=10, cols=2)
            table.style = "Light Grid Accent 1"

            data = [
                ("Компания", vac.get("employer", "")),
                ("Локация", vac.get("location", "")),
                ("Удаленно", "Да" if vac.get("remote") else "Нет"),
                ("Тип работы", vac.get("job_type", "")),
                ("Зарплата", f"{vac.get('salary_min', 0)} - {vac.get('salary_max', 0)} {vac.get('currency', 'RUB')}"),
                ("Требуемые навыки", ", ".join(vac.get("required_skills", []))),
                ("Уровень опыта", vac.get("experience_level", "")),
                ("Источник", vac.get("source", "")),
                ("Дата публикации", vac.get("published_date", "")),
                ("Описание", vac.get("description", "")[:200]),
            ]

            for row_idx, (key, value) in enumerate(data):
                cells = table.rows[row_idx].cells
                cells[0].text = key
                cells[1].text = str(value)

            # Ссылка
            link = vac.get("link", "")
            if link:
                paragraph = doc.add_paragraph()
                run = paragraph.add_run("Ссылка на вакансию")
                run.hyperlink = link
                run.font.color.rgb = RGBColor(0, 0, 255)
                run.font.underline = True

            doc.add_paragraph()  # Пустая строка между вакансиями

        # Футер
        doc.add_paragraph()
        footer_p = doc.add_paragraph()
        footer_p.add_run(f"Отчет сгенерирован: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
        footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Сохраняем в bytes
        from io import BytesIO
        output = BytesIO()
        doc.save(output)
        output.seek(0)

        logger.info(f"✅ Word экспорт готов ({len(output.getvalue())} байт)")

        return output.getvalue()

    @staticmethod
    def save_to_file(vacancies: List[Dict], filename: str = "vacancies.docx", profile: Dict = None) -> str:
        """
        Сохранить Word в файл

        Args:
            vacancies: Список вакансий
            filename: Имя файла
            profile: Профиль пользователя

        Returns:
            Путь к файлу
        """

        docx_bytes = DOCXExporter.export(vacancies, profile)

        with open(filename, "wb") as f:
            f.write(docx_bytes)

        logger.info(f"✅ Word сохранен: {filename}")

        return filename
