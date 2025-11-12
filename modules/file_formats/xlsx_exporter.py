"""
Экспорт вакансий в Excel (XLSX) формат
"""

import logging
from typing import List, Dict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

logger = logging.getLogger(__name__)


class XLSXExporter:
    """Экспорт вакансий в Excel"""

    @staticmethod
    def export(vacancies: List[Dict], profile: Dict = None) -> bytes:
        """
        Экспортировать вакансии в Excel

        Args:
            vacancies: Список вакансий
            profile: Профиль пользователя

        Returns:
            Bytes Excel файла
        """

        logger.info(f"📊 Экспортирую {len(vacancies)} вакансий в Excel")

        wb = Workbook()
        ws = wb.active
        ws.title = "Вакансии"

        # Стили
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin")
        )

        # Заголовки
        headers = [
            "№",
            "Должность",
            "Компания",
            "Описание",
            "Зарплата (мин)",
            "Зарплата (макс)",
            "Валюта",
            "Локация",
            "Удаленно",
            "Тип работы",
            "Навыки",
            "Опыт",
            "Источник",
            "Ссылка",
            "Дата"
        ]

        # Пишем заголовки
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border

        # Пишем данные
        for row_idx, vac in enumerate(vacancies, 2):
            ws.cell(row=row_idx, column=1).value = row_idx - 1
            ws.cell(row=row_idx, column=2).value = vac.get("title", "")
            ws.cell(row=row_idx, column=3).value = vac.get("employer", "")
            ws.cell(row=row_idx, column=4).value = vac.get("description", "")[:100]
            ws.cell(row=row_idx, column=5).value = vac.get("salary_min", 0)
            ws.cell(row=row_idx, column=6).value = vac.get("salary_max", 0)
            ws.cell(row=row_idx, column=7).value = vac.get("currency", "RUB")
            ws.cell(row=row_idx, column=8).value = vac.get("location", "")
            ws.cell(row=row_idx, column=9).value = "Да" if vac.get("remote") else "Нет"
            ws.cell(row=row_idx, column=10).value = vac.get("job_type", "")
            ws.cell(row=row_idx, column=11).value = ", ".join(vac.get("required_skills", []))
            ws.cell(row=row_idx, column=12).value = vac.get("experience_level", "")
            ws.cell(row=row_idx, column=13).value = vac.get("source", "")
            ws.cell(row=row_idx, column=14).value = vac.get("link", "")
            ws.cell(row=row_idx, column=15).value = vac.get("published_date", "")

            # Применяем стили к данным
            for col in range(1, len(headers) + 1):
                cell = ws.cell(row=row_idx, column=col)
                cell.border = border
                cell.alignment = Alignment(vertical="center", wrap_text=True)

        # Устанавливаем ширину колонок
        column_widths = [5, 25, 20, 30, 12, 12, 8, 20, 8, 15, 25, 12, 15, 30, 15]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width

        # Добавляем лист с информацией о поиске
        if profile:
            ws_info = wb.create_sheet("Информация")
            ws_info["A1"] = "Информация о поиске"
            ws_info["A1"].font = Font(bold=True, size=12)

            info_data = [
                ("Время генерации", datetime.now().isoformat()),
                ("Основное направление", profile.get("main_keyword", "")),
                ("Локация", profile.get("location", "")),
                ("Удаленно", "Да" if profile.get("remote") == "Да" else "Нет"),
                ("Зарплата (диапазон)", f"{profile.get('budget_min', 0)} - {profile.get('budget_max', 0)}"),
                ("Тип работы", profile.get("job_type", "")),
                ("Опыт", profile.get("experience", "")),
                ("Навыки", ", ".join(profile.get("skills", []))),
                ("Найдено вакансий", len(vacancies)),
            ]

            for row_idx, (key, value) in enumerate(info_data, 2):
                ws_info[f"A{row_idx}"] = key
                ws_info[f"B{row_idx}"] = value

            ws_info.column_dimensions["A"].width = 25
            ws_info.column_dimensions["B"].width = 50

        # Сохраняем в bytes
        from io import BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        logger.info(f"✅ Excel экспорт готов ({len(output.getvalue())} байт)")

        return output.getvalue()

    @staticmethod
    def save_to_file(vacancies: List[Dict], filename: str = "vacancies.xlsx", profile: Dict = None) -> str:
        """
        Сохранить Excel в файл

        Args:
            vacancies: Список вакансий
            filename: Имя файла
            profile: Профиль пользователя

        Returns:
            Путь к файлу
        """

        excel_bytes = XLSXExporter.export(vacancies, profile)

        with open(filename, "wb") as f:
            f.write(excel_bytes)

        logger.info(f"✅ Excel сохранен: {filename}")

        return filename
