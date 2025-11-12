"""
Справочник IT специальностей
Масштабируемый, легко добавлять новые категории
"""

import logging

logger = logging.getLogger(__name__)


class ITSpecialties:
    """База данных IT специальностей и их синонимов"""

    # Структура: "категория": {"keywords": [...], "skills": [...]}
    SPECIALTIES = {
        # ============ BACKEND ============
        "python_backend": {
            "keywords": ["python", "django", "flask", "fastapi", "asyncio", "aiohttp"],
            "exclude": ["frontend", "react", "vue", "angular", "ui", "ux"],
            "job_types": ["postman", "postoyannaya", "проект"],
            "description": "Python разработчик (backend)"
        },

        "nodejs_backend": {
            "keywords": ["node.js", "nodejs", "express", "nest.js", "fastify"],
            "exclude": ["frontend", "react", "vue", "angular"],
            "description": "Node.js разработчик (backend)"
        },

        "java_backend": {
            "keywords": ["java", "spring", "hibernate", "maven", "gradle"],
            "exclude": ["frontend", "android"],
            "description": "Java разработчик (backend)"
        },

        "csharp_backend": {
            "keywords": ["c#", "csharp", ".net", "asp.net", "entity framework"],
            "exclude": ["frontend", "unity", "game"],
            "description": "C# разработчик (backend)"
        },

        "go_backend": {
            "keywords": ["golang", "go", "gin", "echo"],
            "exclude": ["frontend", "game"],
            "description": "Go разработчик (backend)"
        },

        # ============ FRONTEND ============
        "react_frontend": {
            "keywords": ["react", "react.js", "jsx", "next.js", "nextjs"],
            "exclude": ["backend", "node.js", "python", "django", "java"],
            "description": "React разработчик (frontend)"
        },

        "vue_frontend": {
            "keywords": ["vue", "vue.js", "vuex", "nuxt", "nuxtjs"],
            "exclude": ["backend", "node.js", "python", "django"],
            "description": "Vue.js разработчик (frontend)"
        },

        "angular_frontend": {
            "keywords": ["angular", "typescript", "rxjs"],
            "exclude": ["backend", "python"],
            "description": "Angular разработчик (frontend)"
        },

        # ============ TELEGRAM БОТЫ ============
        "telegram_bot_python": {
            "keywords": ["telegram", "bot", "aiogram", "python-telegram-bot", "python", "бот"],
            "exclude": ["frontend", "react", "vue", "telegram api", "tg app"],
            "description": "Разработчик Telegram ботов (Python)"
        },

        "telegram_bot_nodejs": {
            "keywords": ["telegram", "bot", "telegraf", "node.js", "nodejs"],
            "exclude": ["frontend", "react", "vue"],
            "description": "Разработчик Telegram ботов (Node.js)"
        },

        # ============ NO-CODE / LOW-CODE ============
        "n8n_automation": {
            "keywords": ["n8n", "workflow", "automation", "integrate", "интеграция"],
            "exclude": ["python", "javascript", "java", "backend"],
            "description": "n8n разработчик (автоматизация)"
        },

        "zapier_automation": {
            "keywords": ["zapier", "automation", "workflow"],
            "exclude": ["python", "javascript", "backend"],
            "description": "Zapier разработчик"
        },

        "make_automation": {
            "keywords": ["make.com", "make", "automation", "workflow"],
            "exclude": ["python", "javascript"],
            "description": "Make разработчик"
        },

        # ============ DEVOPS / INFRASTRUCTURE ============
        "devops": {
            "keywords": ["devops", "docker", "kubernetes", "k8s", "jenkins", "ci/cd", "linux"],
            "exclude": ["frontend", "ui", "design"],
            "description": "DevOps инженер"
        },

        "linux_sysadmin": {
            "keywords": ["linux", "unix", "bash", "shell", "сисадмин", "администратор"],
            "exclude": ["frontend", "design", "ui"],
            "description": "Linux системный администратор"
        },

        # ============ MOBILE ============
        "ios_development": {
            "keywords": ["ios", "swift", "objective-c", "xcode"],
            "exclude": ["android", "java", "kotlin", "flutter"],
            "description": "iOS разработчик"
        },

        "android_development": {
            "keywords": ["android", "kotlin", "java", "android studio"],
            "exclude": ["ios", "swift"],
            "description": "Android разработчик"
        },

        "flutter_mobile": {
            "keywords": ["flutter", "dart"],
            "exclude": ["native", "swift", "kotlin"],
            "description": "Flutter разработчик (мобила)"
        },

        # ============ EMBEDDED / DRIVERS ============
        "embedded_systems": {
            "keywords": ["embedded", "microcontroller", "микроконтроллер", "avr", "stm32"],
            "exclude": ["frontend", "backend", "web"],
            "description": "Embedded инженер"
        },

        "driver_development": {
            "keywords": ["driver", "драйвер", "kernel", "ядро", "linux kernel", "windows driver"],
            "exclude": ["frontend", "web", "ui"],
            "description": "Разработчик драйверов"
        },

        "firmware": {
            "keywords": ["firmware", "прошивка", "embedded"],
            "exclude": ["frontend", "web"],
            "description": "Firmware инженер"
        },

        # ============ DATA / ML ============
        "machine_learning": {
            "keywords": ["machine learning", "ml", "tensorflow", "pytorch", "sklearn", "keras"],
            "exclude": ["frontend", "ui"],
            "description": "Machine Learning инженер"
        },

        "data_science": {
            "keywords": ["data science", "data scientist", "pandas", "numpy", "scipy"],
            "exclude": ["frontend", "ui"],
            "description": "Data Scientist"
        },

        "data_engineer": {
            "keywords": ["data engineer", "etl", "airflow", "spark", "hadoop"],
            "exclude": ["frontend"],
            "description": "Data Engineer"
        },

        # ============ DATABASE ============
        "database_admin": {
            "keywords": ["database", "dba", "sql", "oracle", "postgresql", "mysql"],
            "exclude": ["frontend", "ui"],
            "description": "Database Administrator (DBA)"
        },

        # ============ QA / TESTING ============
        "qa_automation": {
            "keywords": ["qa", "automation", "testing", "selenium", "pytest", "тест"],
            "exclude": ["frontend design", "ui design"],
            "description": "QA Automation Engineer"
        },

        "manual_qa": {
            "keywords": ["qa", "tester", "manual testing", "test"],
            "exclude": ["automation"],
            "description": "QA Manual Tester"
        },

        # ============ SECURITY ============
        "cybersecurity": {
            "keywords": ["cybersecurity", "security", "penetration", "pentest", "hacker"],
            "exclude": ["frontend", "ui"],
            "description": "Cybersecurity специалист"
        },

        "security_devops": {
            "keywords": ["security", "devsecops", "infra security"],
            "exclude": ["frontend"],
            "description": "Security DevOps инженер"
        },
    }

    @classmethod
    def find_specialty(cls, text: str) -> dict:
        """
        Найти IT специальность по тексту

        Args:
            text: Текст запроса (например "разработчик ботов на python")

        Returns:
            Словарь с найденной специальностью или None
        """

        text_lower = text.lower()

        # Сначала ищем ТОЧНЫЕ совпадения (максимум совпадений = лучше)
        best_match = None
        max_matches = 0

        for specialty_id, specialty_info in cls.SPECIALTIES.items():
            # Считаем совпадения по ключевым словам
            matches = 0
            for keyword in specialty_info["keywords"]:
                if keyword.lower() in text_lower:
                    matches += 1

            # Проверяем исключения
            has_exclude = False
            for exclude_word in specialty_info.get("exclude", []):
                if exclude_word.lower() in text_lower:
                    has_exclude = True
                    break

            # Если есть исключение, пропускаем
            if has_exclude:
                continue

            # Выбираем специальность с наибольшим количеством совпадений
            if matches > max_matches:
                max_matches = matches
                best_match = {
                    "id": specialty_id,
                    "info": specialty_info,
                    "matches": matches
                }

        return best_match

    @classmethod
    def get_all_specialties(cls) -> list:
        """Получить список всех специальностей"""
        return list(cls.SPECIALTIES.keys())

    @classmethod
    def add_specialty(cls, specialty_id: str, keywords: list, exclude: list, description: str):
        """
        Добавить новую специальность (для масштабируемости)

        Args:
            specialty_id: ID специальности (например "php_laravel")
            keywords: Список ключевых слов для поиска
            exclude: Список исключаемых слов
            description: Описание специальности
        """

        cls.SPECIALTIES[specialty_id] = {
            "keywords": keywords,
            "exclude": exclude,
            "description": description
        }

        logger.info(f"✅ Добавлена новая специальность: {specialty_id}")
