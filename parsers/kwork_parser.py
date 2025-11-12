"""
Парсер Kwork.ru (скрапинг + Selenium)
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


class KworkParser(BaseParser):
    """Парсер Kwork.ru"""

    def __init__(self):
        super().__init__("kwork")
        self.base_url = Config.KWORK_BASE_URL
        self.timeout = aiohttp.ClientTimeout(total=Config.REQUEST_TIMEOUT)

    async def search(self, query: str, **filters) -> List[Vacancy]:
        """
        Поиск проектов на Kwork.ru

        Kwork имеет все проекты в одном месте, фильтруем по ключевым словам
        """

        self.logger.info(f"🔍 Ищу на Kwork.ru: '{query}'")

        # Kwork требует User-Agent и cookies для работы
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        # Поиск на Kwork идет через URL с параметрами
        search_url = f"{self.base_url}/projects?q={query}"

        try:
            vacancies = []
            async with aiohttp.ClientSession(timeout=self.timeout, headers=headers) as session:
                try:
                    async with session.get(search_url) as resp:

                        if resp.status == 429:
                            self.logger.warning("⚠️ Rate limit Kwork.ru")
                            await asyncio.sleep(2)
                            return []

                        if resp.status != 200:
                            self.logger.warning(f"⚠️ Kwork.ru вернул {resp.status}")
                            return []

                        html = await resp.text()
                        soup = BeautifulSoup(html, "lxml")

                        # Ищем контейнеры проектов
                        project_items = soup.find_all("div", class_="project-card")

                        if not project_items:
                            # Альтернативный селектор
                            project_items = soup.find_all("div", {"data-qa": "project-card"})

                        for item in project_items[:Config.MAX_RESULTS_PER_SOURCE]:
                            try:
                                vacancy = self._parse_project(item)
                                if vacancy:
                                    vacancies.append(vacancy)
                            except Exception as e:
                                self.logger.debug(f"⚠️ Ошибка парсинга проекта: {e}")
                                continue

                except asyncio.TimeoutError:
                    self.logger.warning("⏱ Timeout на Kwork.ru")
                    return []

            self.logger.info(f"✅ Найдено {len(vacancies)} проектов на Kwork.ru")
            return vacancies

        except Exception as e:
            self.logger.error(f"❌ Ошибка поиска на Kwork.ru: {e}")
            return []

    def _parse_project(self, element) -> Optional[Vacancy]:
        """Распарсить проект из HTML"""

        try:
            # Название проекта
            title_elem = element.find("a", class_="project-title")
            if not title_elem:
                title_elem = element.find("span", class_="title")

            title = title_elem.text.strip() if title_elem else "Без названия"

            # Ссылка
            link_elem = element.find("a")
            link = link_elem.get("href", "") if link_elem else ""
            if link and not link.startswith("http"):
                link = f"{self.base_url}{link}"

            # Описание (обычно в div с классом description)
            desc_elem = element.find("div", class_="description")
            description = desc_elem.text.strip() if desc_elem else ""

            # Бюджет
            price_elem = element.find("span", class_="price")
            if not price_elem:
                price_elem = element.find("div", {"data-qa": "price"})

            salary_min, salary_max = 0, 0
            if price_elem:
                price_text = price_elem.text
                salary_min, salary_max = self._normalize_salary(price_text)

            # На Kwork все удаленно по умолчанию
            remote = True
            location = "Удаленно"

            # Заказчик (может быть не виден)
            customer_elem = element.find("span", class_="customer")
            employer = customer_elem.text.strip() if customer_elem else "Заказчик"

            # Навыки из описания
            skills = self._extract_skills(title + " " + description)

            vacancy = Vacancy(
                title=title,
                description=description[:500],
                employer=employer,
                source="kwork.ru",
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
