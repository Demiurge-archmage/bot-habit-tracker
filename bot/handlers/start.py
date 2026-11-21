from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.keyboards.main_menu import MAIN_MENU

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Я — трекер привычек. Помогу выработать полезные привычки "
        "и следить за прогрессом каждый день.\n\n"
        "Что умею:\n"
        "• 📋 показывать твои привычки и отмечать выполнение\n"
        "• ➕ добавлять новые привычки\n"
        "• 📊 вести статистику и streak'и\n\n"
        "Выбирай действие в меню ниже — или нажми «➕ Добавить привычку», чтобы начать.",
        reply_markup=MAIN_MENU,
    )
