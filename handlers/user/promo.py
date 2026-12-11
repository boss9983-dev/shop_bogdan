from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession
from database import crud

router = Router()

@router.callback_query(F.data == "promo")
async def promo(cb: CallbackQuery, session: AsyncSession):
    anns = await crud.list_announcements(session)
    sub = await crud.is_subscriber(session, cb.from_user.id)
    sub_btn = InlineKeyboardButton(
        text="🔕 Отключить уведомления" if sub else "🔔 Подписаться на акции",
        callback_data="toggle_sub"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [sub_btn],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu")],
    ])
    if not anns:
        await cb.message.edit_text("Объявлений пока нет.", reply_markup=kb)
        return
    lines = ["<b>🔥 Акции и объявления</b>\n"]
    for a in anns:
        lines.append(f"<b>{a.title}</b>\n{a.text}\n")
    await cb.message.edit_text("\n".join(lines), reply_markup=kb)

@router.callback_query(F.data == "toggle_sub")
async def toggle(cb: CallbackQuery, session: AsyncSession):
    active = await crud.toggle_subscriber(session, cb.from_user.id)
    await cb.answer("Подписка включена" if active else "Подписка отключена", show_alert=True)
    await promo(cb, session)