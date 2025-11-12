"""Константы: сообщения, эмодзи, тексты"""

EMOJI = {
    "start": "👋",
    "search": "🔍",
    "profile": "👤",
    "settings": "⚙️",
    "help": "ℹ️",
    "history": "📊",
    "success": "✅",
    "error": "❌",
    "warning": "⚠️",
    "money": "💰",
    "location": "📍",
    "home": "🏠",
    "list": "📋",
    "file": "📄",
    "excel": "📊",
    "word": "📝",
    "back": "◀️",
    "save": "💾",
    "thinking": "🤔",
    "rocket": "🚀",
    "hourglass": "⏱",
    "tools": "🔧",
}

MESSAGES = {
    "start": f"""{EMOJI['start']} Привет! Я бот для подбора вакансий.

{EMOJI['rocket']} Опишите свой профиль одним текстом:
"Я разрабатываю Telegram боты через Python и n8n, опыт 1 год, хочу работать удаленно, проектная деятельность, стоимость 1000-3000 рублей"

Или используйте кнопки для пошаговой настройки.""",

    "searching": f"{EMOJI['search']} Ищу вакансии по всем источникам... Подождите (30-60 сек).",

    "no_profile": f"{EMOJI['warning']} Сначала настройте профиль! Используйте текст или кнопки.",

    "no_vacancies": f"{EMOJI['thinking']} Вакансии не найдены. Попробуйте уточнить параметры.",

    "no_vacancies_after_filter": f"{EMOJI['thinking']} После фильтрации ничего не подошло. Измените параметры.",

    "generating_files": f"{EMOJI['file']} Генерирую файлы...",

    "success_search": f"{EMOJI['success']} Готово! Вакансии в файлах.",

    "help": f"""{EMOJI['help']} Справка:

1. {EMOJI['search']} Текстом: "Python разработчик опыт 2 года..."
2. {EMOJI['settings']} Кнопками: пошаговая настройка профиля
3. {EMOJI['rocket']} Поиск по: HH.ru, Kwork.ru, FL.ru
4. {EMOJI['file']} Результаты в JSON, CSV, Excel, Word

Источники используют официальные API где возможно.""",
}

SKILLS_SUGGESTIONS = {
    "python": ["Python", "Django", "Flask", "FastAPI", "asyncio"],
    "js": ["JavaScript", "React", "Vue.js", "Node.js"],
    "web": ["HTML", "CSS", "Frontend", "Backend"],
    "bot": ["Telegram Bot", "aiogram", "python-telegram-bot"],
    "ml": ["Machine Learning", "TensorFlow", "PyTorch"],
    "devops": ["Docker", "Kubernetes", "Linux", "CI/CD"],
}

LEVELS = ["Junior", "Middle", "Senior", "Lead"]
JOB_TYPES = ["Фриланс", "Постоянная", "Проектная"]
LOCATIONS = ["Москва", "СПб", "Удаленно", "Любая"]
REMOTE_OPTIONS = ["Да", "Нет", "Гибрид"]
