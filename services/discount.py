from sqlalchemy.ext.asyncio import AsyncSession
from database.crud import get_promo_state, get_setting
from database.models import Product

async def promo_active(s: AsyncSession) -> bool:
    enabled = await get_setting(s, "promo_enabled", "1")
    if enabled != "1":
        return False
    limit = int(await get_setting(s, "promo_limit", "3"))
    st = await get_promo_state(s)
    return st.used_orders < limit

async def effective_price(s: AsyncSession, product: Product) -> int:
    if product.sale_price > 0 and await promo_active(s):
        return product.sale_price
    return product.price