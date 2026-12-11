import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import CONFIG
from database import init_db
from middlewares.db import DbSessionMiddleware
from middlewares.admin import AdminMiddleware
from handlers import user_router, admin_router
from services.backup import restore_if_needed, backup_loop, push_backup

async def health(request):
    return web.Response(text="OK")

async def start_health_server():
    app = web.Application()
    app.router.add_get("/", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", CONFIG.port)
    await site.start()
    print(f"[health] порт {CONFIG.port}")

async def main():
    logging.basicConfig(level=logging.INFO)
    
    if not CONFIG.bot_token or CONFIG.admin_id == 0:
        print("ОШИБКА: BOT_TOKEN или ADMIN_ID не заданы!")
        return

    bot = Bot(token=CONFIG.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    
    await restore_if_needed(bot)
    await init_db()

    dp = Dispatcher()
    dp.message.middleware(DbSessionMiddleware())
    dp.callback_query.middleware(DbSessionMiddleware())
    dp.message.middleware(AdminMiddleware())
    dp.callback_query.middleware(AdminMiddleware())

    dp.include_router(admin_router())
    dp.include_router(user_router())

    await start_health_server()
    asyncio.create_task(backup_loop(bot))
    asyncio.create_task(push_backup(bot))

    print("🚀 Bogdan Store запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())