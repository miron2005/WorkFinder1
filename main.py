import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import Config
from utils.logger import get_logger
from handlers import setup_handlers

logger = get_logger(__name__)

async def main():
    logger.info("🚀 Запуск бота...")

    bot = Bot(token=Config.BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Подключаем обработчики
    setup_handlers(dp)

    logger.info("📡 Бот подключился к Telegram")
    bot_info = await bot.get_me()
    logger.info(f"✅ Бот готов! (@{bot_info.username})")

    # Запускаем polling
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

    await bot.session.close()
    logger.info("👋 Бот остановлен")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("⚠️ Бот остановлен пользователем")
