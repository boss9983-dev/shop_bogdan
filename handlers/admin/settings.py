from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import CONFIG
from services.backup import push_backup

router = Router()
def is_admin(uid): return uid == CONFIG.admin_id

@router.callback_query(F.data == "a_settings")
async def settings(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): return
    text = (
        "<b>⚙️ Настройки магазина</b>\n\n"
        f"БД: {CONFIG.db_path}\n"
        f"Канал бэкапа: {'настроен' if CONFIG.backup_channel_id else 'НЕ настроен'}\n"
        f"Интервал: {CONFIG.backup_interval_min} мин"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💾 Бэкап сейчас", callback_data="a_backup")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="admin_menu")],
    ])
    await cb.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data == "a_backup")
async def backup_now(cb: CallbackQuery, bot: Bot):
    if not is_admin(cb.from_user.id): return
    await push_backup(bot)
    await cb.answer("Бэкап отправлен в канал", show_alert=True)