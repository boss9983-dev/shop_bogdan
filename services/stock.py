from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Product, Order, OrderItem

async def reserve_order_stock(s: AsyncSession, order_id: int) -> bool:
    order = await s.get(Order, order_id)
    if not order or order.status != "new":
        return False
    items = (await s.execute(select(OrderItem).where(OrderItem.order_id == order_id))).scalars().all()
    for it in items:
        p = await s.get(Product, it.product_id)
        if not p or p.available() < it.quantity:
            return False
    for it in items:
        p = await s.get(Product, it.product_id)
        p.reserved += it.quantity
    order.status = "accepted"
    await s.commit()
    return True

async def release_order_stock(s: AsyncSession, order_id: int):
    order = await s.get(Order, order_id)
    if not order:
        return
    items = (await s.execute(select(OrderItem).where(OrderItem.order_id == order_id))).scalars().all()
    for it in items:
        p = await s.get(Product, it.product_id)
        if p and p.reserved >= it.quantity:
            p.reserved -= it.quantity
    await s.commit()

async def finalize_order_stock(s: AsyncSession, order_id: int):
    order = await s.get(Order, order_id)
    if not order:
        return
    items = (await s.execute(select(OrderItem).where(OrderItem.order_id == order_id))).scalars().all()
    for it in items:
        p = await s.get(Product, it.product_id)
        if not p:
            continue
        p.reserved = max(0, p.reserved - it.quantity)
        p.stock = max(0, p.stock - it.quantity)
    await s.commit()