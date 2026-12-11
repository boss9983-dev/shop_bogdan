from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from keyboards.user_kb import main_menu
from utils.texts import WELCOME, ABOUT

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    await message.answer(WELCOME, reply_markup=main_menu())

@router.callback_query(F.data == "main_menu")
async def back_main(cb: CallbackQuery):
    await cb.message.edit_text(WELCOME, reply_markup=main_menu())

@router.callback_query(F.data == "about")
async def about(cb: CallbackQuery):
    await cb.message.edit_text(ABOUT, reply_markup=main_menu())