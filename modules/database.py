"""
DatabaseManager: управление SQLite базой для бота
Сохранение пользователей, профилей и результатов поиска
Sync версия (aiosqlite опционально)
"""

import sqlite3
import json
import logging
from typing import Dict, Any, List
from datetime import datetime

from config import Config

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Менеджер базы данных SQLite"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.conn = None
        self.init_db()
        logger.info(f"✅ База данных инициализирована: {self.db_path}")

    def init_db(self):
        """Инициализация БД: создание таблиц"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            cursor = self.conn.cursor()

            # Таблица пользователей (описания)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    description TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Таблица профилей (из YandexGPT)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS profiles (
                    user_id INTEGER PRIMARY KEY,
                    profile_data TEXT NOT NULL,  -- JSON
                    parsed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)

            # Таблица результатов поиска
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS searches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    profile_data TEXT,  -- JSON
                    vacancies_data TEXT,  -- JSON
                    search_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    num_vacancies INTEGER DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)

            self.conn.commit()
            logger.info("✅ Таблицы созданы/проверены")

        except sqlite3.Error as e:
            logger.error(f"❌ Ошибка инициализации БД: {e}")
            raise

    def save_user_description(self, user_id: int, description: str):
        """Сохранить описание пользователя (sync)"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO users (user_id, description) VALUES (?, ?)",
                (user_id, description)
            )
            self.conn.commit()
            logger.info(f"💾 Описание сохранено для user_id: {user_id}")
        except sqlite3.Error as e:
            logger.error(f"❌ Ошибка сохранения описания: {e}")

    def save_user_profile(self, user_id: int, profile: Dict[str, Any]):
        """Сохранить профиль из YandexGPT (sync)"""
        try:
            profile_json = json.dumps(profile, ensure_ascii=False, default=str)
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO profiles (user_id, profile_data) VALUES (?, ?)",
                (user_id, profile_json)
            )
            self.conn.commit()
            logger.info(f"💾 Профиль сохранен для user_id: {user_id}")
        except (sqlite3.Error, json.JSONDecodeError) as e:
            logger.error(f"❌ Ошибка сохранения профиля: {e}")

    def save_search_results(self, user_id: int, profile: Dict[str, Any], vacancies: List[Dict[str, Any]]):
        """Сохранить результаты поиска (sync)"""
        try:
            profile_json = json.dumps(profile, ensure_ascii=False, default=str)
            vacancies_json = json.dumps(vacancies, ensure_ascii=False, default=str)
            num_vacancies = len(vacancies)

            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO searches (user_id, profile_data, vacancies_data, num_vacancies) VALUES (?, ?, ?, ?)",
                (user_id, profile_json, vacancies_json, num_vacancies)
            )
            self.conn.commit()
            logger.info(f"💾 Результаты поиска сохранены для user_id: {user_id} ({num_vacancies} вакансий)")
        except (sqlite3.Error, json.JSONDecodeError) as e:
            logger.error(f"❌ Ошибка сохранения результатов: {e}")

    def get_user_profile(self, user_id: int) -> Dict[str, Any]:
        """Получить профиль пользователя (sync)"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT profile_data FROM profiles WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            if row:
                return json.loads(row[0])
            return {}
        except (sqlite3.Error, json.JSONDecodeError) as e:
            logger.error(f"❌ Ошибка получения профиля: {e}")
            return {}

    def get_last_search(self, user_id: int) -> Dict[str, Any]:
        """Получить последние результаты поиска (sync)"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT vacancies_data, num_vacancies FROM searches WHERE user_id = ? ORDER BY search_time DESC LIMIT 1",
                (user_id,)
            )
            row = cursor.fetchone()
            if row:
                return {"vacancies": json.loads(row[0]), "num": row[1]}
            return {"vacancies": [], "num": 0}
        except (sqlite3.Error, json.JSONDecodeError) as e:
            logger.error(f"❌ Ошибка получения поиска: {e}")
            return {"vacancies": [], "num": 0}

    def close(self):
        """Закрыть соединение"""
        if self.conn:
            self.conn.close()
            logger.info("🔒 БД закрыта")

    def __del__(self):
        self.close()


# Глобальный экземпляр
db = DatabaseManager()
