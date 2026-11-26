async def get_next_profile(pool, user):
    async with pool.acquire() as conn:
        # АБСОЛЮТНО без фильтров. Берем случайную анкету из всей таблицы.
        query = """
            SELECT * FROM profiles 
            ORDER BY RANDOM() 
            LIMIT 1
        """
        return await conn.fetchrow(query)
