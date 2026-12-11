from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.models import Product, CartItem

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Каталог", callback_data="catalog")],
        [InlineKeyboardButton(text="🔥 Акции и объявления", callback_data="promo")],
        [InlineKeyboardButton(text="🛒 Корзина", callback_data="cart")],
        [InlineKeyboardButton(text="📦 Мои заказы", callback_data="my_orders")],
        [InlineKeyboardButton(text="💬 Поддержка", callback_data="support")],
        [InlineKeyboardButton(text="ℹ️ О магазине", callback_data="about")],
    ])

def categories_kb(cats: list[str]):
    kb = [[InlineKeyboardButton(text=c, callback_data=f"cat:{c}")] for c in cats]
    kb.append([InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def products_kb(products: list[Product]):
    kb = [[InlineKeyboardButton(text=f"{p.title} · {p.price}₽", callback_data=f"prod:{p.id}")] for p in products]
    kb.append([InlineKeyboardButton(text="◀️ Назад", callback_data="catalog")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def product_card_kb(product: Product):
    kb = []
    for m in product.models_list():
        kb.append([InlineKeyboardButton(text=f"iPhone {m}", callback_data=f"model:{product.id}:{m}")])
    kb.append([InlineKeyboardButton(text="◀️ Назад", callback_data=f"cat:{product.category}")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def quantity_kb(product_id: int, model: str, qty: int = 1, max_qty: int = 10):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➖", callback_data=f"qty:{product_id}:{model}:{qty-1}"),
            InlineKeyboardButton(text=f"{qty}", callback_data="noop"),
            InlineKeyboardButton(text="➕", callback_data=f"qty:{product_id}:{model}:{qty+1}"),
        ],
        [InlineKeyboardButton(text="✅ В корзину", callback_data=f"addcart:{product_id}:{model}:{qty}")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data=f"prod:{product_id}")],
    ])

def cart_kb(items: list[CartItem]):
    kb = []
    for it in items:
        kb.append([
            InlineKeyboardButton(text=f"➖ {it.product.title[:15]}", callback_data=f"cdec:{it.id}"),
            InlineKeyboardButton(text=f"x{it.quantity}", callback_data="noop"),
            InlineKeyboardButton(text="➕", callback_data=f"cinc:{it.id}"),
            InlineKeyboardButton(text="🗑", callback_data=f"cdel:{it.id}"),
        ])
    if items:
        kb.append([InlineKeyboardButton(text="✅ Оформить заказ", callback_data="checkout")])
        kb.append([InlineKeyboardButton(text="🧹 Очистить корзину", callback_data="cart_clear")])
    kb.append([InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def delivery_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤝 Личная встреча", callback_data="del:meeting")],
        [InlineKeyboardButton(text="🏬 Самовывоз", callback_data="del:pickup")],
    ])

def payment_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Перевод на карту", callback_data="pay:card")],
        [InlineKeyboardButton(text="💵 Наличными", callback_data="pay:cash")],
    ])

def confirm_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_order")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_order")],
    ])

def back_main():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ В меню", callback_data="main_menu")]
    ])