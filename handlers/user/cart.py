from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from database import crud
from database.models import CartItem
from keyboards.user_kb import cart_kb, back_main
from services.discount import effective_price

router = Router()

async def render_cart(session, uid):
    items = await crud.get_cart(session, uid)
    if not items:
        return "🛒 Корзина пуста.", back_main()
    total = 0
    lines = ["<b>🛒 Корзина</b>\n"]
    for it in items:
        p = it.product
        price = await effective_price(session, p)
        subtotal = price * it.quantity
        total += subtotal
        lines.append(f"• {p.title} (iPhone {it.model}) × {it.quantity} = {subtotal} ₽")
    lines.append(f"\n<b>Итого: {total} ₽</b>")
    return "\n".join(lines), cart_kb(items)

@router.callback_query(F.data == "cart")
async def open_cart(cb: CallbackQuery, session: AsyncSession):
    text, kb = await render_cart(session, cb.from_user.id)
    await cb.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data.startswith("cinc:"))
async def inc(cb: CallbackQuery, session: AsyncSession):
    iid = int(cb.data.split(":")[1])
    item = await session.get(CartItem, iid)
    if item:
        await crud.update_cart_qty(session, iid, item.quantity + 1)
    text, kb = await render_cart(session, cb.from_user.id)
    await cb.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data.startswith("cdec:"))
async def dec(cb: CallbackQuery, session: AsyncSession):
    iid = int(cb.data.split(":")[1])
    item = await session.get(CartItem, iid)
    if item:
        await crud.update_cart_qty(session, iid, item.quantity - 1)
    text, kb = await render_cart(session, cb.from_user.id)
    await cb.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data.startswith("cdel:"))
async def delete(cb: CallbackQuery, session: AsyncSession):
    iid = int(cb.data.split(":")[1])
    await crud.update_cart_qty(session, iid, 0)
    text, kb = await render_cart(session, cb.from_user.id)
    await cb.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data == "cart_clear")
async def clear(cb: CallbackQuery, session: AsyncSession):
    await crud.clear_cart(session, cb.from_user.id)
    text, kb = await render_cart(session, cb.from_user.id)
    await cb.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data == "noop")
async def noop(cb: CallbackQuery):
    await cb.answer()