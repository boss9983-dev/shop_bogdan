from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from states.states import AddProduct, EditStock
from database import crud
from keyboards.admin_kb import admin_menu, products_admin_kb, product_actions_kb
from config import CONFIG

router = Router()
def is_admin(uid): return uid == CONFIG.admin_id

@router.callback_query(F.data == "a_add_product")
async def add_start(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): return
    await state.set_state(AddProduct.title)
    await cb.message.edit_text("1/8 Введите <b>название</b> товара:")

@router.message(AddProduct.title)
async def s_title(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    await state.update_data(title=m.text)
    await state.set_state(AddProduct.description)
    await m.answer("2/8 Введите <b>описание</b>:")

@router.message(AddProduct.description)
async def s_desc(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    await state.update_data(description=m.text)
    await state.set_state(AddProduct.photos)
    await m.answer("3/8 Отправьте <b>фото</b> или напишите «нет»:")

@router.message(AddProduct.photos)
async def s_photos(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    photo = ""
    if m.photo:
        photo = m.photo[-1].file_id
    await state.update_data(photos=photo)
    await state.set_state(AddProduct.category)
    await m.answer("4/8 Введите <b>категорию</b> (например «Чехлы»):")

@router.message(AddProduct.category)
async def s_cat(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    await state.update_data(category=m.text.strip())
    await state.set_state(AddProduct.models)
    await m.answer("5/8 Модели iPhone через запятую:\n<code>11, 12, 12 Pro, 13, 14, 15, 15 Pro</code>")

@router.message(AddProduct.models)
async def s_models(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    await state.update_data(models=", ".join(x.strip() for x in m.text.split(",")))
    await state.set_state(AddProduct.price)
    await m.answer("6/8 Введите <b>обычную цену</b> (₽):")

@router.message(AddProduct.price)
async def s_price(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    if not m.text.isdigit():
        await m.answer("Введите целое число."); return
    await state.update_data(price=int(m.text))
    await state.set_state(AddProduct.sale_price)
    await m.answer("7/8 Введите <b>акционную цену</b> (0 если нет):")

@router.message(AddProduct.sale_price)
async def s_sale(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    if not m.text.isdigit():
        await m.answer("Введите целое число."); return
    await state.update_data(sale_price=int(m.text))
    await state.set_state(AddProduct.stock)
    await m.answer("8/8 Введите <b>количество</b> на складе:")

@router.message(AddProduct.stock)
async def s_stock(m: Message, state: FSMContext, session: AsyncSession):
    if not is_admin(m.from_user.id): return
    if not m.text.isdigit():
        await m.answer("Введите целое число."); return
    await state.update_data(stock=int(m.text), published=True)
    data = await state.get_data()
    await crud.create_product(session, **data)
    await state.clear()
    await m.answer("✅ Товар добавлен.", reply_markup=admin_menu())

@router.callback_query(F.data == "a_products")
async def list_products(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    products = await crud.list_products(session, published_only=False)
    if not products:
        await cb.message.edit_text("Товаров нет.", reply_markup=admin_menu()); return
    await cb.message.edit_text("📦 Товары:", reply_markup=products_admin_kb(products))

@router.callback_query(F.data.startswith("aprod:"))
async def product_actions(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    pid = int(cb.data.split(":")[1])
    p = await crud.get_product(session, pid)
    if not p:
        await cb.answer("Не найден", show_alert=True); return
    text = (
        f"<b>{p.title}</b>\n"
        f"Цена: {p.price}₽ / акция: {p.sale_price}₽\n"
        f"Склад: {p.stock} (зарез. {p.reserved}, доступно {p.available()})\n"
        f"Категория: {p.category}\nОпубликован: {'да' if p.published else 'нет'}"
    )
    await cb.message.edit_text(text, reply_markup=product_actions_kb(pid, p.published))

@router.callback_query(F.data.startswith("ap_toggle:"))
async def toggle_pub(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    pid = int(cb.data.split(":")[1])
    p = await crud.get_product(session, pid)
    if p:
        p.published = not p.published
        await session.commit()
    await cb.answer("Обновлено")
    await product_actions(cb, session)

@router.callback_query(F.data.startswith("ap_delete:"))
async def delete(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    pid = int(cb.data.split(":")[1])
    await crud.delete_product(session, pid)
    await cb.answer("Удалён")
    await list_products(cb, session)

@router.callback_query(F.data.startswith("ap_stock:"))
async def edit_stock(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): return
    pid = int(cb.data.split(":")[1])
    await state.update_data(pid=pid)
    await state.set_state(EditStock.value)
    await cb.message.edit_text("Введите новый остаток:")

@router.message(EditStock.value)
async def save_stock(m: Message, state: FSMContext, session: AsyncSession):
    if not is_admin(m.from_user.id): return
    if not m.text.isdigit():
        await m.answer("Введите число."); return
    data = await state.get_data()
    p = await crud.get_product(session, data["pid"])
    if p:
        p.stock = int(m.text)
        await session.commit()
    await state.clear()
    await m.answer("✅ Обновлено", reply_markup=admin_menu())

@router.callback_query(F.data == "a_stock")
async def stock_overview(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    products = await crud.list_products(session, published_only=False)
    if not products:
        await cb.message.edit_text("Товаров нет.", reply_markup=admin_menu()); return
    lines = ["<b>📊 Остатки</b>\n"]
    for p in products:
        lines.append(f"• {p.title}: {p.stock} (доступно {p.available()}, резерв {p.reserved})")
    await cb.message.edit_text("\n".join(lines), reply_markup=products_admin_kb(products))