from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def swipe_kb(target_user_id: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="❤️ Лайк", callback_data=f"like:{target_user_id}"),
                InlineKeyboardButton(text="👎 Пропустить", callback_data=f"dislike:{target_user_id}"),
            ],
            [
                InlineKeyboardButton(text="💌 Лайк с сообщением", callback_data=f"like_msg:{target_user_id}"),
                InlineKeyboardButton(text="⚠️ Пожаловаться", callback_data=f"report:{target_user_id}"),
            ],
        ]
    )