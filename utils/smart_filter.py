"""
Умная система фильтрации вакансий
Точное совпадение по специальности + мягкая фильтрация
"""

import logging
from typing import List, Dict, Any

from .it_specialties import ITSpecialties

logger = logging.getLogger(__name__)


class SmartFilter:
    """Фильтрует вакансии по специальности с высокой точностью"""

    @staticmethod
    def filter_vacancies(vacancies: List[Dict], profile: Dict) -> List[Dict]:
        """
        Основная функция фильтрации

        Args:
            vacancies: Список вакансий
            profile: Профиль пользователя (из YandexGPT)

        Returns:
            Отфильтрованные вакансии
        """

        main_keyword = profile.get('main_keyword', '').lower()
        search_query = profile.get('search_query', '').lower()

        # Определяем специальность
        specialty_match = ITSpecialties.find_specialty(main_keyword or search_query)

        if not specialty_match:
            logger.warning(f"⚠️ Специальность не определена для: '{main_keyword}'")
            # Fallback: ищем просто по основному ключевому слову
            return SmartFilter._generic_filter(vacancies, profile)

        specialty_id = specialty_match["id"]
        specialty_info = specialty_match["info"]

        logger.info(f"🎯 Определена специальность: {specialty_id} ({specialty_match['matches']} совпадений)")

        # Фильтруем вакансии по специальности
        filtered = []

        for vac in vacancies:
            if SmartFilter._matches_specialty(vac, specialty_info):
                # Проверяем дополнительные критерии
                if SmartFilter._matches_criteria(vac, profile):
                    filtered.append(vac)

        logger.info(f"✅ Фильтрация завершена: {len(filtered)} из {len(vacancies)} вакансий")

        return filtered

    @staticmethod
    def _matches_specialty(vac: Dict, specialty_info: Dict) -> bool:
        """
        Проверить, соответствует ли вакансия специальности

        Логика:
        1. Должны быть ключевые слова специальности
        2. НЕ должны быть исключаемые слова
        """

        title = (vac.get('title') or '').lower()
        description = (vac.get('description') or '').lower()
        full_text = title + " " + description

        # Ищем ключевые слова
        keywords_found = 0
        for keyword in specialty_info.get("keywords", []):
            if keyword.lower() in full_text:
                keywords_found += 1

        # Должно быть хотя бы одно ключевое слово
        if keywords_found == 0:
            logger.debug(f"🚫 Нет ключевых слов в: {title}")
            return False

        # Проверяем исключения
        for exclude_word in specialty_info.get("exclude", []):
            if exclude_word.lower() in full_text:
                logger.debug(f"🚫 Найдено исключаемое слово '{exclude_word}' в: {title}")
                return False

        logger.debug(f"✅ Вакансия подходит: {title}")
        return True

    @staticmethod
    def _matches_criteria(vac: Dict, profile: Dict) -> bool:
        """
        Проверить дополнительные критерии:
        - Зарплата
        - Локация
        - Удаленность
        - Тип работы
        """

        # Бюджет
        budget_min = profile.get('budget_min', 0)
        if budget_min and vac.get('salary_max', 0) > 0:
            if vac.get('salary_max', 0) < budget_min:
                logger.debug(f"❌ Зарплата меньше требуемой: {vac.get('salary_max')} < {budget_min}")
                return False

        # Локация
        location = (profile.get('location', '') or '').lower()
        if location and location != "не указан":
            vac_location = (vac.get('location', '') or '').lower()
            is_remote = vac.get('remote', False)

            if location == "удаленно":
                # Ищет удаленную работу
                if not is_remote and vac_location != "удаленно":
                    logger.debug(f"❌ Вакансия не удаленная: {vac.get('location')}")
                    return False
            else:
                # Ищет конкретный город
                if location not in vac_location and vac_location not in location:
                    if not is_remote:
                        logger.debug(f"❌ Город не совпадает: {location} vs {vac_location}")
                        return False

        # Тип работы (мягкая проверка)
        job_type = (profile.get('job_type', '') or '').lower()
        if job_type and job_type != "не указан":
            vac_job_type = (vac.get('job_type', '') or '').lower()
            # Если указан тип работы, проверяем (но не отбрасываем если не совпадает)
            if job_type not in vac_job_type and vac_job_type not in job_type:
                logger.debug(f"⚠️ Тип работы может не совпадать: {job_type} vs {vac_job_type}")

        return True

    @staticmethod
    def _generic_filter(vacancies: List[Dict], profile: Dict) -> List[Dict]:
        """
        Fallback фильтрация если специальность не определена
        Просто ищет по main_keyword в вакансиях
        """

        main_kw = (profile.get('main_keyword', '') or '').lower()
        skills = [s.lower() for s in profile.get('skills', [])]

        filtered = []

        for vac in vacancies:
            title = (vac.get('title') or '').lower()
            description = (vac.get('description') or '').lower()
            full_text = title + " " + description

            # Ищем main_keyword или хотя бы один навык
            if main_kw and main_kw in full_text:
                filtered.append(vac)
                continue

            for skill in skills:
                if skill in full_text:
                    filtered.append(vac)
                    break

        logger.info(f"🔄 Generic фильтрация: {len(filtered)} вакансий")
        return filtered
