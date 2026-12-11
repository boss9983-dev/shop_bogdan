from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from database import crud
from keyboards.user_kb import categories_kb, products_kb, product_card_kb, quantity_kb
from services.discount import effective_price, promo_active

router = Router()

@router.callback_query(F.data == "catalog")
async def catalog(cb: CallbackQuery, session: AsyncSession):
    cats = await crud.list_categories(session)
    if not cats:
        await cb.message.edit_text("Каталог пока пуст.", reply_markup=categories_kb([]))
        return
    await cb.message.edit_text("Выберите категорию:", reply_markup=categories_kb(cats))

@router.callback_query(F.data.startswith("cat:"))
async def cat_products(cb: CallbackQuery, session: AsyncSession):
    cat = cb.data.split(":", 1)[1]
    products = [p for p in await crud.list_products(session) if p.category == cat]
    if not products:
        await cb.message.edit_text("В этой категории нет товаров.", reply_markup=categories_kb([]))
        return
    await cb.message.edit_text(f"<b>{cat}</b>", reply_markup=products_kb(products))

@router.callback_query(F.data.startswith("prod:"))
async def product_card(cb: CallbackQuery, session: AsyncSession):
    pid = int(cb.data.split(":")[1])
    p = await crud.get_product(session, pid)
    if not p:
        await cb.answer("Товар не найден", show_alert=True)
        return
    price = await effective_price(session, p)
    promo = await promo_active(session) and p.sale_price > 0
    if promo:
        price_line = f"<s>{p.price} ₽</s> → <b>{price} ₽</b> 🔥"
    else:
        price_line = f"<b>{p.price} ₽</b>"
    caption = (
        f"<b>{p.title}</b>\n\n{p.description}\n\n"
        f"Цена: {price_line}\n"
        f"В наличии: {p.available()}\n\n"
        f"Выберите модель iPhone:"
    )
    photos = p.photos_list()
    if photos:
        try:
            await cb.message.delete()
        except Exception:
            pass
        await cb.message.answer_photo(photos[0], caption=caption, reply_markup=product_card_kb(p))
    else:
        await cb.message.edit_text(caption, reply_markup=product_card_kb(p))

@router.callback_query(F.data.startswith("model:"))
async def choose_qty(cb: CallbackQuery, session: AsyncSession):
    _, pid_s, model = cb.data.split(":", 2)
    pid = int(pid_s)
    p = await crud.get_product(session, pid)
    if not p:
        await cb.answer("Товар не найден", show_alert=True)
        return
    text = f"<b>{p.title}</b>\niPhone {model}\nВ наличии: {p.available()}\n\nВыберите количество:"
    try:
        await cb.message.edit_caption(caption=text, reply_markup=quantity_kb(pid, model))
    except Exception:
        try:
            await cb.message.delete()
        except Exception:
            pass
        await cb.message.answer(text, reply_markup=quantity_kb(pid, model))

@router.callback_query(F.data.startswith("qty:"))
async def change_qty(cb: CallbackQuery, session: AsyncSession):
    parts = cb.data.split(":")
    pid, model, qty = int(parts[1]), parts[2], int(parts[3])
    p = await crud.get_product(session, pid)
    max_q = p.available() if p else 0
    if qty < 1:
        qty = 1
    if qty > max_q:
        qty = max_q
        await cb.answer(f"Максимум {max_q} шт.", show_alert=True)
    try:
        await cb.message.edit_reply_markup(reply_markup=quantity_kb(pid, model, qty, max_q))
    except Exception:
        pass

@router.callback_query(F.data.startswith("addcart:"))
async def add_cart(cb: CallbackQuery, session: AsyncSession):
    _, pid_s, model, qty_s = cb.data.split(":", 3)
    pid, qty = int(pid_s), int(qty_s)
    p = await crud.get_product(session, pid)
    if not p or p.available() < qty:
        await cb.answer("Недостаточно товара", show_alert=True)
        return
    await crud.add_to_cart(session, cb.from_user.id, pid, model, qty)
    await cb.answer("✅ Добавлено в корзину")