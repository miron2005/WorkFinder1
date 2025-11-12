"""
Фильтр вакансий - ЖЁСТКИЙ по опыту (junior НЕ видит вакансии с требованием опыта)
"""

import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class VacancyFilter:
    """Фильтр вакансий"""

    @staticmethod
    def extract_required_experience(text: str) -> int:
        """Извлечь требуемый опыт из текста"""
        if not text:
            return 0

        text_lower = text.lower()

        # Ищем ЛЮБЫЕ числовые требования опыта
        patterns = [
            r'(\d+)\s*[-–]\s*(\d+)\s*(?:лет|года|год)',  # 1-2 года, 3-6 лет
            r'от\s+(\d+)\s*(?:лет|года|год)',  # от 3 лет
            r'(\d+)\s*\+\s*(?:лет|года|год)',  # 3+ лет
            r'минимум\s+(\d+)\s*(?:лет|года|год)',
            r'требуется\s+(\d+)\s*(?:лет|года|год)',
            r'не менее\s+(\d+)\s*(?:лет|года|год)',
            r'experience\s*:?\s*(\d+)',  # English: experience: 3
        ]

        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                # Для диапазона (1-2 года) берём МИНИМУМ (1)
                # Для "от 3" берём 3
                num = int(match.group(1))
                return num

        return 0

    def apply(self, vacancies: List[Dict[str, Any]], profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Фильтр - ЖЁСТКИЙ"""

        if not vacancies:
            return []

        profile_skills = set([s.lower() for s in profile.get('skills', [])])
        budget_min = profile.get('budget_min', 0)
        user_location = str(profile.get('location', '')).lower()

        # Парсим опыт
        exp_str = str(profile.get('experience', '0')).lower().replace(',', '.')
        try:
            user_experience = float(exp_str.split()[0])
        except:
            user_experience = 0

        is_remote = 'удален' in user_location or 'remote' in user_location

        scored = []
        skipped = 0

        for vacancy in vacancies:
            if not vacancy.get('title'):
                continue

            title_lower = vacancy.get('title', '').lower()
            desc_lower = vacancy.get('description', '').lower()
            full_text = title_lower + ' ' + desc_lower

            # ===== ФИЛЬТР ПО ЛОКАЦИИ =====
            vac_location = str(vacancy.get('location', '')).lower()
            vac_remote = vacancy.get('remote', False)

            if is_remote and not vac_remote:
                skipped += 1
                continue

            if not is_remote and user_location not in ('не указан', ''):
                if not vac_location or (user_location not in vac_location and vac_location not in user_location):
                    if not vac_remote:
                        skipped += 1
                        continue

            # ===== ФИЛЬТР ПО ОПЫТУ (ГЛАВНЫЙ) =====
            required_exp = self.extract_required_experience(full_text)

            # JUNIOR (0-1 год):
            if user_experience < 1:
                # ❌ Пропускаем ВСЕ вакансии, требующие хоть сколько-то опыта (1+)
                if required_exp >= 1:
                    skipped += 1
                    logger.debug(f"Пропущена junior: требует {required_exp} лет - {title_lower[:50]}")
                    continue

                # ❌ Пропускаем если в названии/описании есть middle/senior слова
                if any(word in full_text for word in ['middle', 'senior', 'lead', 'старший', 'главный', 'senior dev', 'опытный']):
                    skipped += 1
                    continue

            # MIDDLE (1-3 года):
            elif user_experience < 3:
                # ❌ Пропускаем если требует 4+ года
                if required_exp >= 4:
                    skipped += 1
                    continue

                # ❌ Пропускаем если senior/lead
                if any(word in full_text for word in ['senior', 'lead', 'главный', '5+ лет', '5+ years']):
                    skipped += 1
                    continue

            # ===== ОЦЕНКА РЕЛЕВАНТНОСТИ =====
            score = 10

            # Навыки
            matches = sum(1 for skill in profile_skills if skill in full_text)
            score += matches * 30

            # Зарплата
            vac_salary_min = vacancy.get('salary_min', 0)
            vac_salary_max = vacancy.get('salary_max', 0)

            if vac_salary_min > 0 and budget_min > 0:
                if vac_salary_min >= budget_min:
                    score += 50
                elif vac_salary_max > 0 and vac_salary_max >= budget_min:
                    score += 25

            # Удалёнка
            if is_remote and vac_remote:
                score += 20

            vacancy['relevance_score'] = score
            scored.append(vacancy)

        # Сортируем
        scored.sort(key=lambda v: v['relevance_score'], reverse=True)

        # Фильтруем по баллу
        min_score = 30
        filtered = [v for v in scored if v['relevance_score'] >= min_score]

        if not filtered:
            filtered = scored[:5]

        logger.info(f"🔧 Фильтр: {len(filtered)} из {len(vacancies)} (опыт: {user_experience:.1f} лет, пропущено: {skipped})")

        return filtered[:20]
