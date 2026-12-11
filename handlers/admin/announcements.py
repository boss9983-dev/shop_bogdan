from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from states.states import AddAnnouncement
from database import crud
from keyboards.admin_kb import admin_menu
from config import CONFIG

router = Router()
def is_admin(uid): return uid == CONFIG.admin_id

@router.callback_query(F.data == "a_ann")
async def start(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): return
    await state.set_state(AddAnnouncement.title)
    await cb.message.edit_text("Введите <b>заголовок</b> объявления:")

@router.message(AddAnnouncement.title)
async def t(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    await state.update_data(title=m.text)
    await state.set_state(AddAnnouncement.text)
    await m.answer("Введите <b>текст</b> объявления:")

@router.message(AddAnnouncement.text)
async def txt(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id): return
    await state.update_data(text=m.text)
    await state.set_state(AddAnnouncement.photo)
    await m.answer("Отправьте фото (или «нет»):")

@router.message(AddAnnouncement.photo)
async def photo(m: Message, state: FSMContext, session: AsyncSession, bot: Bot):
    if not is_admin(m.from_user.id): return
    p = m.photo[-1].file_id if m.photo else ""
    data = await state.get_data()
    data["photo"] = p
    data["published"] = True
    ann = await crud.create_announcement(session, **data)
    await state.clear()
    await m.answer("✅ Объявление создано.", reply_markup=admin_menu())
    subs = await crud.all_subscribers(session)
    sent = 0
    for uid in subs:
        try:
            if p:
                await bot.send_photo(uid, p, caption=f"<b>{ann.title}</b>\n\n{ann.text}")
            else:
                await bot.send_message(uid, f"<b>{ann.title}</b>\n\n{ann.text}")
            sent += 1
        except Exception:
            pass
    await m.answer(f"📣 Разослано {sent} подписчикам.")

@router.callback_query(F.data == "a_broadcast")
async def broadcast_info(cb: CallbackQuery, session: AsyncSession):
    if not is_admin(cb.from_user.id): return
    subs = await crud.all_subscribers(session)
    await cb.message.edit_text(
        f"Подписчиков: {len(subs)}\n\n"
        "Создание объявления автоматически рассылает его подписчикам.",
        reply_markup=admin_menu()
    )