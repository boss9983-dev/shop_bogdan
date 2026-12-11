from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from database import crud
from services.notifier import STATUS_LABELS
from keyboards.user_kb import back_main

router = Router()

@router.callback_query(F.data == "my_orders")
async def my_orders(cb: CallbackQuery, session: AsyncSession):
    orders = await crud.get_user_orders(session, cb.from_user.id)
    if not orders:
        await cb.message.edit_text("У вас пока нет заказов.", reply_markup=back_main())
        return
    lines = ["<b>📦 Мои заказы</b>\n"]
    for o in orders[:10]:
        lines.append(f"№{o.id} · {o.total} ₽ · {STATUS_LABELS.get(o.status, o.status)}")
    await cb.message.edit_text("\n".join(lines), reply_markup=back_main())