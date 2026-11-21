import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer

from bot.config import BOT_TOKEN, TELEGRAM_API_BASE
from bot.handlers.start import router as start_router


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

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
