from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from database import crud
from keyboards.admin_kb import admin_menu
from config import CONFIG

router = Router()
def is_admin(uid): return uid == CONFIG.admin_id

@router.callback_query(F.data == "a_stats")
async def stats(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    s = await crud.stats(session)
    top = await crud.top_products(session)
    lines = [
        "<b>📈 Статистика</b>\n",
        f"Всего заказов: {s['total']}",
        f"Завершено: {s['completed']}",
        f"Выручка: {s['revenue']} ₽",
        f"Неоплаченных: {s['unpaid']}",
        f"Отменено: {s['cancelled']}\n",
        "<b>Популярные товары:</b>",
    ]
    for t, q in top:
        lines.append(f"• {t}: {q} шт.")
    await cb.message.edit_text("\n".join(lines), reply_markup=admin_menu())