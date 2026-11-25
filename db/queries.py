import asyncio
from db.database import get_pool
# --- получение анкеты ---
async def get_profile(tg_id: int):
    pool = get_pool()
    async with pool.acquire() as conn:
        return await conn.fetchrow('SELECT * FROM profiles WHERE tg_id = $1', tg_id)
        
# --- админка ---
async def is_admin(tg_id, int) -> bool:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow('SELECT 1 FROM admines WHERE tg_if = $1', tg_id)
        return row is not None

async def add_admin(tg_id: int, added_by: int) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO admins (tg_id, added_by) VALUES ($1, $2) ON CONFLICT DO NOTHING",
            tg_id, added_by
        )

async def remove_admin(tg_id: int) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute("DELETE FROM admins WHERE tg_id = $1", tg_id)

async def list_admins() -> list:
    pool = get_pool()
    async with pool.acquire() as conn:
        return await conn.fetch("SELECT tg_id FROM admins ORDER BY tg_id")

async def get_next_profile(tg_id: int):
    """Возвращает следующую непросмотренную анкету"""
    pool = get_pool()
    async with pool.acquire() as conn:
        return await conn.fetchrow("""
            SELECT * FROM profiles p
            WHERE p.tg_id != $1 
              AND p.gender = (SELECT looking_for FROM profiles WHERE tg_id = $1)
              AND p.tg_id NOT IN (SELECT target_id FROM reactions WHERE user_id = $1)
              AND (p.is_banned IS FALSE OR p.is_banned IS NULL)
            ORDER BY RANDOM()
            LIMIT 1;
        """, tg_id)


async def save_reaction(user_id: int, target_id: int, action: str, message: str = None):
    """Сохраняет лайк или дизлайк. Возвращает True, если это взаимный мэтч."""
    pool = get_pool()
    async with pool.acquire() as conn:
        # 1. Записываем реакцию
        await conn.execute(
            "INSERT INTO reactions (user_id, target_id, action, message) VALUES ($1, $2, $3, $4)",
            user_id, target_id, action, message
        )
        
        # 2. Если это лайк, проверяем, нет ли встречного лайка
        if action == "like":
            mutual = await conn.fetchrow(
                "SELECT 1 FROM reactions WHERE user_id = $1 AND target_id = $2 AND action = 'like'",
                target_id, user_id
            )
            if mutual:
                # Если встречный лайк есть, создаем мэтч (если его еще нет)
                await conn.execute(
                    """INSERT INTO matches (user_a, user_b) 
                       VALUES ($1, $2) ON CONFLICT DO NOTHING""",
                    user_id, target_id
                )
                return True
    return False


async def add_report(user_id: int, target_id: int):
    """Добавляет жалобу. Возвращает количество жалоб на этого пользователя."""
    pool = get_pool()
    async with pool.acquire() as conn:
        # Записываем жалобу
        await conn.execute(
            "INSERT INTO reports (user_id, target_id) VALUES ($1, $2)",
            user_id, target_id
        )
        # Считаем, сколько всего жалоб на таргета
        count = await conn.fetchval(
            "SELECT COUNT(*) FROM reports WHERE target_id = $1", target_id
        )
        
        # Если жалоб 3 и больше, баним (скрываем анкету)
        if count >= 3:
            await conn.execute(
                "UPDATE profiles SET is_banned = TRUE WHERE tg_id = $1", target_id
            )
            
        return count