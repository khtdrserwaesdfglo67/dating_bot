from aiogram import Router, F
from aiogram.types import Message
from bot.config import ADMIN_ID
from db.database import get_pool

router = Router()

@router.message(F.text == "/admin")
async def admin_panel(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("⛔ Нет доступа")
        return
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT p.name, COUNT(*) AS cnt FROM reports r JOIN profiles p ON p.user_id = r.to_user_id GROUP BY p.name ORDER BY cnt DESC LIMIT 20")
    if not rows:
        await message.answer("Жалоб нет 🎉")
        return
    text = "📋 Жалобы:\n\n"
    for r in rows:
        text += f"• {r['name']}: {r['cnt']}\n"
    await message.answer(text)
