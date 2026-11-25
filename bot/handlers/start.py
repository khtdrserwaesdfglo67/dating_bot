from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from bot.keyboards.main_menu import main_menu_kb
from bot.states.profile_state import ProfileState
from db.database import get_pool
from db.models.profile import get_profile

router = Router()

@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    pool = await get_pool()
    profile = await get_profile(pool, message.from_user.id)
    if profile:
        await message.answer("Ты уже зарегистрирован! Выбери действие 👇", reply_markup=main_menu_kb())
    else:
        await message.answer("Привет! Давай создадим анкету. Как тебя зовут?")
        await state.set_state(ProfileState.name)

@router.message(F.text == "Моя анкета", StateFilter(None))
async def show_my_profile(message: Message):
    pool = await get_pool()
    profile = await get_profile(pool, message.from_user.id)
    if not profile:
        await message.answer("Анкеты ещё нет. Напиши /start")
        return
    text = (f"{profile['name']}, {profile['age']}\n {profile['city']}\n"
            f"Ищу: {profile['looking_for']}\n\n {profile['bio']}\n"
            f"Интересы: {', '.join(profile['interests'])}")
    await message.answer_photo(profile["photo_file_id"], caption=text, reply_markup=main_menu_kb())