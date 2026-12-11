from aiogram import Router
from .user import menu, catalog, cart, checkout, orders, support, promo
from .admin import (
    menu as a_menu, products as a_products, orders as a_orders,
    announcements as a_ann, discounts as a_disc, stats as a_stats,
    settings as a_settings,
)

def user_router() -> Router:
    r = Router(name="user")
    r.include_routers(
        menu.router, catalog.router, cart.router, checkout.router,
        orders.router, support.router, promo.router,
    )
    return r

def admin_router() -> Router:
    r = Router(name="admin")
    r.include_routers(
        a_menu.router, a_products.router, a_orders.router, a_ann.router,
        a_disc.router, a_stats.router, a_settings.router,
    )
    return r