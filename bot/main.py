import asyncio, logging
from aiogram import Bot, Dispatcher 
from aiogram.client.default import DefaultBotProperties 

from bot.config import BOT_TOKEN
from bot.handlers import start, profile_setup, feed, matches
from db.database import init_pool, close_pool, get_pool 
from db.models import create_tables 
from db.queries import add_admin 

async def main():
    logging.basicConfig(level=logging.INFO)
    await init_pool()
    await create_tables(get_pool())

    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    dp = Dispatcher()

    dp.include_router(profile_setup.router)   # FSM — первым
    dp.include_router(feed.router)
    dp.include_router(matches.router)
    dp.include_router(start.router)           # /start — последним

    try:
        await dp.start_polling(bot)
    finally:
        await close_pool()

SUPERADMIN_ID = 1198244822  
async def on_startup():
    await add_admin(SUPERADMIN_ID)


if __name__ == "__main__":
    asyncio.run(main())