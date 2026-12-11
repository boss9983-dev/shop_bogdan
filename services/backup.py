import asyncio
import os
from datetime import datetime
from aiogram import Bot
from aiogram.types import FSInputFile
from aiogram.exceptions import TelegramBadRequest
from config import CONFIG

BACKUP_CAPTION_PREFIX = "BDS_BACKUP"

async def find_last_backup(bot: Bot):
    if not CONFIG.backup_channel_id:
        return None
    try:
        async for msg in bot.get_chat_history(CONFIG.backup_channel_id, limit=20):
            if msg.document and (msg.caption or "").startswith(BACKUP_CAPTION_PREFIX):
                f = await bot.download(msg.document)
                data = f.read() if hasattr(f, "read") else f.getvalue()
                return data
    except TelegramBadRequest as e:
        print(f"[backup] канал недоступен: {e}")
    return None

async def restore_if_needed(bot: Bot):
    if os.path.exists(CONFIG.db_path) and os.path.getsize(CONFIG.db_path) > 0:
        print("[backup] локальная БД есть, восстановление не требуется")
        return
    data = await find_last_backup(bot)
    if not data:
        print("[backup] бэкапов нет — создастся новая БД")
        return
    with open(CONFIG.db_path, "wb") as f:
        f.write(data)
    print(f"[backup] БД восстановлена ({len(data)} байт)")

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
        msgs = []
        async for msg in bot.get_chat_history(CONFIG.backup_channel_id, limit=30):
            if msg.document and (msg.caption or "").startswith(BACKUP_CAPTION_PREFIX):
                msgs.append(msg)
        for m in msgs[5:]:
            try:
                await bot.delete_message(CONFIG.backup_channel_id, m.message_id)
            except Exception:
                pass
        print("[backup] снапшот отправлен")
    except Exception as e:
        print(f"[backup] ошибка: {e}")

async def backup_loop(bot: Bot):
    while True:
        await asyncio.sleep(CONFIG.backup_interval_min * 60)
        try:
            await push_backup(bot)
        except Exception as e:
            print(f"[backup] loop error: {e}")