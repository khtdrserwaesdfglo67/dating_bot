from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from db.database import get_pool
from db.queries import get_profile
from bot.states import (
    PROFILE_NAME, PROFILE_AGE, PROFILE_CITY, PROFILE_GENDER,
    PROFILE_LOOKING_FOR, PROFILE_PHOTO, PROFILE_BIO, PROFILE_INTERESTS,
)
from bot.keyboards import interests_kb

router = Router()


async def _update(field: str, value, tg_id: int):
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            f"UPDATE profiles SET {field} = $1 WHERE tg_id = $2",
            value, tg_id,
        )


# ---------- Шаг 1: имя ----------
@router.message(PROFILE_NAME)
async def p_name(msg: types.Message, state: FSMContext):
    name = (msg.text or "").strip()
    if not (2 <= len(name) <= 30):
        return await msg.answer("Имя должно быть от 2 до 30 символов. Попробуй ещё.")
    await _update("name", name, msg.from_user.id)
    await state.set_state(PROFILE_AGE)
    await msg.answer("Сколько тебе лет? (число)")


# ---------- Шаг 2: возраст ----------
@router.message(PROFILE_AGE)
async def p_age(msg: types.Message, state: FSMContext):
    if not (msg.text or "").isdigit():
        return await msg.answer("Введи число, пожалуйста.")
    age = int(msg.text)
    if not (14 <= age <= 99):
        return await msg.answer("Возраст должен быть от 14 до 99.")
    await _update("age", age, msg.from_user.id)
    await state.set_state(PROFILE_CITY)
    await msg.answer("Из какого ты города?")


# ---------- Шаг 3: город ----------
@router.message(PROFILE_CITY)
async def p_city(msg: types.Message, state: FSMContext):
    city = (msg.text or "").strip()
    if len(city) < 2:
        return await msg.answer("Название города слишком короткое.")
    await _update("city", city, msg.from_user.id)
    await state.set_state(PROFILE_GENDER)

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="Парень", callback_data="g:m"),
         types.InlineKeyboardButton(text="Девушка", callback_data="g:f")],
    ])
    await msg.answer("Твой пол?", reply_markup=kb)


# ---------- Шаг 4: пол ----------
@router.callback_query(PROFILE_GENDER, F.data.startswith("g:"))
async def p_gender(cb: types.CallbackQuery, state: FSMContext):
    gender = cb.data.split(":")[1]
    await _update("gender", gender, cb.from_user.id)
    await state.set_state(PROFILE_LOOKING_FOR)

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="Парня", callback_data="l:m"),
         types.InlineKeyboardButton(text="Девушку", callback_data="l:f")],
        [types.InlineKeyboardButton(text="Просто общение", callback_data="l:chat")],
    ])
    await cb.message.edit_text("Кого ищешь?", reply_markup=kb)
    await cb.answer()


# ---------- Шаг 5: кого ищет ----------
@router.callback_query(PROFILE_LOOKING_FOR, F.data.startswith("l:"))
async def p_looking(cb: types.CallbackQuery, state: FSMContext):
    looking = cb.data.split(":")[1]
    await _update("looking_for", looking, cb.from_user.id)
    await state.set_state(PROFILE_PHOTO)
    await cb.message.edit_text("Пришли своё фото (одним сообщением-картинкой).")
    await cb.answer()


# ---------- Шаг 6: фото ----------
@router.message(PROFILE_PHOTO, F.photo)
async def p_photo(msg: types.Message, state: FSMContext):
    await _update("photo_id", msg.photo[-1].file_id, msg.from_user.id)
    await state.set_state(PROFILE_BIO)
    await msg.answer("Пара слов о себе (короткое био).")


@router.message(PROFILE_PHOTO)
async def p_photo_bad(msg: types.Message):
    await msg.answer("Нужно именно фото 📷 Отправь картинку.")


# ---------- Шаг 7: био ----------
@router.message(PROFILE_BIO)
async def p_bio(msg: types.Message, state: FSMContext):
    bio = (msg.text or "").strip()
    if len(bio) > 300:
        return await msg.answer("Био не должно превышать 300 символов.")
    await _update("bio", bio, msg.from_user.id)
    await state.set_state(PROFILE_INTERESTS)
    await state.update_data(selected=[])
    await msg.answer(
        "Выбери 3–5 интересов:",
        reply_markup=interests_kb([]),
    )


# ---------- Шаг 8: интересы ----------
@router.callback_query(PROFILE_INTERESTS, F.data.startswith("int:"))
async def p_interests(cb: types.CallbackQuery, state: FSMContext):
    val = cb.data.split(":", 1)[1]
    data = await state.get_data()
    selected: list[str] = data.get("selected", [])

    # кнопка «Готово»
    if val == "done":
        if not (3 <= len(selected) <= 5):
            return await cb.answer("Нужно выбрать 3–5 интересов", show_alert=True)
        pool = get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE profiles SET interests = $1 WHERE tg_id = $2",
                selected, cb.from_user.id,
            )
        await state.clear()
        await cb.message.edit_text(
            "Анкета готова! Жми /feed — начнём смотреть анкеты 🚀"
        )
        return await cb.answer()

    # toggle интереса
    if val in selected:
        selected.remove(val)
    else:
        if len(selected) >= 5:
            return await cb.answer("Максимум 5 интересов", show_alert=True)
        selected.append(val)

    await state.update_data(selected=selected)
    await cb.message.edit_reply_markup(reply_markup=interests_kb(selected))
    await cb.answer()