import asyncio
from aiogram import Bot, Dispatcher
from app.router import r as user_router
from app.admin_router import r as admin_router
import logging
import config
import db

bot = Bot(config.get_config("TOKEN"))
d = Dispatcher()

async def main():
    d.include_routers(user_router, admin_router)
    await d.start_polling(bot)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    db.clear_appointments()
    asyncio.run(main())