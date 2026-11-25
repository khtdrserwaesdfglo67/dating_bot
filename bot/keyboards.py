from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Кнопки для карточки в ленте
def swipe_kb(target_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Лайк", callback_data=f"like:{target_id}"),
            InlineKeyboardButton(text="Пропустить", callback_data=f"dislike:{target_id}"),
        ],
        [
            InlineKeyboardButton(text="Лайк с сообщением", callback_data=f"likemsg:{target_id}"),
            InlineKeyboardButton(text="Пожаловаться", callback_data=f"report:{target_id}"),
        ]
    ])

# Кнопка для мэтча (переход в тг)
def match_kb(target_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Написать в Telegram", url=f"tg://user?id={target_id}")]
    ])

# Кнопки для выбора интересов
def interests_kb(selected: list):
    interests = ["IT", "Спорт", "Кино", "Музыка", "Игры", "Путешествия"]
    buttons = []
    
    for i in interests:
        mark = "[X] " if i in selected else ""
        buttons.append([InlineKeyboardButton(text=f"{mark}{i}", callback_data=f"int:{i}")])
        
    buttons.append([InlineKeyboardButton(text="Готово", callback_data="int:done")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)