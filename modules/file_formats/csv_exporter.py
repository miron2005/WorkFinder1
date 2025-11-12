"""
Экспорт вакансий в CSV формат
"""

import csv
import logging
from typing import List, Dict
from io import StringIO

logger = logging.getLogger(__name__)


class CSVExporter:
    """Экспорт вакансий в CSV"""

    @staticmethod
    def export(vacancies: List[Dict]) -> str:
        """
        Экспортировать вакансии в CSV

        Args:
            vacancies: Список вакансий

        Returns:
            CSV строка
        """

        logger.info(f"📄 Экспортирую {len(vacancies)} вакансий в CSV")

        output = StringIO()

        # Заголовки колонок
        fieldnames = [
            "№",
            "Должность",
            "Компания",
            "Описание",
            "Зарплата мин",
            "Зарплата макс",
            "Валюта",
            "Локация",
            "Удаленно?",
            "Тип работы",
            "Требуемые навыки",
            "Уровень опыта",
            "Источник",
            "Ссылка",
            "Дата публикации"
        ]

        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()

        # Пишем вакансии
        for idx, vac in enumerate(vacancies, 1):
            writer.writerow({
                "№": idx,
                "Должность": vac.get("title", ""),
                "Компания": vac.get("employer", ""),
                "Описание": vac.get("description", "")[:100],  # Первые 100 символов
                "Зарплата мин": vac.get("salary_min", 0),
                "Зарплата макс": vac.get("salary_max", 0),
                "Валюта": vac.get("currency", "RUB"),
                "Локация": vac.get("location", ""),
                "Удаленно?": "Да" if vac.get("remote") else "Нет",
                "Тип работы": vac.get("job_type", ""),
                "Требуемые навыки": ", ".join(vac.get("required_skills", [])),
                "Уровень опыта": vac.get("experience_level", ""),
                "Источник": vac.get("source", ""),
                "Ссылка": vac.get("link", ""),
                "Дата публикации": vac.get("published_date", ""),
            })

        csv_str = output.getvalue()
        logger.info(f"✅ CSV экспорт готов ({len(csv_str)} символов)")

        return csv_str

    @staticmethod
    def save_to_file(vacancies: List[Dict], filename: str = "vacancies.csv") -> str:
        """
        Сохранить CSV в файл

        Args:
            vacancies: Список вакансий
            filename: Имя файла

        Returns:
            Путь к файлу
        """

        csv_data = CSVExporter.export(vacancies)

        with open(filename, "w", encoding="utf-8-sig", newline="") as f:
            f.write(csv_data)

        logger.info(f"✅ CSV сохранен: {filename}")

        return filename
