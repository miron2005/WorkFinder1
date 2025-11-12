"""
Парсер Kwork.ru: фриланс-заказы
"""

import asyncio
import logging
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from urllib.parse import urljoin, quote

from config import Config

logger = logging.getLogger(__name__)

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
}


class KworkParser:
    """Парсер заказов Kwork.ru"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(headers)
        self.base_url = "https://kwork.ru"

    async def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._search_sync, query, max_results)

    def _search_sync(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        vacancies = []
        try:
            search_url = f"{self.base_url}/search"
            params = {'q': query, 'category': 'all', 'sort': 'date'}

            response = self.session.get(search_url, params=params, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')
            order_blocks = soup.find_all('div', class_='kwork-card')[:max_results]

            for block in order_blocks:
                title = block.find('h3').text.strip() if block.find('h3') else "Заказ"
                price = block.find('span', class_='price').text if block.find('span', class_='price') else "от 500 руб."
                description = block.find('p').text.strip()[:200] if block.find('p') else ""
                url = urljoin(self.base_url, block.find('a')['href']) if block.find('a') else ""

                # Парсинг цены (простой)
                price_min = 500 if '500' in price else 0

                vacancy = {
                    'title': title,
                    'company': 'Kwork',
                    'salary_min': price_min,
                    'salary_max': 0,
                    'description': description,
                    'url': url,
                    'source': 'Kwork.ru',
                    'remote': True  # Фриланс — всегда удалённо
                }
                vacancies.append(vacancy)

            logger.info(f"✅ Kwork: Найдено {len(vacancies)} заказов")

        except Exception as e:
            logger.error(f"❌ Ошибка Kwork: {e}")

        return vacancies
