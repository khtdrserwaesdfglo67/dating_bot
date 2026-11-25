SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS profiles (...);
CREATE TABLE IF NOT EXISTS reactions (...);
CREATE TABLE IF NOT EXISTS matches (...);
CREATE TABLE IF NOT EXISTS reports (...);
"""

async def create_tables(pool):
    async with pool.acquire() as conn:
        await conn.execute(SCHEMA_SQL)