from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Моя анкета"), KeyboardButton(text="Смотреть анкеты")],
            [KeyboardButton(text="Мои мэтчи"), KeyboardButton(text="Редактировать анкету")],
        ],
        resize_keyboard=True,
    )