from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.types import Message
from bot.keyboards.main_menu import main_menu_kb
from db.database import get_pool
from db.models.match import get_matches
from db.models.profile import get_profile

router = Router()

@router.message(F.text == "💞 Мои мэтчи", StateFilter(None))
async def show_matches(message: Message):
    pool = await get_pool()
    matches = await get_matches(pool, message.from_user.id)
    if not matches:
        await message.answer("У тебя пока нет мэтчей 😔", reply_markup=main_menu_kb())
        return
    text = "💞 Твои мэтчи:\n\n"
    for m in matches:
        other_id = m["user1_id"] if m["user2_id"] == message.from_user.id else m["user2_id"]
        other = await get_profile(pool, other_id)
        if other:
            text += f"• {other['name']} — tg://user?id={other_id}\n"
    await message.answer(text, reply_markup=main_menu_kb())
