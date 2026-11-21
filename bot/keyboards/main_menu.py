from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

MAIN_MENU = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📋 Мои привычки")],
        [KeyboardButton(text="➕ Добавить привычку"), KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="📈 График")],
    ],
    resize_keyboard=True,
    input_field_placeholder="Выбери действие в меню",
)
