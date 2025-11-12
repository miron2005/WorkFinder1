"""
Абстрактный парсер вакансий
Все конкретные парсеры наследуют от этого класса
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class Vacancy:
    """Единый формат вакансии из любого источника"""
    title: str  # Название вакансии
    description: str  # Описание
    employer: str  # Работодатель/заказчик
    source: str  # Источник (hh, kwork, fl, avito)
    link: str  # URL на источнике
    salary_min: Optional[int] = 0  # Мин. зарплата/бюджет
    salary_max: Optional[int] = 0  # Макс. зарплата/бюджет
    currency: str = "RUB"  # Валюта
    location: str = "Не указана"  # Локация
    remote: bool = False  # Удаленно?
    job_type: str = "Не указан"  # Тип (фриланс, постоянная и т.д.)
    required_skills: List[str] = None  # Требуемые навыки
    experience_level: str = "Не указан"  # Junior/Middle/Senior
    published_date: Optional[datetime] = None  # Дата публикации
    views_count: int = 0  # Количество просмотров (если есть)

    def __post_init__(self):
        if self.required_skills is None:
            self.required_skills = []

    def to_dict(self) -> Dict[str, Any]:
        """Преобразовать в словарь для JSON/CSV"""
        return {
            "title": self.title,
            "description": self.description[:200],  # Первые 200 символов
            "employer": self.employer,
            "source": self.source,
            "link": self.link,
            "salary_min": self.salary_min,
            "salary_max": self.salary_max,
            "currency": self.currency,
            "location": self.location,
            "remote": "Да" if self.remote else "Нет",
            "job_type": self.job_type,
            "required_skills": ", ".join(self.required_skills),
            "experience_level": self.experience_level,
            "published_date": self.published_date.isoformat() if self.published_date else "Неизвестно",
        }


class BaseParser(ABC):
    """Абстрактный класс для всех парсеров"""

    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"parser.{name}")

    @abstractmethod
    async def search(self, query: str, **filters) -> List[Vacancy]:
        """
        Поиск вакансий по запросу и фильтрам

        Args:
            query: Поисковый запрос (например, "Python разработчик")
            **filters: Дополнительные фильтры (location, salary_min и т.д.)

        Returns:
            Список найденных вакансий
        """
        pass

    def _normalize_salary(self, salary_str: str) -> tuple:
        """Извлечь мин и макс зарплату из строки"""
        import re
        if not salary_str:
            return (0, 0)

        numbers = re.findall(r'\d+', salary_str.replace(" ", "").replace(",", "").replace("к", "000"))

        if not numbers:
            return (0, 0)

        nums = [int(n) for n in numbers]
        return (min(nums), max(nums)) if nums else (0, 0)

    def _extract_skills(self, text: str) -> List[str]:
        """Извлечь навыки из текста"""
        skills_dict = {
            "python": "Python",
            "javascript": "JavaScript",
            "java": "Java",
            "c++": "C++",
            "c#": "C#",
            "golang": "Go",
            "rust": "Rust",
            "typescript": "TypeScript",
            "telegram": "Telegram Bot",
            "aiogram": "aiogram",
            "django": "Django",
            "flask": "Flask",
            "fastapi": "FastAPI",
            "react": "React",
            "vue": "Vue.js",
            "angular": "Angular",
            "node": "Node.js",
            "express": "Express.js",
            "docker": "Docker",
            "kubernetes": "Kubernetes",
            "sql": "SQL",
            "mysql": "MySQL",
            "postgres": "PostgreSQL",
            "mongodb": "MongoDB",
            "redis": "Redis",
            "aws": "AWS",
            "gcp": "GCP",
            "azure": "Azure",
            "git": "Git",
            "linux": "Linux",
            "html": "HTML",
            "css": "CSS",
        }

        text_lower = text.lower()
        found_skills = []

        for keyword, skill in skills_dict.items():
            if keyword in text_lower:
                found_skills.append(skill)

        return list(set(found_skills))  # Удаляем дубликаты

    def _determine_level(self, text: str) -> str:
        """Определить уровень опыта из текста"""
        text_lower = text.lower()

        if any(w in text_lower for w in ["senior", "старший", "lead", "архитектор"]):
            return "Senior"
        elif any(w in text_lower for w in ["middle", "средний", "опытный"]):
            return "Middle"
        elif any(w in text_lower for w in ["junior", "младший", "начинающий"]):
            return "Junior"

        return "Не указан"
