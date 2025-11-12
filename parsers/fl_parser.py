"""
Парсер FL.ru (скрапинг)
"""

import asyncio
import logging
from typing import List, Optional
from datetime import datetime

import aiohttp
from bs4 import BeautifulSoup

from .base_parser import BaseParser, Vacancy
from config import Config

logger = logging.getLogger(__name__)


class FLParser(BaseParser):
    """Парсер FL.ru"""

    def __init__(self):
        super().__init__("fl")
        self.base_url = Config.FL_BASE_URL
        self.timeout = aiohttp.ClientTimeout(total=Config.REQUEST_TIMEOUT)

    async def search(self, query: str, **filters) -> List[Vacancy]:
        """
        Поиск заказов на FL.ru
        """

        self.logger.info(f"🔍 Ищу на FL.ru: '{query}'")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        search_url = f"{self.base_url}/projects/?keyword={query}"

        try:
            vacancies = []
            async with aiohttp.ClientSession(timeout=self.timeout, headers=headers) as session:
                try:
                    async with session.get(search_url) as resp:

                        if resp.status == 429:
                            self.logger.warning("⚠️ Rate limit FL.ru")
                            await asyncio.sleep(2)
                            return []

                        if resp.status != 200:
                            self.logger.warning(f"⚠️ FL.ru вернул {resp.status}")
                            return []

                        html = await resp.text()
                        soup = BeautifulSoup(html, "lxml")

                        # Ищем строки таблицы заказов
                        project_rows = soup.find_all("div", class_="b-post-item")

                        for row in project_rows[:Config.MAX_RESULTS_PER_SOURCE]:
                            try:
                                vacancy = self._parse_order(row)
                                if vacancy:
                                    vacancies.append(vacancy)
                            except Exception as e:
                                self.logger.debug(f"⚠️ Ошибка парсинга заказа: {e}")
                                continue

                except asyncio.TimeoutError:
                    self.logger.warning("⏱ Timeout на FL.ru")
                    return []

            self.logger.info(f"✅ Найдено {len(vacancies)} заказов на FL.ru")
            return vacancies

        except Exception as e:
            self.logger.error(f"❌ Ошибка поиска на FL.ru: {e}")
            return []

    def _parse_order(self, element) -> Optional[Vacancy]:
        """Распарсить заказ из HTML"""

        try:
            # Название
            title_elem = element.find("a", class_="post-item-title")
            title = title_elem.text.strip() if title_elem else "Без названия"

            # Ссылка
            link = title_elem.get("href", "") if title_elem else ""
            if link and not link.startswith("http"):
                link = f"{self.base_url}{link}"

            # Описание
            desc_elem = element.find("div", class_="post-item-description")
            description = desc_elem.text.strip() if desc_elem else ""

            # Бюджет
            price_elem = element.find("span", class_="post-item-price")
            if not price_elem:
                price_elem = element.find("div", class_="cost")

            salary_min, salary_max = 0, 0
            if price_elem:
                price_text = price_elem.text
                salary_min, salary_max = self._normalize_salary(price_text)

            # FL.ru - тоже фриланс
            remote = True
            location = "Удаленно"

            # Заказчик
            employer_elem = element.find("span", class_="post-item-employer")
            employer = employer_elem.text.strip() if employer_elem else "Заказчик"

            # Навыки
            skills = self._extract_skills(title + " " + description)

            vacancy = Vacancy(
                title=title,
                description=description[:500],
                employer=employer,
                source="fl.ru",
                link=link,
                salary_min=salary_min,
                salary_max=salary_max,
                currency="RUB",
                location=location,
                remote=remote,
                job_type="Фриланс",
                required_skills=skills,
                experience_level=self._determine_level(description),
            )

            return vacancy

        except Exception as e:
            self.logger.debug(f"⚠️ Ошибка парсинга: {e}")
            return None
