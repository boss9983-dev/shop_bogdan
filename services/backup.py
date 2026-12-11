import asyncio
import os
from datetime import datetime
from aiogram import Bot
from aiogram.types import FSInputFile
from config import CONFIG

BACKUP_CAPTION_PREFIX = "BDS_BACKUP"

async def restore_if_needed(bot: Bot):
    # Восстановление отключено для стабильного старта на Render
    if os.path.exists(CONFIG.db_path):
        print("[backup] локальная БД найдена")
    else:
        print("[backup] локальной БД нет, создастся новая")

async def push_backup(bot: Bot):
    if not CONFIG.backup_channel_id or not os.path.exists(CONFIG.db_path):
        return
    caption = f"{BACKUP_CAPTION_PREFIX} {datetime.utcnow():%Y-%m-%d %H:%M:%S}"
    try:
        await bot.send_document(
            CONFIG.backup_channel_id,
            FSInputFile(CONFIG.db_path, filename="backup.db"),
            caption=caption,
        )
        print("[backup] снапшот отправлен")
    except Exception as e:
        print(f"[backup] ошибка отправки: {e}")

async def backup_loop(bot: Bot):
    while True:
        await asyncio.sleep(CONFIG.backup_interval_min * 60)
        try:
            await push_backup(bot)
        except Exception as e:
            print(f"[backup] loop error: {e}")