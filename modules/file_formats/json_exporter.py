"""
Экспорт вакансий в JSON формат
"""

import json
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class JSONExporter:
    """Экспорт вакансий в JSON"""

    @staticmethod
    def export(vacancies: List[Dict], profile: Dict = None) -> str:
        """
        Экспортировать вакансии в JSON

        Args:
            vacancies: Список вакансий
            profile: Профиль пользователя (для метаданных)

        Returns:
            JSON строка
        """

        logger.info(f"📄 Экспортирую {len(vacancies)} вакансий в JSON")

        # Метаданные
        data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_count": len(vacancies),
                "profile": profile or {},
            },
            "vacancies": []
        }

        # Добавляем вакансии
        for idx, vac in enumerate(vacancies, 1):
            vacancy_data = {
                "id": idx,
                "title": vac.get("title", ""),
                "description": vac.get("description", ""),
                "employer": vac.get("employer", ""),
                "source": vac.get("source", ""),
                "link": vac.get("link", ""),
                "salary": {
                    "min": vac.get("salary_min", 0),
                    "max": vac.get("salary_max", 0),
                    "currency": vac.get("currency", "RUB")
                },
                "location": vac.get("location", ""),
                "remote": vac.get("remote", False),
                "job_type": vac.get("job_type", ""),
                "skills": vac.get("required_skills", []),
                "experience_level": vac.get("experience_level", ""),
                "published_date": vac.get("published_date", ""),
            }

            data["vacancies"].append(vacancy_data)

        # Красиво форматируем JSON
        json_str = json.dumps(data, ensure_ascii=False, indent=2)

        logger.info(f"✅ JSON экспорт готов ({len(json_str)} символов)")

        return json_str

    @staticmethod
    def save_to_file(vacancies: List[Dict], filename: str = "vacancies.json", profile: Dict = None) -> str:
        """
        Сохранить JSON в файл

        Args:
            vacancies: Список вакансий
            filename: Имя файла
            profile: Профиль пользователя

        Returns:
            Путь к файлу
        """

        json_data = JSONExporter.export(vacancies, profile)

        with open(filename, "w", encoding="utf-8") as f:
            f.write(json_data)

        logger.info(f"✅ JSON сохранен: {filename}")

        return filename
