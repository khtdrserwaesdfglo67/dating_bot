from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from bot.states.profile_state import ProfileState
from bot.keyboards.interests_kb import interests_kb
from bot.keyboards.main_menu import main_menu_kb
from db.database import get_pool
from db.models.profile import create_profile

router = Router()

def gender_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Парень", callback_data="gender:парень")], [InlineKeyboardButton(text="Девушка", callback_data="gender:девушка")]])

def looking_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Парня", callback_data="look:парня")], [InlineKeyboardButton(text="Девушку", callback_data="look:девушку")], [InlineKeyboardButton(text="Общение", callback_data="look:общение")]])

# ВОТ ЗДЕСЬ ИЗМЕНЕНИЕ: используем contains вместо ==
@router.message(F.text.contains("Редактировать"))
async def restart_profile(message: Message, state: FSMContext):
    await state.clear() 
    await message.answer("Заполним анкету заново. Как тебя зовут?")
    await state.set_state(ProfileState.name)

@router.message(ProfileState.name)
async def set_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await message.answer("Сколько тебе лет? (18–99)")
    await state.set_state(ProfileState.age)

@router.message(ProfileState.age)
async def set_age(message: Message, state: FSMContext):
    if not message.text.isdigit() or not (18 <= int(message.text) <= 99):
        await message.answer("Введи возраст числом от 18 до 99")
        return
    await state.update_data(age=int(message.text))
    await message.answer("Из какого ты города?")
    await state.set_state(ProfileState.city)

@router.message(ProfileState.city)
async def set_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text.strip())
    await message.answer("Твой пол?", reply_markup=gender_kb())
    await state.set_state(ProfileState.gender)

@router.callback_query(ProfileState.gender, F.data.startswith("gender:"))
async def set_gender(cb: CallbackQuery, state: FSMContext):
    await state.update_data(gender=cb.data.split(":")[1])
    await cb.message.edit_text("Кого ты ищешь?", reply_markup=looking_kb())
    await state.set_state(ProfileState.looking_for)

@router.callback_query(ProfileState.looking_for, F.data.startswith("look:"))
async def set_looking(cb: CallbackQuery, state: FSMContext):
    await state.update_data(looking_for=cb.data.split(":")[1])
    await cb.message.edit_text("Отправь своё фото (как фото, не как файл)")
    await state.set_state(ProfileState.photo)

@router.message(ProfileState.photo, F.photo)
async def set_photo(message: Message, state: FSMContext):
    await state.update_data(photo_file_id=message.photo[-1].file_id)
    await message.answer("Расскажи коротко о себе (био)")
    await state.set_state(ProfileState.bio)

@router.message(ProfileState.photo)
async def photo_error(message: Message):
    await message.answer("Нужно именно фото. Отправь ещё раз 📷")

@router.message(ProfileState.bio)
async def set_bio(message: Message, state: FSMContext):
    await state.update_data(bio=message.text.strip())
    await state.update_data(interests=[])
    await message.answer("Выбери 3–5 интересов:", reply_markup=interests_kb([]))
    await state.set_state(ProfileState.interests)

@router.callback_query(ProfileState.interests, F.data.startswith("int:"))
async def toggle_interest(cb: CallbackQuery, state: FSMContext):
    interest = cb.data.split(":")[1]
    data = await state.get_data()
    interests = data.get("interests", [])
    if interest in interests:
        interests.remove(interest)
    else:
        if len(interests) >= 5:
            await cb.answer("Максимум 5 интересов", show_alert=True)
            return
        interests.append(interest)
    await state.update_data(interests=interests)
    await cb.message.edit_reply_markup(reply_markup=interests_kb(interests))

@router.callback_query(ProfileState.interests, F.data == "int_done")
async def finish_interests(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    interests = data.get("interests", [])
    if len(interests) < 3:
        await cb.answer("Выбери хотя бы 3 интереса", show_alert=True)
        return
    pool = await get_pool()
    await create_profile(pool, cb.from_user.id, data["name"], data["age"], data["city"],
        data["gender"], data["looking_for"], data["photo_file_id"], data["bio"], interests)
    await state.clear()
    await cb.message.answer("✅ Анкета успешно обновлена!", reply_markup=main_menu_kb())
