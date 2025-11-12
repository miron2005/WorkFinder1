import re
from typing import Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class Validator:
    """Валидация данных профиля и вакансий"""

    @staticmethod
    def is_valid_budget(budget: str) -> bool:
        """Проверить, что бюджет — число"""
        if not budget or budget.lower() == "не указан":
            return False
        return bool(re.match(r'^\d+$', budget.strip()))

    @staticmethod
    def is_valid_experience(exp: str) -> bool:
        """Проверить опыт (должен быть число лет)"""
        if not exp or exp.lower() == "не указан":
            return False
        return bool(re.match(r'^\d+(\.\d+)?$', exp.strip()))

    @staticmethod
    def extract_salary_range(salary_str: str) -> tuple:
        """Извлечь мин и макс зарплату из строки"""
        if not salary_str:
            return (0, float('inf'))

        numbers = re.findall(r'\d+', salary_str.replace(' ', '').replace(',', ''))

        if not numbers:
            return (0, float('inf'))

        nums = [int(n) for n in numbers]
        return (min(nums), max(nums))

    @staticmethod
    def normalize_location(location: str) -> str:
        """Нормализовать название города"""
        location = location.strip().lower()
        mapping = {
            "москва": "Москва",
            "мск": "Москва",
            "санкт-петербург": "СПб",
            "спб": "СПб",
            "питер": "СПб",
            "удалёнка": "Удаленно",
            "удаленно": "Удаленно",
            "удаленка": "Удаленно",
            "online": "Удаленно",
            "remote": "Удаленно",
        }
        return mapping.get(location, location.title())

    @staticmethod
    def validate_profile(profile: Dict[str, Any]) -> Dict[str, str]:
        """Валидировать весь профиль, вернуть ошибки"""
        errors = {}

        if not profile.get('main_keyword'):
            errors['main_keyword'] = "Основное направление поиска не указано"

        if profile.get('budget') and not Validator.is_valid_budget(profile['budget']):
            errors['budget'] = "Бюджет должен быть числом"

        if profile.get('experience') and not Validator.is_valid_experience(profile['experience']):
            errors['experience'] = "Опыт должен быть в годах (число)"

        return errors
