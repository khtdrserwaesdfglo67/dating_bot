import asyncio
import logging
import pathlib

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import BOT_TOKEN
from bot.handlers import start, profile_setup, feed, matches, admin
from db.database import init_db, close_db, get_pool


async def apply_migrations():
    # Читаем SQL файл и выполняем команды по одной (для совместимости с Supabase)
    sql_script = pathlib.Path("db/migrations/001_init.sql").read_text(encoding="utf-8-sig")
    commands = [cmd.strip() for cmd in sql_script.split(';') if cmd.strip()]
    
    pool = await get_pool()
    async with pool.acquire() as conn:
        for command in commands:
            await conn.execute(command)


async def main():
    logging.basicConfig(level=logging.INFO)

    # Подключаемся к базе данных
    await init_db()
    await apply_migrations()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage()) # Храним FSM в памяти (без Redis)

    # Подключаем все обработчики
    dp.include_router(start.router)
    dp.include_router(profile_setup.router)
    dp.include_router(feed.router)
    dp.include_router(matches.router)
    dp.include_router(admin.router)

    try:
        print("Бот запущен! Ищу новые сообщения...")
        await dp.start_polling(bot)
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())