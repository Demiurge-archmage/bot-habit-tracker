import logging

import aiosqlite
from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from apscheduler.jobstores.base import JobLookupError
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from tzlocal import get_localzone

logger = logging.getLogger(__name__)


class ReminderScheduler:
    def __init__(self, bot: Bot, db: aiosqlite.Connection) -> None:
        self.bot = bot
        self.db = db
        self.scheduler = AsyncIOScheduler(timezone=get_localzone())

    async def start(self) -> None:
        cursor = await self.db.execute(
            "SELECT id, user_id, name, reminder_time FROM habits "
            "WHERE is_active = 1 AND reminder_time IS NOT NULL"
        )
        habits = await cursor.fetchall()
        for habit in habits:
            self.schedule_habit(habit["id"], habit["user_id"], habit["reminder_time"])
        self.scheduler.start()
        logger.info("Напоминания запланированы: %d привычек", len(habits))

    def schedule_habit(self, habit_id: int, user_id: int, reminder_time: str) -> None:
        hour, minute = map(int, reminder_time.split(":"))
        self.scheduler.add_job(
            self._send_reminder,
            CronTrigger(hour=hour, minute=minute),
            args=(habit_id, user_id),
            id=f"remind:{habit_id}",
            replace_existing=True,
        )

    def remove_habit(self, habit_id: int) -> None:
        try:
            self.scheduler.remove_job(f"remind:{habit_id}")
        except JobLookupError:
            pass

    async def _send_reminder(self, habit_id: int, user_id: int) -> None:
        cursor = await self.db.execute(
            "SELECT name, is_active FROM habits WHERE id = ?", (habit_id,)
        )
        habit = await cursor.fetchone()
        if habit is None or not habit["is_active"]:
            return
        try:
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text="✅ Сделано!", callback_data=f"done:{habit_id}")]]
            )
            await self.bot.send_message(
                user_id,
                f"⏰ Время для привычки «{habit['name']}»!",
                reply_markup=keyboard,
            )
        except Exception:
            logger.exception("Не удалось отправить напоминание, habit_id=%s", habit_id)
