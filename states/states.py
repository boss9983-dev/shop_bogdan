from aiogram.fsm.state import State, StatesGroup

class Checkout(StatesGroup):
    name = State()
    contact = State()
    delivery = State()
    payment = State()
    confirm = State()

class AddProduct(StatesGroup):
    title = State()
    description = State()
    photos = State()
    category = State()
    models = State()
    price = State()
    sale_price = State()
    stock = State()

class AddAnnouncement(StatesGroup):
    title = State()
    text = State()
    photo = State()

class Support(StatesGroup):
    message = State()

class AdminReply(StatesGroup):
    text = State()

class EditStock(StatesGroup):
    value = State()