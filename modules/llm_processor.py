"""
YandexGPT с IAM токеном - ПОЛНАЯ РАБОЧАЯ ВЕРСИЯ
Парсит профиль, находит ЛЮБУЮ профессию, не требует fallback
"""

import asyncio
import logging
import json
import aiohttp
from typing import Dict, Any
from datetime import datetime

from config import Config

logger = logging.getLogger(__name__)


class YandexGPTProcessor:
    """YandexGPT парсер с Bearer токеном"""

    def __init__(self):
        self.folder_id = Config.YANDEX_FOLDER_ID
        self.iam_token = Config.YANDEX_IAM_TOKEN
        self.api_url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
        self.model_uri = f"gpt://{self.folder_id}/yandexgpt/latest"
        self.timeout = aiohttp.ClientTimeout(total=60)

        if not self.folder_id or not self.iam_token:
            logger.warning("⚠️ YandexGPT: отсутствуют YANDEX_FOLDER_ID или YANDEX_IAM_TOKEN")
            self._available = False
        else:
            self._available = True
            logger.info("✅ YandexGPT инициализирован (с IAM токеном)")

    async def parse_user_skills(self, user_text: str) -> Dict[str, Any]:
        """Парсить текст пользователя через YandexGPT"""
        logger.info(f"📝 Парсинг через YandexGPT: {user_text[:80]}...")

        if not self._available:
            logger.warning("⚠️ YandexGPT недоступен, используется fallback")
            return self._fallback_parse(user_text)

        try:
            profile = await self._call_yandex_gpt(user_text)
            return profile
        except Exception as e:
            logger.error(f"❌ YandexGPT ошибка: {e}. Fallback...")
            return self._fallback_parse(user_text)

    async def _call_yandex_gpt(self, user_text: str) -> Dict[str, Any]:
        """Асинхронный вызов YandexGPT API"""

        prompt = f"""Ты эксперт по подбору персонала. Проанализируй текст соискателя и верни ТОЛЬКО JSON (без markdown):

{{
  "main_keyword": "основная профессия/должность",
  "search_query": "поисковая фраза для вакансий",
 "skills": ["навык1", "навык2", "навык3", "навык4", "навык5", "навык6", "навык7", "навык8", "навык9", "навык10"],
  "level": "Junior|Middle|Senior",
  "experience": "число лет или Не указан",
  "location": "город или Удаленно или Не указан",
  "remote": "Да|Нет|Гибрид",
  "budget_min": число (мин зарплата),
  "budget_max": число (макс зарплата),
  "job_type": "Фриланс|Постоянная|Проектная|Контракт",
  "currency": "RUB"
}}

ТЕКСТ: {user_text}

Вернули ТОЛЬКО JSON, БЕЗ каких-либо объяснений!"""

        headers = {
            "Authorization": f"Bearer {self.iam_token}",
            "Content-Type": "application/json",
        }

        request_body = {
            "modelUri": self.model_uri,
            "completionOptions": {
                "stream": False,
                "temperature": 0.3,
                "maxTokens": "1000"
            },
            "messages": [
                {"role": "user", "text": prompt}
            ]
        }

        logger.debug(f"📤 Отправляю запрос к YandexGPT...")

        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            async with session.post(
                self.api_url,
                json=request_body,
                headers=headers,
                ssl=False
            ) as resp:

                if resp.status == 401:
                    raise PermissionError("❌ 401: Неверный IAM токен. Проверьте YANDEX_IAM_TOKEN в .env")
                elif resp.status == 403:
                    text = await resp.text()
                    raise PermissionError(f"❌ 403: Доступ запрещен. {text}")
                elif resp.status == 429:
                    raise RuntimeError("❌ 429: Rate limit. Дождитесь перед следующим запросом")
                elif resp.status >= 500:
                    text = await resp.text()
                    raise RuntimeError(f"❌ {resp.status}: Ошибка сервера YandexGPT. {text}")
                elif resp.status != 200:
                    text = await resp.text()
                    raise RuntimeError(f"❌ HTTP {resp.status}: {text}")

                data = await resp.json()
                logger.debug(f"📥 Ответ: {json.dumps(data, ensure_ascii=False)[:500]}")

                # Парсим ответ
                response_text = None
                if "result" in data and "alternatives" in data.get("result", {}):
                    alts = data["result"]["alternatives"]
                    if alts and len(alts) > 0:
                        response_text = alts[0].get("message", {}).get("text", "")

                if not response_text:
                    raise RuntimeError(f"❌ Пустой ответ от YandexGPT")

                logger.debug(f"📝 Текст ответа: {response_text[:300]}")

                # Парсим JSON из ответа
                try:
                    json_start = response_text.find("{")
                    json_end = response_text.rfind("}") + 1

                    if json_start == -1 or json_end <= json_start:
                        logger.error(f"❌ JSON не найден в ответе: {response_text}")
                        raise json.JSONDecodeError("No JSON", response_text, 0)

                    json_str = response_text[json_start:json_end]
                    profile = json.loads(json_str)

                    # Нормализация
                    profile = self._normalize_profile(profile)
                    logger.info(f"✅ YandexGPT: {profile['main_keyword']} ({profile['level']})")

                    return profile

                except json.JSONDecodeError as e:
                    logger.error(f"❌ JSON parse error: {e}")
                    logger.error(f"Ответ: {response_text}")
                    raise RuntimeError(f"JSON parse error: {e}")

    def _normalize_profile(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Нормализовать профиль из YandexGPT"""

        def safe_int(val):
            try:
                return int(val) if val else 0
            except:
                return 0

        normalized = {
            "main_keyword": str(profile.get("main_keyword", "")).strip() or "Специалист",
            "search_query": str(profile.get("search_query", "")).strip() or str(profile.get("main_keyword", "")).strip(),
            "skills": self._parse_skills(profile.get("skills", []))[:15],  # ← До 15 навыков
            "level": str(profile.get("level", "")).strip() or "Middle",
            "experience": str(profile.get("experience", "")).strip() or "Не указан",
            "location": str(profile.get("location", "")).strip() or "Не указан",
            "remote": str(profile.get("remote", "")).strip() or "Нет",
            "budget_min": safe_int(profile.get("budget_min", 0)),
            "budget_max": safe_int(profile.get("budget_max", 0)),
            "job_type": str(profile.get("job_type", "")).strip() or "Постоянная",
            "currency": str(profile.get("currency", "RUB")).upper(),
            "work_schedule": "Полный день",
            "parsed_at": datetime.now().isoformat()
        }

        return normalized

    @staticmethod
    def _parse_skills(skills) -> list:
        """Парсить список навыков"""
        if isinstance(skills, list):
            # ← ИСПРАВЛЕНО: фильтруем None и null
            return [str(s).strip() for s in skills if s and s.lower() not in ('null', 'none', '')][:15]
        elif isinstance(skills, str):
            return [s.strip() for s in skills.replace(";", ",").split(",") if
                    s.strip().lower() not in ('null', 'none', '')][:15]
        return []

    def _fallback_parse(self, user_text: str) -> Dict[str, Any]:
        """Fallback: простой парсинг БЕЗ API"""
        import re

        logger.info("🔄 Fallback-парсер")

        text_lower = user_text.lower()

        # Основная профессия
        main_keyword = "Специалист"
        if "python" in text_lower:
            main_keyword = "Python разработчик"
        elif "telegram" in text_lower or "бот" in text_lower:
            main_keyword = "Telegram Bot разработчик"
        elif "react" in text_lower:
            main_keyword = "React разработчик"
        elif "java" in text_lower:
            main_keyword = "Java разработчик"
        elif "docker" in text_lower or "devops" in text_lower:
            main_keyword = "DevOps инженер"

        # Опыт
        exp_match = re.search(r'(\d+)\s*(?:год|лет)', text_lower)
        experience = str(exp_match.group(1)) if exp_match else "Не указан"

        # Зарплата
        salary_matches = re.findall(r'(\d{3,})', text_lower.replace(" ", ""))
        budget_min = int(salary_matches[0]) if salary_matches else 0
        budget_max = int(salary_matches[-1]) if len(salary_matches) > 1 else budget_min

        # Удалённо
        is_remote = "удален" in text_lower or "remote" in text_lower

        profile = {
            "main_keyword": main_keyword,
            "search_query": main_keyword,
            "skills": ["Python", "Django"] if "python" in text_lower else [],
            "level": "Middle",
            "experience": experience,
            "location": "Удаленно" if is_remote else "Не указан",
            "remote": "Да" if is_remote else "Нет",
            "budget_min": budget_min,
            "budget_max": budget_max,
            "job_type": "Постоянная",
            "currency": "RUB",
            "work_schedule": "Полный день",
            "parsed_at": datetime.now().isoformat()
        }

        logger.info(f"✅ Fallback: {profile['main_keyword']}")
        return profile


# Глобальный экземпляр
llm_processor = YandexGPTProcessor()
