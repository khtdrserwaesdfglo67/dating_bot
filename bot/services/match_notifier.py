async def notify_match(bot, user1_id, user2_id, profile1, profile2):
    text1 = f"🎉 У вас взаимная симпатия с {profile2['name']}!\nНаписать: tg://user?id={user2_id}"
    text2 = f"🎉 У вас взаимная симпатия с {profile1['name']}!\nНаписать: tg://user?id={user1_id}"
    try: await bot.send_message(user1_id, text1)
    except Exception: pass
    try: await bot.send_message(user2_id, text2)
    except Exception: pass
