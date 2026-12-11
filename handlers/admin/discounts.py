from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession
from database import crud
from config import CONFIG

router = Router()
def is_admin(uid): return uid == CONFIG.admin_id

@router.callback_query(F.data == "a_promo")
async def promo(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    enabled = await crud.get_setting(session, "promo_enabled", "1")
    limit = await crud.get_setting(session, "promo_limit", "3")
    st = await crud.get_promo_state(session)
    text = (
        "<b>🎟 Управление скидками</b>\n\n"
        f"Акция: {'включена' if enabled == '1' else 'выключена'}\n"
        f"Лимит заказов: {limit}\n"
        f"Использовано: {st.used_orders}\n\n"
        "Скидки применяются при оплате первых N заказов."
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Вкл/Выкл", callback_data="a_promo_toggle")],
        [InlineKeyboardButton(text="🔄 Сбросить счётчик", callback_data="a_promo_reset")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="admin_menu")],
    ])
    await cb.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data == "a_promo_toggle")
async def toggle(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    cur = await crud.get_setting(session, "promo_enabled", "1")
    await crud.set_setting(session, "promo_enabled", "0" if cur == "1" else "1")
    await promo(cb, session)

@router.callback_query(F.data == "a_promo_reset")
async def reset(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    st = await crud.get_promo_state(session)
    st.used_orders = 0
    await session.commit()
    await promo(cb, session)