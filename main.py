import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer

from bot.config import BOT_TOKEN, TELEGRAM_API_BASE
from bot.database.db import init_db
from bot.handlers.habits import router as habits_router
from bot.handlers.start import router as start_router
from bot.services.scheduler import ReminderScheduler


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    session = None
    if TELEGRAM_API_BASE:
        session = AiohttpSession(api=TelegramAPIServer.from_base(TELEGRAM_API_BASE))
        logging.getLogger(__name__).warning(
            "Используется кастомный Telegram API: %s", TELEGRAM_API_BASE
        )

    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher()
    dp.include_router(start_router)
    dp.include_router(habits_router)

    db = await init_db()
    dp["db"] = db

    reminders = ReminderScheduler(bot, db)
    dp["scheduler"] = reminders
    await reminders.start()

    await bot.delete_webhook(drop_pending_updates=True)
    try:
        await dp.start_polling(bot)
    finally:
        reminders.scheduler.shutdown(wait=False)
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
