async def get_next_profile(pool, user):
    async with pool.acquire() as conn:
        # Никаких фильтров по городу, возрасту или полу. 
        # Просто берем любого, кого еще не свайпали, в случайном порядке.
        query = """
            SELECT p.*
            FROM profiles p
            WHERE p.user_id <> $1
              AND p.is_hidden = FALSE
              AND p.user_id NOT IN (
                  SELECT to_user_id FROM reactions WHERE from_user_id = $1
              )
            ORDER BY RANDOM()
            LIMIT 1
        """
        return await conn.fetchrow(query, user["user_id"])
