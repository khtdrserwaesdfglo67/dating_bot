async def add_reaction(pool, from_user_id, to_user_id, reaction_type, message=None):
    async with pool.acquire() as conn:
        await conn.execute(
            """INSERT INTO reactions (from_user_id, to_user_id, reaction_type, message)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (from_user_id, to_user_id) DO UPDATE SET
                reaction_type = EXCLUDED.reaction_type, message = EXCLUDED.message""",
            from_user_id, to_user_id, reaction_type, message)

async def check_like_exists(pool, from_user_id, to_user_id):
    async with pool.acquire() as conn:
        return await conn.fetchval(
            "SELECT 1 FROM reactions WHERE from_user_id = $1 AND to_user_id = $2 AND reaction_type = 'like'",
            from_user_id, to_user_id)
