import re
from datetime import date

import aiosqlite
from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.database.habits import (
    add_habit,
    get_habit_log_dates,
    get_user_habits,
    mark_done,
    upsert_user,
)
from bot.keyboards.habits_kb import current_streak, habits_inline_keyboard
from bot.services.scheduler import ReminderScheduler

router = Router()

TIME_PATTERN = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class AddHabit(StatesGroup):
    name = State()
    reminder_time = State()


def _habits_list_text(habits: list[aiosqlite.Row]) -> str:
    if not habits:
        return "У тебя пока нет привычек. Нажми «➕ Добавить привычку», чтобы начать!"
    lines = ["Твои привычки:\n"]
    for i, habit in enumerate(habits, start=1):
        time_part = f" — напоминание в {habit['reminder_time']}" if habit["reminder_time"] else ""
        lines.append(f"{i}. {habit['name']}{time_part}")
    return "\n".join(lines)


@router.message(F.text == "📋 Мои привычки")
async def show_habits(message: Message, db: aiosqlite.Connection) -> None:
    habits = await get_user_habits(db, message.from_user.id)
    if not habits:
        await message.answer("У тебя пока нет привычек. Нажми «➕ Добавить привычку», чтобы начать!")
        return
    await message.answer(
        _habits_list_text(habits) + "\n\nОтметь выполненное на сегодня кнопкой ниже:",
        reply_markup=habits_inline_keyboard(habits),
    )


@router.callback_query(F.data.startswith("done:"))
async def habit_done(callback: CallbackQuery, db: aiosqlite.Connection) -> None:
    habit_id = int(callback.data.split(":")[1])
    inserted = await mark_done(db, habit_id, date.today().isoformat())

    log_dates = await get_habit_log_dates(db, habit_id)
    streak = current_streak(log_dates, date.today())
    streak_part = f" Серия: {streak} 🔥" if streak > 1 else ""

    if inserted:
        await callback.answer(f"Отмечено!{streak_part}", show_alert=False)
    else:
        await callback.answer("Эта привычка уже отмечена сегодня.", show_alert=False)

    habits = await get_user_habits(db, callback.from_user.id)
    await callback.message.edit_reply_markup(reply_markup=habits_inline_keyboard(habits))


@router.message(F.text == "📊 Статистика")
async def show_stats(message: Message, db: aiosqlite.Connection) -> None:
    habits = await get_user_habits(db, message.from_user.id)
    if not habits:
        await message.answer("Пока нечего считать — сначала добавь привычку.")
        return

    today = date.today()
    lines = ["📊 Твоя статистика:\n"]
    for habit in habits:
        log_dates = await get_habit_log_dates(db, habit["id"])
        streak = current_streak(log_dates, today)
        streak_part = f"{streak} дн. 🔥" if streak else "нет"
        lines.append(
            f"• {habit['name']}: серия — {streak_part}, всего отметок — {len(log_dates)}"
        )
    await message.answer("\n".join(lines))


@router.message(F.text == "➕ Добавить привычку")
async def add_habit_start(message: Message, state: FSMContext) -> None:
    await state.set_state(AddHabit.name)
    await message.answer(
        "Какую привычку хочешь выработать? Например: «Читать 20 страниц», «Пробежка», «Не есть сахар»."
    )


@router.message(StateFilter(AddHabit.name))
async def add_habit_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()
    if not (2 <= len(name) <= 100):
        await message.answer("Название должно быть от 2 до 100 символов. Попробуй ещё раз:")
        return
    await state.update_data(name=name)
    await state.set_state(AddHabit.reminder_time)
    await message.answer(
        "Во сколько напоминать? Отправь время в формате ЧЧ:ММ (например, 08:30) "
        "или напиши «нет», чтобы без напоминаний."
    )


@router.message(StateFilter(AddHabit.reminder_time))
async def add_habit_time(
    message: Message,
    state: FSMContext,
    db: aiosqlite.Connection,
    scheduler: ReminderScheduler,
) -> None:
    text = message.text.strip().lower()
    if text == "нет":
        reminder_time = None
    elif TIME_PATTERN.match(text):
        reminder_time = text
    else:
        await message.answer("Не понял формат. Пришли время как ЧЧ:ММ (например, 21:00) или «нет»:")
        return

    data = await state.get_data()
    await upsert_user(db, message.from_user)
    habit_id = await add_habit(db, message.from_user.id, data["name"], reminder_time)
    await state.clear()

    if reminder_time:
        scheduler.schedule_habit(habit_id, message.from_user.id, reminder_time)

    time_part = f" Напомню в {reminder_time}." if reminder_time else ""
    await message.answer(f"✅ Привычка «{data['name']}» добавлена!{time_part}")


@router.message(StateFilter("*"))
async def unexpected_input(message: Message, state: FSMContext) -> None:
    current = await state.get_state()
    if current is None:
        await message.answer("Выбери действие в меню ниже.")
