import requests
import logging

logger = logging.getLogger(__name__)

class HHParser:
    def __init__(self):
        self.base_url = "https://api.hh.ru/vacancies"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }

    async def search(self, query: str, limit: int = 50) -> list:
        params = {
            "text": query,
            "per_page": min(limit, 100),
            "area": 113,  # Россия
            "only_with_salary": True,
            "remote": True  # Удаленно
        }

        try:
            response = requests.get(self.base_url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()

            vacancies = []
            for item in data.get("items", []):
                vacancy = {
                    "title": item.get("name", ""),
                    "company": item.get("employer", {}).get("name", ""),
                    "salary_min": item.get("salary", {}).get("from", 0),
                    "salary_max": item.get("salary", {}).get("to", 0),
                    "url": item.get("alternate_url", ""),
                    "description": item.get("snippet", {}).get("requirement", ""),
                    "source": "HH.ru"
                }
                vacancies.append(vacancy)

            logger.info(f"✅ Найдено {len(vacancies)} вакансий на HH.ru")
            return vacancies[:limit]

        except requests.RequestException as e:
            logger.error(f"❌ Ошибка HH.ru: {e}")
            return []
