from aiogram import Router, types, F

from db.database import get_pool

router = Router()


@router.message(F.text == "/matches")
async def cmd_matches(msg: types.Message):
    pool = get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """SELECT p.tg_id, p.name, p.username
               FROM matches m
               JOIN profiles p
                 ON p.tg_id = CASE WHEN m.user_a = $1
                                   THEN m.user_b ELSE m.user_a END
               WHERE m.user_a = $1 OR m.user_b = $1
               ORDER BY m.created_at DESC""",
            msg.from_user.id,
        )

    if not rows:
        return await msg.answer("Пока нет взаимных симпатий 💔")

    lines = ["<b>Твои мэтчи:</b>"]
    for r in rows:
        handle = (
            f"@{r['username']}" if r["username"]
            else f"tg://user?id={r['tg_id']}"
        )
        lines.append(f"• <a href='{handle}'>{r['name']}</a>")

    await msg.answer("\n".join(lines), parse_mode="HTML",
                     disable_web_page_preview=True)