from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from config import CONFIG
from keyboards.admin_kb import admin_menu

router = Router()

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if message.from_user.id != CONFIG.admin_id:
        return
    await message.answer("<b>Админ-панель</b>", reply_markup=admin_menu())

@router.callback_query(F.data == "admin_menu")
async def back(cb: CallbackQuery):
    if cb.from_user.id != CONFIG.admin_id:
        await cb.answer("Нет доступа", show_alert=True)
        return
    await cb.message.edit_text("<b>Админ-панель</b>", reply_markup=admin_menu())