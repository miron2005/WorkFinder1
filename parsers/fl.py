"""
Парсер FL.ru: фриланс-проекты
"""

import asyncio
import logging
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from urllib.parse import urljoin, quote

logger = logging.getLogger(__name__)

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}


class FLParser:
    """Парсер FL.ru"""

    def __init__(self):
        self.base_url = "https://www.fl.ru"

    async def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._search_sync, query, max_results)

    def _search_sync(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        vacancies = []
        session = requests.Session()
        session.headers.update(headers)

        try:
            search_url = f"{self.base_url}/projects/"
            params = {'kind': 1, 'text': query}  # 1 = все проекты

            response = session.get(search_url, params=params, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')
            project_blocks = soup.find_all('div', class_='project-item')[:max_results]

            for block in project_blocks:
                title_elem = block.find('a', class_='project-name')
                title = title_elem.text.strip() if title_elem else "Проект"
                url = urljoin(self.base_url, title_elem['href']) if title_elem else ""

                budget_elem = block.find('span', class_='budget')
                budget = budget_elem.text.strip() if budget_elem else "Не указан"
                budget_min = int(budget.replace('от ', '').replace(' руб.', '')) if 'от' in budget else 0

                description = block.find('div', class_='project-desc').text.strip()[:200] if block.find('div',
                                                                                                        class_='project-desc') else ""

                vacancy = {
                    'title': title,
                    'company': 'FL.ru',
                    'salary_min': budget_min,
                    'salary_max': 0,
                    'description': description,
                    'url': url,
                    'source': 'FL.ru',
                    'remote': True
                }
                vacancies.append(vacancy)

            logger.info(f"✅ FL.ru: Найдено {len(vacancies)} проектов")

        except Exception as e:
            logger.error(f"❌ Ошибка FL: {e}")

        return vacancies
