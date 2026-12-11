from datetime import datetime
from typing import Optional
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from .models import (
    Product, CartItem, Order, OrderItem, Announcement, Setting,
    PromoState, Subscriber, Message
)

async def get_setting(s, key: str, default: str = "") -> str:
    row = await s.get(Setting, key)
    return row.value if row else default

async def set_setting(s, key: str, value: str):
    row = await s.get(Setting, key)
    if row:
        row.value = value
    else:
        s.add(Setting(key=key, value=value))
    await s.commit()

async def create_product(s, **kwargs) -> Product:
    p = Product(**kwargs)
    s.add(p)
    await s.commit()
    await s.refresh(p)
    return p

async def get_product(s, pid: int) -> Optional[Product]:
    return await s.get(Product, pid)

async def list_products(s, published_only: bool = True) -> list[Product]:
    q = select(Product).order_by(desc(Product.created_at))
    if published_only:
        q = q.where(Product.published == True)
    res = await s.execute(q)
    return list(res.scalars().all())

async def list_categories(s) -> list[str]:
    res = await s.execute(select(Product.category).distinct())
    return [c for c in res.scalars().all() if c]

async def delete_product(s, pid: int):
    p = await s.get(Product, pid)
    if p:
        await s.delete(p)
        await s.commit()

async def get_cart(s, user_id: int) -> list[CartItem]:
    res = await s.execute(select(CartItem).where(CartItem.user_id == user_id).order_by(CartItem.id))
    return list(res.scalars().all())

async def add_to_cart(s, user_id: int, product_id: int, model: str, qty: int):
    res = await s.execute(
        select(CartItem).where(
            CartItem.user_id == user_id,
            CartItem.product_id == product_id,
            CartItem.model == model,
        )
    )
    item = res.scalar_one_or_none()
    if item:
        item.quantity += qty
    else:
        s.add(CartItem(user_id=user_id, product_id=product_id, model=model, quantity=qty))
    await s.commit()

async def update_cart_qty(s, item_id: int, qty: int):
    item = await s.get(CartItem, item_id)
    if item:
        if qty <= 0:
            await s.delete(item)
        else:
            item.quantity = qty
        await s.commit()

async def clear_cart(s, user_id: int):
    res = await s.execute(select(CartItem).where(CartItem.user_id == user_id))
    for it in res.scalars().all():
        await s.delete(it)
    await s.commit()

async def create_order(s, **kwargs) -> Order:
    o = Order(**kwargs)
    s.add(o)
    await s.commit()
    await s.refresh(o)
    return o

async def add_order_item(s, order_id: int, **kwargs):
    s.add(OrderItem(order_id=order_id, **kwargs))
    await s.commit()

async def get_order(s, oid: int) -> Optional[Order]:
    return await s.get(Order, oid)

async def get_user_orders(s, user_id: int) -> list[Order]:
    res = await s.execute(select(Order).where(Order.user_id == user_id).order_by(desc(Order.id)))
    return list(res.scalars().all())

async def list_all_orders(s, limit: int = 50) -> list[Order]:
    res = await s.execute(select(Order).order_by(desc(Order.id)).limit(limit))
    return list(res.scalars().all())

async def set_order_status(s, oid: int, status: str):
    o = await s.get(Order, oid)
    if o:
        o.status = status
        await s.commit()

async def get_promo_state(s) -> PromoState:
    res = await s.execute(select(PromoState).limit(1))
    row = res.scalar_one_or_none()
    if not row:
        row = PromoState(used_orders=0)
        s.add(row)
        await s.commit()
        await s.refresh(row)
    return row

async def increment_promo(s):
    st = await get_promo_state(s)
    st.used_orders += 1
    await s.commit()

async def create_announcement(s, **kwargs) -> Announcement:
    a = Announcement(**kwargs)
    s.add(a)
    await s.commit()
    await s.refresh(a)
    return a

async def list_announcements(s, published_only: bool = True) -> list[Announcement]:
    q = select(Announcement).order_by(desc(Announcement.created_at))
    if published_only:
        q = q.where(Announcement.published == True)
    res = await s.execute(q)
    return list(res.scalars().all())

async def toggle_subscriber(s, user_id: int) -> bool:
    row = await s.get(Subscriber, user_id)
    if row:
        await s.delete(row)
        await s.commit()
        return False
    s.add(Subscriber(user_id=user_id))
    await s.commit()
    return True

async def is_subscriber(s, user_id: int) -> bool:
    return (await s.get(Subscriber, user_id)) is not None

async def all_subscribers(s) -> list[int]:
    res = await s.execute(select(Subscriber.user_id))
    return list(res.scalars().all())

async def save_message(s, user_id: int, text: str, from_admin: bool = False, order_id: int = 0):
    s.add(Message(user_id=user_id, text=text, from_admin=from_admin, order_id=order_id))
    await s.commit()

async def stats(s) -> dict:
    total_orders = (await s.execute(select(func.count(Order.id)))).scalar() or 0
    completed = (await s.execute(select(func.count(Order.id)).where(Order.status == "completed"))).scalar() or 0
    revenue = (await s.execute(select(func.coalesce(func.sum(Order.total), 0)).where(Order.status.in_(["paid", "completed"])))).scalar() or 0
    unpaid = (await s.execute(select(func.count(Order.id)).where(Order.status.in_(["new", "accepted", "meeting", "awaiting"])))).scalar() or 0
    cancelled = (await s.execute(select(func.count(Order.id)).where(Order.status == "cancelled"))).scalar() or 0
    return {"total": total_orders, "completed": completed, "revenue": revenue, "unpaid": unpaid, "cancelled": cancelled}

async def top_products(s, limit: int = 5) -> list[tuple[str, int]]:
    res = await s.execute(
        select(OrderItem.title, func.sum(OrderItem.quantity).label("q"))
        .group_by(OrderItem.title).order_by(desc("q")).limit(limit)
    )
    return [(r[0], r[1]) for r in res.all()]