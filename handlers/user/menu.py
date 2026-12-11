from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from keyboards.user_kb import main_menu
from config import CONFIG

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    text = (
        f"<b>{CONFIG.shop_name}</b>\n\n"
        "Премиальные аксессуары для iPhone.\n"
        "Выберите действие ниже."
    )
    await message.answer(text, reply_markup=main_menu())

@router.callback_query(F.data == "main_menu")
async def back_main(cb: CallbackQuery):
    text = (
        f"<b>{CONFIG.shop_name}</b>\n\n"
        "Премиальные аксессуары для iPhone.\n"
        "Выберите действие ниже."
    )
    await cb.message.edit_text(text, reply_markup=main_menu())

@router.callback_query(F.data == "about")
async def about(cb: CallbackQuery):
    text = (
        f"<b>{CONFIG.shop_name}</b>\n\n"
        "Оригинальные аксессуары для iPhone.\n"
        "Гарантия качества. Быстрая доставка по договорённости.\n\n"
        f"Поддержка: {CONFIG.shop_contact}"
    )
    await cb.message.edit_text(text, reply_markup=main_menu())