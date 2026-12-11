from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from states.states import Checkout
from database import crud
from keyboards.user_kb import delivery_kb, payment_kb, confirm_kb, main_menu, back_main
from services.discount import effective_price, promo_active
from config import CONFIG

router = Router()

@router.callback_query(F.data == "checkout")
async def start_checkout(cb: CallbackQuery, state: FSMContext, session: AsyncSession):
    items = await crud.get_cart(session, cb.from_user.id)
    if not items:
        await cb.answer("Корзина пуста", show_alert=True)
        return
    for it in items:
        p = it.product
        if p.available() < it.quantity:
            await cb.message.edit_text(
                f"Товар «{p.title}» недоступен в нужном количестве (в наличии {p.available()}).",
                reply_markup=back_main()
            )
            return
    await state.clear()
    await state.set_state(Checkout.name)
    await cb.message.edit_text("Введите ваше <b>имя</b>:")

@router.message(Checkout.name)
async def ask_contact(message: Message, state: FSMContext):
    if not message.text or len(message.text) < 2:
        await message.answer("Введите имя (минимум 2 символа):")
        return
    await state.update_data(name=message.text.strip())
    await state.set_state(Checkout.contact)
    await message.answer("Укажите <b>контакт</b> для связи (телефон, @username):")

@router.message(Checkout.contact)
async def ask_delivery(message: Message, state: FSMContext):
    if not message.text or len(message.text) < 3:
        await message.answer("Введите корректный контакт:")
        return
    await state.update_data(contact=message.text.strip())
    await state.set_state(Checkout.delivery)
    await message.answer("Способ получения:", reply_markup=delivery_kb())

@router.callback_query(Checkout.delivery, F.data.startswith("del:"))
async def ask_payment(cb: CallbackQuery, state: FSMContext):
    delivery = "Личная встреча" if cb.data == "del:meeting" else "Самовывоз"
    await state.update_data(delivery=delivery)
    await state.set_state(Checkout.payment)
    await cb.message.edit_text("Способ оплаты:", reply_markup=payment_kb())

@router.callback_query(Checkout.payment, F.data.startswith("pay:"))
async def confirm(cb: CallbackQuery, state: FSMContext, session: AsyncSession):
    payment = "Перевод на карту" if cb.data == "pay:card" else "Наличными"
    await state.update_data(payment=payment)
    data = await state.get_data()
    items = await crud.get_cart(session, cb.from_user.id)
    total = 0
    lines = []
    for it in items:
        price = await effective_price(session, it.product)
        subtotal = price * it.quantity
        total += subtotal
        lines.append(f"• {it.product.title} (iPhone {it.model}) × {it.quantity} = {subtotal} ₽")
    promo = await promo_active(session)
    summary = (
        f"<b>Проверьте заказ:</b>\n\n"
        f"Имя: {data['name']}\nКонтакт: {data['contact']}\n"
        f"Получение: {data['delivery']}\nОплата: {payment}\n\n"
        + "\n".join(lines)
        + f"\n\n<b>Итого: {total} ₽</b>"
    )
    if promo:
        summary += "\n\n🔥 Применены акционные цены."
    await state.update_data(total=total)
    await state.set_state(Checkout.confirm)
    await cb.message.edit_text(summary, reply_markup=confirm_kb())

@router.callback_query(Checkout.confirm, F.data == "cancel_order")
async def cancel(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.message.edit_text("Оформление отменено.", reply_markup=main_menu())

@router.callback_query(Checkout.confirm, F.data == "confirm_order")
async def finalize(cb: CallbackQuery, state: FSMContext, session: AsyncSession, bot: Bot):
    data = await state.get_data()
    items = await crud.get_cart(session, cb.from_user.id)
    if not items:
        await cb.message.edit_text("Корзина пуста.", reply_markup=main_menu())
        await state.clear()
        return
    for it in items:
        p = await crud.get_product(session, it.product_id)
        if not p or p.available() < it.quantity:
            await cb.message.edit_text(
                f"Товар «{it.product.title}» уже недоступен в нужном количестве.",
                reply_markup=back_main()
            )
            await state.clear()
            return
    promo = await promo_active(session)
    order = await crud.create_order(
        session,
        user_id=cb.from_user.id,
        username=cb.from_user.username or "",
        name=data["name"], contact=data["contact"],
        delivery=data["delivery"], payment=data["payment"],
        status="new", total=0, promo_applied=promo,
    )
    total = 0
    for it in items:
        p = await crud.get_product(session, it.product_id)
        price = await effective_price(session, p)
        total += price * it.quantity
        await crud.add_order_item(
            session, order.id,
            product_id=p.id, title=p.title,
            model=it.model, quantity=it.quantity, price=price,
        )
    order.total = total
    await session.commit()
    await crud.clear_cart(session, cb.from_user.id)
    await state.clear()

    await cb.message.edit_text(
        f"✅ <b>Заказ №{order.id} создан!</b>\n"
        f"Сумма: {total} ₽\n\n"
        "Администратор свяжется с вами для подтверждения.",
        reply_markup=main_menu()
    )

    from handlers.admin.orders import build_order_admin_text, order_admin_kb
    try:
        await bot.send_message(
            CONFIG.admin_id,
            await build_order_admin_text(session, order),
            reply_markup=order_admin_kb(order.id),
        )
    except Exception as e:
        print(f"[notify admin] {e}")