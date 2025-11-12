"""
Фильтр вакансий по профилю пользователя
"""

import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class VacancyFilter:
    """Фильтрация вакансий по бюджету, удаленке и навыкам"""

    def apply(self, vacancies: List[Dict[str, Any]], min_salary: int = 0, max_salary: int = 0,
              remote_only: bool = False, skills: List[str] = None, level: str = "") -> List[Dict[str, Any]]:
        """
        Применить фильтры
        """
        filtered = []

        for vacancy in vacancies:
            # Фильтр по бюджету
            salary_min = vacancy.get("salary_min", 0)
            salary_max = vacancy.get("salary_max", 0)
            if min_salary > 0 and salary_min < min_salary:
                continue
            if max_salary > 0 and salary_max > max_salary:
                continue

            # Фильтр по удаленке
            if remote_only and "удален" not in vacancy.get("description", "").lower():
                continue

            # Фильтр по навыкам (простой: проверка в описании)
            if skills:
                desc_lower = vacancy.get("description", "").lower()
                if not any(skill.lower() in desc_lower for skill in skills):
                    continue

            # Фильтр по уровню (если указано)
            if level != "" and level.lower() not in vacancy.get("title", "").lower():
                continue

            filtered.append(vacancy)

        logger.info(f"🔍 Отфильтровано: {len(filtered)} из {len(vacancies)}")
        return filtered
