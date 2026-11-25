import asyncpg
from bot.config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

_pool = None

async def init_db():
    global _pool
    _pool = await asyncpg.create_pool(
        host=DB_HOST,
        port=int(DB_PORT),
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        min_size=1,
        max_size=10,
        ssl="require",
        statement_cache_size=0  # Отключает подготовленные запросы для совместимости с PgBouncer
    )
    return _pool

async def get_pool():
    return _pool

async def close_db():
    if _pool:
        await _pool.close()