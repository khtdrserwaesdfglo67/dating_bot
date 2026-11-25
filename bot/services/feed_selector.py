async def get_next_profile(pool, user):
    async with pool.acquire() as conn:
        target_gender = None
        if user["looking_for"] == "парня": target_gender = "парень"
        elif user["looking_for"] == "девушку": target_gender = "девушка"
        our_gender_as_looking = "парня" if user["gender"] == "парень" else "девушку"
        min_age = max(18, user["age"] - 5)
        max_age = user["age"] + 5
        query = """
            SELECT p.*, COALESCE(cardinality(ARRAY(SELECT unnest(p.interests) INTERSECT SELECT unnest($2::text[]))), 0) AS common_interests
            FROM profiles p
            WHERE p.user_id <> $1 AND p.is_hidden = FALSE
              AND p.user_id NOT IN (SELECT to_user_id FROM reactions WHERE from_user_id = $1)
              AND LOWER(p.city) = LOWER($3) AND p.age BETWEEN $4 AND $5
              AND ($6::text IS NULL OR p.gender = $6)
              AND (p.looking_for = 'общение' OR p.looking_for = $7)
            ORDER BY common_interests DESC, RANDOM() LIMIT 1
        """
        return await conn.fetchrow(query, user["user_id"], list(user["interests"]), user["city"], min_age, max_age, target_gender, our_gender_as_looking)
