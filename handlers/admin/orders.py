from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from database import crud
from database.models import Order
from keyboards.admin_kb import orders_list_kb, order_admin_kb, status_kb, admin_menu
from services.notifier import STATUS_LABELS, notify_user_status
from services import stock as stock_svc
from states.states import AdminReply
from config import CONFIG

router = Router()
def is_admin(uid): return uid == CONFIG.admin_id

async def build_order_admin_text(session: AsyncSession, order: Order) -> str:
    o = await crud.get_order(session, order.id)
    lines = [
        f"<b>НОВЫЙ ЗАКАЗ №{o.id}</b>",
        f"Имя: {o.name}",
        f"Telegram: @{o.username or '—'} (id {o.user_id})",
        f"Контакт: {o.contact}",
        f"Получение: {o.delivery}",
        f"Оплата: {o.payment}",
        f"Дата: {o.created_at:%Y-%m-%d %H:%M}",
        f"Статус: {STATUS_LABELS.get(o.status, o.status)}",
        "",
        "<b>Состав:</b>",
    ]
    for it in o.items:
        lines.append(f"• {it.title} (iPhone {it.model}) × {it.quantity} = {it.price*it.quantity}₽")
    lines.append(f"\n<b>Итого: {o.total} ₽</b>")
    if o.promo_applied:
        lines.append("🔥 применены акционные цены")
    return "\n".join(lines)

@router.callback_query(F.data == "a_orders")
async def list_orders(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    orders = await crud.list_all_orders(session)
    if not orders:
        await cb.message.edit_text("Заказов нет.", reply_markup=admin_menu()); return
    await cb.message.edit_text("📝 Заказы:", reply_markup=orders_list_kb(orders))

@router.callback_query(F.data.startswith("aorder:"))
async def show_order(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    oid = int(cb.data.split(":")[1])
    order = await crud.get_order(session, oid)
    if not order:
        await cb.answer("Не найден", show_alert=True); return
    text = await build_order_admin_text(session, order)
    await cb.message.edit_text(text, reply_markup=order_admin_kb(oid))

@router.callback_query(F.data.startswith("ao_accept:"))
async def accept(cb: CallbackQuery, session: AsyncSession, bot: Bot):
    if not is_admin(cb.from_user.id): return
    oid = int(cb.data.split(":")[1])
    ok = await stock_svc.reserve_order_stock(session, oid)
    if not ok:
        await cb.answer("Не хватает остатков или заказ уже обработан", show_alert=True)
        return
    order = await crud.get_order(session, oid)
    await notify_user_status(bot, order)
    await cb.answer("✅ Заказ принят, остатки зарезервированы")
    await show_order(cb, session)

@router.callback_query(F.data.startswith("ao_reject:"))
async def reject(cb: CallbackQuery, session: AsyncSession, bot: Bot):
    if not is_admin(cb.from_user.id): return
    oid = int(cb.data.split(":")[1])
    order = await crud.get_order(session, oid)
    if not order: return
    if order.status == "accepted":
        await stock_svc.release_order_stock(session, oid)
    order.status = "cancelled"
    await session.commit()
    await notify_user_status(bot, order)
    await cb.answer("Заказ отклонён")
    await show_order(cb, session)

@router.callback_query(F.data.startswith("ao_paid:"))
async def paid(cb: CallbackQuery, session: AsyncSession, bot: Bot):
    if not is_admin(cb.from_user.id): return
    oid = int(cb.data.split(":")[1])
    order = await crud.get_order(session, oid)
    if not order: return
    order.status = "paid"
    await session.commit()
    if order.promo_applied:
        await crud.increment_promo(session)
        order.promo_applied = False
        await session.commit()
    await notify_user_status(bot, order)
    await cb.answer("Оплата подтверждена")
    await show_order(cb, session)

@router.callback_query(F.data.startswith("ao_status:"))
async def change_status_menu(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): return
    oid = int(cb.data.split(":")[1])
    await cb.message.edit_text("Выберите новый статус:", reply_markup=status_kb(oid))

@router.callback_query(F.data.startswith("asetstatus:"))
async def apply_status(cb: CallbackQuery, session: AsyncSession, bot: Bot):
    if not is_admin(cb.from_user.id): return
    _, oid_s, status = cb.data.split(":")
    oid = int(oid_s)
    order = await crud.get_order(session, oid)
    if not order: return
    prev = order.status
    if status == "completed" and prev != "completed":
        await stock_svc.finalize_order_stock(session, oid)
    if status == "cancelled" and prev == "accepted":
        await stock_svc.release_order_stock(session, oid)
    order.status = status
    await session.commit()
    await notify_user_status(bot, order)
    await cb.answer("Статус обновлён")
    await show_order(cb, session)

@router.callback_query(F.data.startswith("ao_req:"))
async def send_requisites(cb: CallbackQuery, session: AsyncSession, bot: Bot):
    if not is_admin(cb.from_user.id): return
    oid = int(cb.data.split(":")[1])
    order = await crud.get_order(session, oid)
    if not order: return
    text = (
        f"💳 <b>Реквизиты для оплаты заказа №{order.id}</b>\n\n"
        f"Карта: <code>{CONFIG.payment_card}</code>\n"
        f"Получатель: {CONFIG.payment_name}\n"
        f"Сумма: <b>{order.total} ₽</b>\n\n"
        "После перевода свяжитесь с администратором."
    )
    await bot.send_message(order.user_id, text)
    await cb.answer("Реквизиты отправлены")

@router.callback_query(F.data.startswith("ao_write:"))
async def write_to_user(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): return
    oid = int(cb.data.split(":")[1])
    await state.update_data(reply_order=oid)
    await state.set_state(AdminReply.text)
    await cb.message.edit_text("Введите сообщение для покупателя:")

@router.message(AdminReply.text)
async def send_reply(m: Message, state: FSMContext, session: AsyncSession, bot: Bot):
    if not is_admin(m.from_user.id): return
    data = await state.get_data()
    order = await crud.get_order(session, data["reply_order"])
    if order:
        await bot.send_message(order.user_id, f"💬 <b>Ответ по заказу №{order.id}:</b>\n\n{m.text}")
        await crud.save_message(session, order.user_id, m.text, from_admin=True, order_id=order.id)
    await state.clear()
    await m.answer("✅ Отправлено", reply_markup=admin_menu())

@router.message(F.text.regexp(r"^/reply_\d+"))
async def reply_by_id(m: Message, bot: Bot):
    if not is_admin(m.from_user.id): return
    parts = m.text.split(" ", 1)
    uid = int(parts[0].replace("/reply_", ""))
    if len(parts) == 2:
        await bot.send_message(uid, f"💬 <b>Поддержка:</b>\n\n{parts[1]}")
        await m.answer("✅ Отправлено")
    else:
        await m.answer("Используйте: /reply_<id> текст")