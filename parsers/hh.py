"""
Парсер HH.ru - РАБОЧАЯ ВЕРСИЯ С REFERER
"""

import asyncio
import logging
import requests
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://hh.ru/',
    'Accept': 'application/json',
    'Accept-Language': 'ru-RU,ru;q=0.9',
}


class HHParser:
    """Парсер HH.ru - РАБОТАЮЩАЯ ВЕРСИЯ"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.base_url = "https://api.hh.ru"

    async def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._search_sync, query, max_results)

    def _search_sync(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        vacancies = []
        try:
            url = f"{self.base_url}/vacancies"

            params = {
                'text': query,
                'area': 113,
                'per_page': min(max_results, 100),
                'page': 0,
            }

            logger.debug(f"🔍 HH.ru: {query}")
            response = self.session.get(url, params=params, timeout=15)

            if response.status_code == 400:
                # Пробуем без area
                params.pop('area', None)
                response = self.session.get(url, params=params, timeout=15)

            response.raise_for_status()
            data = response.json()
            items = data.get('items', [])

            for item in items[:max_results]:
                try:
                    title = item.get('name', '')
                    if not title:
                        continue

                    company = item.get('employer', {}).get('name', 'HH.ru')
                    url_vac = item.get('alternate_url', '')

                    salary = item.get('salary', {})
                    salary_min = salary.get('from') if salary else 0
                    salary_max = salary.get('to') if salary else 0

                    snippet = item.get('snippet', {})
                    requirement = snippet.get('requirement', '')[:150] if snippet else ''

                    schedule = item.get('schedule', {}).get('name', '').lower() if item.get('schedule') else ''
                    is_remote = 'удален' in schedule or 'remote' in schedule

                    vacancy = {
                        'title': title,
                        'company': company,
                        'salary_min': salary_min or 0,
                        'salary_max': salary_max or 0,
                        'description': requirement,
                        'url': url_vac,
                        'source': 'HH.ru',
                        'remote': is_remote,
                        'skills': []
                    }

                    vacancies.append(vacancy)
                except:
                    continue

            if vacancies:
                logger.info(f"✅ HH.ru: {len(vacancies)} вакансий")
            else:
                logger.warning(f"⚠️ HH.ru: нет результатов для '{query}'")

        except Exception as e:
            logger.error(f"❌ HH.ru: {e}")

        return vacancies
