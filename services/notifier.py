from aiogram import Bot
from database.models import Order

STATUS_LABELS = {
    "new": "Новый",
    "accepted": "Принят",
    "meeting": "Согласование встречи",
    "awaiting": "Ожидает передачи",
    "paid": "Оплачен",
    "completed": "Завершён",
    "cancelled": "Отменён",
}

async def notify_user_status(bot: Bot, order: Order):
    text = (
        f"<b>Заказ №{order.id}</b>\n"
        f"Статус: <b>{STATUS_LABELS.get(order.status, order.status)}</b>\n"
        f"Сумма: {order.total} ₽"
    )
    try:
        await bot.send_message(order.user_id, text)
    except Exception:
        pass