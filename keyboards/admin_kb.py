from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.models import Product, Order
from services.notifier import STATUS_LABELS

def admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить товар", callback_data="a_add_product")],
        [InlineKeyboardButton(text="📦 Товары", callback_data="a_products")],
        [InlineKeyboardButton(text="📊 Остатки", callback_data="a_stock")],
        [InlineKeyboardButton(text="📝 Заказы", callback_data="a_orders")],
        [InlineKeyboardButton(text="📢 Объявление", callback_data="a_ann")],
        [InlineKeyboardButton(text="📣 Рассылка", callback_data="a_broadcast")],
        [InlineKeyboardButton(text="🎟 Скидки", callback_data="a_promo")],
        [InlineKeyboardButton(text="📈 Статистика", callback_data="a_stats")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="a_settings")],
    ])

def order_admin_kb(oid: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Принять", callback_data=f"ao_accept:{oid}"),
         InlineKeyboardButton(text="❌ Отклонить", callback_data=f"ao_reject:{oid}")],
        [InlineKeyboardButton(text="💬 Написать", callback_data=f"ao_write:{oid}"),
         InlineKeyboardButton(text="💳 Реквизиты", callback_data=f"ao_req:{oid}")],
        [InlineKeyboardButton(text="💰 Оплата получена", callback_data=f"ao_paid:{oid}")],
        [InlineKeyboardButton(text="🔄 Статус", callback_data=f"ao_status:{oid}")],
    ])

def orders_list_kb(orders: list[Order]):
    kb = [[InlineKeyboardButton(text=f"№{o.id} · {STATUS_LABELS.get(o.status, o.status)} · {o.total}₽",
                               callback_data=f"aorder:{o.id}")] for o in orders]
    kb.append([InlineKeyboardButton(text="◀️ Назад", callback_data="admin_menu")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def status_kb(oid: int):
    kb = [[InlineKeyboardButton(text=v, callback_data=f"asetstatus:{oid}:{k}")]
          for k, v in STATUS_LABELS.items()]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def products_admin_kb(products: list[Product]):
    kb = [[InlineKeyboardButton(text=f"{p.title} · склад {p.stock}",
                               callback_data=f"aprod:{p.id}")] for p in products]
    kb.append([InlineKeyboardButton(text="◀️ Назад", callback_data="admin_menu")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def product_actions_kb(pid: int, published: bool):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Изменить остаток", callback_data=f"ap_stock:{pid}")],
        [InlineKeyboardButton(text="🚫 Снять" if published else "✅ Опубликовать",
                             callback_data=f"ap_toggle:{pid}")],
        [InlineKeyboardButton(text="🗑 Удалить", callback_data=f"ap_delete:{pid}")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="a_products")],
    ])