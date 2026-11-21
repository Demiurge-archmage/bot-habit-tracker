from datetime import date, timedelta

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def habits_inline_keyboard(habits: list) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=f"✅ {habit['name']}",
                callback_data=f"done:{habit['id']}",
            )
        ]
        for habit in habits
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def current_streak(log_dates: set[str], today: date) -> int:
    if not log_dates:
        return 0
    if today.isoformat() not in log_dates:
        today -= timedelta(days=1)
    streak = 0
    while today.isoformat() in log_dates:
        streak += 1
        today -= timedelta(days=1)
    return streak
