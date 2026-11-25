from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

INTERESTS = [
    "IT", "спорт", "кино", "музыка", "книги",
    "игры", "путешествия", "животные", "еда", "искусство",
]

def interests_kb(selected: list):
    buttons = []
    row = []
    for interest in INTERESTS:
        mark = "✅ " if interest in selected else ""
        row.append(InlineKeyboardButton(
            text=f"{mark}{interest}", callback_data=f"int:{interest}"
        ))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text="Готово ➡️", callback_data="int_done")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)