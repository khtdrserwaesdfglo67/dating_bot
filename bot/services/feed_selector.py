async def get_next_profile(pool, user):
    async with pool.acquire() as conn:
        # Убрали проверку на reactions. Теперь бот будет брать любого случайного,
        # даже если ты его уже лайкала или пропускала!
        query = """
            SELECT p.*
            FROM profiles p
            WHERE p.user_id <> $1
              AND p.is_hidden = FALSE
            ORDER BY RANDOM()
            LIMIT 1
        """
        return await conn.fetchrow(query, user["user_id"])
