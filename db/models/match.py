async def create_match(pool, user1_id, user2_id):
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO matches (user1_id, user2_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
            user1_id, user2_id)

async def get_matches(pool, user_id):
    async with pool.acquire() as conn:
        return await conn.fetch("SELECT * FROM matches WHERE user1_id = $1 OR user2_id = $1", user_id)
