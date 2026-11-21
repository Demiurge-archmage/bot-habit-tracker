import re

import aiosqlite
from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from bot.database.habits import add_habit, get_user_habits, upsert_user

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
    await message.answer(_habits_list_text(habits))


@router.message(F.text == "📊 Статистика")
async def show_stats(message: Message) -> None:
    await message.answer(
        "📊 Статистика появится, когда ты начнёшь отмечать выполнение привычек. "
        "Это следующий шаг разработки!"
    )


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
async def add_habit_time(message: Message, state: FSMContext, db: aiosqlite.Connection) -> None:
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
    await add_habit(db, message.from_user.id, data["name"], reminder_time)
    await state.clear()

    time_part = f" Напомню в {reminder_time}." if reminder_time else ""
    await message.answer(f"✅ Привычка «{data['name']}» добавлена!{time_part}")


@router.message(StateFilter("*"))
async def unexpected_input(message: Message, state: FSMContext) -> None:
    current = await state.get_state()
    if current is None:
        await message.answer("Выбери действие в меню ниже.")
