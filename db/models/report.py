async def add_report(pool, from_user_id, to_user_id, reason):
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO reports (from_user_id, to_user_id, reason) VALUES ($1, $2, $3)",
            from_user_id, to_user_id, reason)
        count = await conn.fetchval("SELECT COUNT(*) FROM reports WHERE to_user_id = $1", to_user_id)
        if count >= 3:
            await conn.execute("UPDATE profiles SET is_hidden = TRUE WHERE user_id = $1", to_user_id)
