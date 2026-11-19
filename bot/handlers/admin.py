from aiogram import Router, types, F, Bot

from db.queries import (
    is_admin, add_admin, remove_admin, list_admins, get_profile,
)

router = Router()


# ---------- Проверка прав ----------
async def check_admin(msg_or_cb) -> bool:
    user = msg_or_cb.from_user
    if not user:
        return False
    return await is_admin(user.id)


# ---------- /admin - панель ----------
@router.message(F.text == "/admin")
async def cmd_admin(msg: types.Message):
    if not await check_admin(msg):
        return

    await msg.answer(
        "Панель администратора.\n\n"
        "Команды:\n"
        "/admins - список администраторов\n"
        "/add_admin <tg_id> - назначить администратором\n"
        "/del_admin <tg_id> - снять права\n"
        "/whois <tg_id> - информация о пользователе"
    )


# ---------- Список админов ----------
@router.message(F.text == "/admins")
async def cmd_admins(msg: types.Message):
    if not await check_admin(msg):
        return

    admins = await list_admins()
    if not admins:
        return await msg.answer("Список администраторов пуст.")

    lines = ["Администраторы:"]
    for a in admins:
        profile = await get_profile(a["tg_id"])
        name = profile["name"] if profile else "без анкеты"
        lines.append(f"- {a['tg_id']} ({name})")
    await msg.answer("\n".join(lines))


# ---------- Назначить админа ----------
@router.message(F.text.startswith("/add_admin"))
async def cmd_add_admin(msg: types.Message, bot: Bot):
    if not await check_admin(msg):
        return

    parts = msg.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip().isdigit():
        return await msg.answer("Использование: /add_admin <tg_id>")

    target = int(parts[1].strip())
    if await is_admin(target):
        return await msg.answer("Пользователь уже администратор.")

    await add_admin(target, added_by=msg.from_user.id)
    await msg.answer(f"Пользователь {target} назначен администратором.")

    try:
        await bot.send_message(
            target, "Тебе выданы права администратора бота. Команда /admin."
        )
    except Exception:
        pass


# ---------- Снять права ----------
@router.message(F.text.startswith("/del_admin"))
async def cmd_del_admin(msg: types.Message, bot: Bot):
    if not await check_admin(msg):
        return

    parts = msg.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip().isdigit():
        return await msg.answer("Использование: /del_admin <tg_id>")

    target = int(parts[1].strip())

    if target == msg.from_user.id:
        return await msg.answer("Нельзя снять права с самого себя.")

    if not await is_admin(target):
        return await msg.answer("Пользователь не является администратором.")

    await remove_admin(target)
    await msg.answer(f"Права администратора у {target} сняты.")

    try:
        await bot.send_message(target, "Твои права администратора бота отозваны.")
    except Exception:
        pass


# ---------- Информация о пользователе ----------
@router.message(F.text.startswith("/whois"))
async def cmd_whois(msg: types.Message):
    if not await check_admin(msg):
        return

    parts = msg.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip().isdigit():
        return await msg.answer("Использование: /whois <tg_id>")

    target = int(parts[1].strip())
    profile = await get_profile(target)

    if not profile:
        return await msg.answer(f"Пользователь {target} не найден в базе.")

    lines = [
        f"tg_id: {target}",
        f"Имя: {profile.get('name', '-')}",
        f"Возраст: {profile.get('age', '-')}",
        f"Город: {profile.get('city', '-')}",
        f"Интересы: {', '.join(profile.get('interests') or []) or '-'}",
        f"Админ: {'да' if await is_admin(target) else 'нет'}",
    ]
    await msg.answer("\n".join(lines))