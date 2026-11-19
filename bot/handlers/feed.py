from aiogram import Router, types, F, Bot
from aiogram.fsm.context import FSMContext

from db.queries import (
    get_next_profile, save_reaction, add_report, get_profile,
)
from bot.states import MESSAGE_WRITING
from bot.keyboards import swipe_kb, match_kb

router = Router()


async def send_card(bot: Bot, chat_id: int, tg_id: int):
    p = await get_next_profile(tg_id)
    if not p:
        await bot.send_message(
            chat_id, "Анкет пока нет. Загляни позже или расширь фильтры."
        )
        return

    caption = (
        f"{p['name']}, {p['age']}</b>\n"
        f"{p['city']}\n"
        f"Интересы: {', '.join(p['interests'] or [])}\n\n"
        f"{p['bio'] or ''}"
    )

    if p["photo_id"]:
        await bot.send_photo(
            chat_id, p["photo_id"], caption=caption,
            parse_mode="HTML", reply_markup=swipe_kb(p["tg_id"]),
        )
    else:
        await bot.send_message(
            chat_id, caption, parse_mode="HTML",
            reply_markup=swipe_kb(p["tg_id"]),
        )


@router.message(F.text == "/feed")
async def cmd_feed(msg: types.Message, bot: Bot):
    me = await get_profile(msg.from_user.id)
    if not me or not me["interests"]:
        return await msg.answer("Сначала заполни анкету - /start")
    await send_card(bot, msg.chat.id, msg.from_user.id)


@router.callback_query(F.data.startswith("like:"))
async def cb_like(cb: types.CallbackQuery, bot: Bot):
    target = int(cb.data.split(":")[1])
    matched = await save_reaction(cb.from_user.id, target, "like")
    await cb.message.edit_reply_markup(reply_markup=None)

    if matched:
        me = await get_profile(cb.from_user.id)
        peer = await get_profile(target)
        await bot.send_message(
            cb.from_user.id,
            f"У вас взаимная симпатия с <b>{peer['name']}</b>!",
            parse_mode="HTML", reply_markup=match_kb(target),
        )
        await bot.send_message(
            target,
            f"У вас взаимная симпатия с <b>{me['name']}</b>!",
            parse_mode="HTML", reply_markup=match_kb(cb.from_user.id),
        )

    await cb.answer("Лайк отправлен")
    await send_card(bot, cb.message.chat.id, cb.from_user.id)


@router.callback_query(F.data.startswith("dislike:"))
async def cb_dislike(cb: types.CallbackQuery, bot: Bot):
    target = int(cb.data.split(":")[1])
    await save_reaction(cb.from_user.id, target, "dislike")
    await cb.message.edit_reply_markup(reply_markup=None)
    await cb.answer("Пропущено")
    await send_card(bot, cb.message.chat.id, cb.from_user.id)


@router.callback_query(F.data.startswith("likemsg:"))
async def cb_like_msg(cb: types.CallbackQuery, state: FSMContext):
    target = int(cb.data.split(":")[1])
    await state.set_state(MESSAGE_WRITING)
    await state.update_data(target=target)
    await cb.message.answer("Напиши короткое сообщение к лайку (до 200 символов):")
    await cb.answer()


@router.message(MESSAGE_WRITING)
async def msg_to_like(msg: types.Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    target = data["target"]
    text = (msg.text or "").strip()[:200]
    await state.clear()

    if not text:
        return await msg.answer("Пустое сообщение не отправлено. Жми /feed заново.")

    matched = await save_reaction(msg.from_user.id, target, "like", text)
    me = await get_profile(msg.from_user.id)
    peer = await get_profile(target)

    await bot.send_message(
        target,
        f"<b>{me['name']}</b> лайкнул(а) тебя с сообщением:\n<i>{text}</i>",
        parse_mode="HTML", reply_markup=match_kb(msg.from_user.id),
    )
    if matched:
        await bot.send_message(
            msg.from_user.id,
            f"Взаимно! Ты и <b>{peer['name']}</b> - мэтч.",
            parse_mode="HTML", reply_markup=match_kb(target),
        )

    await msg.answer("Отправлено. Жми /feed за следующей анкетой.")


@router.callback_query(F.data.startswith("report:"))
async def cb_report(cb: types.CallbackQuery, bot: Bot):
    target = int(cb.data.split(":")[1])
    count = await add_report(cb.from_user.id, target)
    await cb.message.edit_reply_markup(reply_markup=None)
    await cb.answer("Жалоба принята", show_alert=True)

    if count >= 3:
        try:
            await bot.send_message(
                target,
                "Твоя анкета временно скрыта из-за жалоб. Свяжись с поддержкой."
            )
        except Exception:
            pass

    await send_card(bot, cb.message.chat.id, cb.from_user.id)