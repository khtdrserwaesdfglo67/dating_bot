async def create_profile(pool, user_id, name, age, city, gender, looking_for, photo_file_id, bio, interests):
    async with pool.acquire() as conn:
        await conn.execute(
            """INSERT INTO profiles (user_id, name, age, city, gender, looking_for, photo_file_id, bio, interests)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            ON CONFLICT (user_id) DO UPDATE SET
                name = EXCLUDED.name, age = EXCLUDED.age, city = EXCLUDED.city,
                gender = EXCLUDED.gender, looking_for = EXCLUDED.looking_for,
                photo_file_id = EXCLUDED.photo_file_id, bio = EXCLUDED.bio,
                interests = EXCLUDED.interests, is_hidden = FALSE""",
            user_id, name, age, city, gender, looking_for, photo_file_id, bio, interests)

async def get_profile(pool, user_id):
    async with pool.acquire() as conn:
        return await conn.fetchrow("SELECT * FROM profiles WHERE user_id = $1", user_id)
