from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from states.states import Support
from database import crud
from config import CONFIG
from keyboards.user_kb import main_menu

router = Router()

@router.callback_query(F.data == "support")
async def support(cb: CallbackQuery, state: FSMContext):
    await state.set_state(Support.message)
    await cb.message.edit_text(
        "Напишите сообщение — оно будет передано администратору.\n"
        "Для отмены отправьте /cancel"
    )

@router.message(Support.message)
async def support_send(message: Message, state: FSMContext, session: AsyncSession, bot: Bot):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Отменено.", reply_markup=main_menu())
        return
    if not message.text:
        await message.answer("Отправьте текст.")
        return
    await crud.save_message(session, message.from_user.id, message.text, from_admin=False)
    try:
        await bot.send_message(
            CONFIG.admin_id,
            f"💬 <b>Сообщение от</b> {message.from_user.full_name} "
            f"(@{message.from_user.username or '—'}, id={message.from_user.id}):\n\n{message.text}\n\n"
            f"Ответить: /reply_{message.from_user.id} текст"
        )
    except Exception as e:
        print(f"[support] {e}")
    await state.clear()
    await message.answer("✅ Сообщение отправлено администратору.", reply_markup=main_menu())