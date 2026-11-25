from aiogram import Router, F, Bot
from aiogram.filters import StateFilter
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from bot.keyboards.swipe_kb import swipe_kb
from bot.keyboards.main_menu import main_menu_kb
from bot.states.message_send_state import MessageSendState
from bot.services.feed_selector import get_next_profile
from bot.services.match_notifier import notify_match
from db.database import get_pool
from db.models.profile import get_profile
from db.models.reaction import add_reaction, check_like_exists
from db.models.match import create_match
from db.models.report import add_report

router = Router()

async def show_next(event, user_id: int):
    pool = await get_pool()
    user = await get_profile(pool, user_id)
    if not user:
        text = "Сначала создай анкету через /start"
        if isinstance(event, Message): await event.answer(text)
        else: await event.message.answer(text)
        return

    next_profile = await get_next_profile(pool, user)
    if not next_profile:
        text = "Анкеты закончились 😔 Попробуй позже."
        if isinstance(event, Message): await event.answer(text, reply_markup=main_menu_kb())
        else: await event.message.answer(text, reply_markup=main_menu_kb())
        return

    text = (f"{next_profile['name']}, {next_profile['age']}, {next_profile['city']}\n\n"
            f"{next_profile['bio']}\n\n🏷 Интересы: {', '.join(next_profile['interests'])}")
    kb = swipe_kb(next_profile["user_id"])
    
    if isinstance(event, Message): await event.answer_photo(next_profile["photo_file_id"], caption=text, reply_markup=kb)
    else: await event.message.answer_photo(next_profile["photo_file_id"], caption=text, reply_markup=kb)

@router.message(F.text == "🔍 Смотреть анкеты", StateFilter(None))
async def start_feed(message: Message):
    await show_next(message, message.from_user.id)

@router.callback_query(F.data.startswith("like:"))
async def on_like(cb: CallbackQuery, bot: Bot):
    target_id = int(cb.data.split(":")[1])
    pool = await get_pool()
    await add_reaction(pool, cb.from_user.id, target_id, "like")
    mutual = await check_like_exists(pool, target_id, cb.from_user.id)
    if mutual:
        await create_match(pool, cb.from_user.id, target_id)
        me = await get_profile(pool, cb.from_user.id)
        other = await get_profile(pool, target_id)
        await notify_match(bot, cb.from_user.id, target_id, me, other)
    await cb.answer("Лайк отправлен ❤️")
    await cb.message.delete()
    await show_next(cb, cb.from_user.id)

@router.callback_query(F.data.startswith("dislike:"))
async def on_dislike(cb: CallbackQuery):
    target_id = int(cb.data.split(":")[1])
    pool = await get_pool()
    await add_reaction(pool, cb.from_user.id, target_id, "dislike")
    await cb.answer("Пропущено")
    await cb.message.delete()
    await show_next(cb, cb.from_user.id)

@router.callback_query(F.data.startswith("like_msg:"))
async def on_like_msg(cb: CallbackQuery, state: FSMContext):
    target_id = int(cb.data.split(":")[1])
    await state.update_data(like_target=target_id)
    await state.set_state(MessageSendState.waiting_message)
    await cb.message.answer("✍️ Напиши сообщение для этого человека:")
    await cb.answer()

@router.message(MessageSendState.waiting_message)
async def send_like_msg(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    target_id = data["like_target"]
    pool = await get_pool()
    await add_reaction(pool, message.from_user.id, target_id, "like", message.text)
    mutual = await check_like_exists(pool, target_id, message.from_user.id)
    if mutual:
        await create_match(pool, message.from_user.id, target_id)
        me = await get_profile(pool, message.from_user.id)
        other = await get_profile(pool, target_id)
        await notify_match(bot, message.from_user.id, target_id, me, other)
    await state.clear()
    await message.answer("✅ Лайк с сообщением отправлен!", reply_markup=main_menu_kb())

@router.callback_query(F.data.startswith("report:"))
async def on_report(cb: CallbackQuery):
    target_id = int(cb.data.split(":")[1])
    pool = await get_pool()
    await add_report(pool, cb.from_user.id, target_id, "жалоба из ленты")
    await cb.answer("Жалоба отправлена ⚠️", show_alert=True)
    await cb.message.delete()
    await show_next(cb, cb.from_user.id)
