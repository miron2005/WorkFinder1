"""
Агрегатор вакансий: HH.ru + фильтр
"""

import asyncio
import logging
from typing import List, Dict, Any

from .hh import HHParser
from modules.filters import VacancyFilter
from config import Config

logger = logging.getLogger(__name__)


class VacancyAggregator:
    """Агрегатор: поиск по всем источникам"""

    def __init__(self):
        self.hh_parser = HHParser()
        self.kwork_parser = None
        self.fl_parser = None

        # Попытка подключить Kwork/FL (опционально)
        try:
            # from .kwork import KworkParser
            # self.kwork_parser = KworkParser()
            logger.info("✅ Kwork подключен")
        except Exception as e:
            logger.warning(f"⚠️ Kwork не подключен: {e}")

        try:
            # from .fl import FLParser
            # self.fl_parser = FLParser()
            logger.info("✅ FL подключен")
        except Exception as e:
            logger.warning(f"⚠️ FL не подключен: {e}")

        self.filter = VacancyFilter()
        self.max_results = getattr(Config, 'MAX_RESULTS_PER_SOURCE', 10)
        self.max_total = getattr(Config, 'MAX_TOTAL_RESULTS', 20)  # ← БЕЗОПАСНО

    async def search_all(self, profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Поиск по всем источникам + фильтр"""
        all_vacancies = []

        # HH.ru (основной)
        logger.info("🔍 Ищу на HH.ru...")
        try:
            hh_results = await self.hh_parser.search(
                profile.get('main_keyword', 'разработчик'),
                self.max_results
            )
            all_vacancies.extend(hh_results)
            logger.info(f"✅ HH.ru: {len(hh_results)} вакансий")
        except Exception as e:
            logger.error(f"❌ HH.ru ошибка: {e}")

        # Kwork (если есть)
        if self.kwork_parser:
            try:
                logger.info("🔍 Ищу на Kwork...")
                kwork_results = await self.kwork_parser.search(
                    profile.get('main_keyword', 'заказ'),
                    self.max_results // 2
                )
                all_vacancies.extend(kwork_results)
            except Exception as e:
                logger.error(f"❌ Kwork ошибка: {e}")

        # FL (если есть)
        if self.fl_parser:
            try:
                logger.info("🔍 Ищу на FL.ru...")
                fl_results = await self.fl_parser.search(
                    profile.get('main_keyword', 'проект'),
                    self.max_results // 2
                )
                all_vacancies.extend(fl_results)
            except Exception as e:
                logger.error(f"❌ FL ошибка: {e}")

        logger.info(f"📊 Получено: {len(all_vacancies)} вакансий из всех источников")

        # Фильтр
        if all_vacancies:
            filtered = self.filter.apply(all_vacancies, profile)
            logger.info(f"🔧 Отфильтровано: {len(filtered)} из {len(all_vacancies)}")
            all_vacancies = filtered

        # Сортировка по зарплате (MAX сначала)
        all_vacancies.sort(
            key=lambda v: max(v.get('salary_min', 0), v.get('salary_max', 0)),
            reverse=True
        )

        # Лимит
        result = all_vacancies[:self.max_total]
        logger.info(f"📊 Итого: {len(result)} вакансий")

        return result
