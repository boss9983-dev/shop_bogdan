from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from config import CONFIG

class AdminMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if isinstance(event, (Message, CallbackQuery)) and event.from_user:
            data["is_admin"] = (event.from_user.id == CONFIG.admin_id)
        else:
            data["is_admin"] = False
        return await handler(event, data)