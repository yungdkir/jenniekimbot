import asyncio
import random
from collections import defaultdict

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

TOKEN = "8784589879:AAG_2cmQroWXuwaaRh5Otz_oHavV_NBvT20"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# включён ли режим ответа
active_chats = set()

# память сообщений (простое "обучение")
chat_memory = defaultdict(list)


# ---------- сохранение сообщений ----------
@dp.message()
async def learn(message: types.Message):
    if message.text:
        chat_memory[message.chat.id].append(
            (message.from_user.username or message.from_user.first_name,
             message.text)
        )

        # ограничим память
        if len(chat_memory[message.chat.id]) > 200:
            chat_memory[message.chat.id].pop(0)

    # если бот выключен — игнор
    if message.chat.id not in active_chats:
        return

    # случайный ответ из памяти
    if random.random() < 0.1 and chat_memory[message.chat.id]:
        user, text = random.choice(chat_memory[message.chat.id])
        await message.answer(f"💭 {user} раньше писал: {text}")


# ---------- включить / выключить ----------
@dp.message(lambda m: m.text and m.text.lower() == "дженни говори")
async def on(message: types.Message):
    active_chats.add(message.chat.id)
    await message.answer("💗 Дженни теперь говорит")

@dp.message(lambda m: m.text and m.text.lower() == "дженни замолчи")
async def off(message: types.Message):
    active_chats.discard(message.chat.id)
    await message.answer("🤍 Дженни молчит")


# ---------- фас ----------
@dp.message(lambda m: m.text and m.text.lower().startswith("дженни фас"))
async def fas(message: types.Message):
    parts = message.text.split()

    if "на" in parts:
        target = parts[-1]
        await message.answer(f"🐺 Дженни атакует {target}!")
    else:
        await message.answer("🐺 Дженни атакует случайного участника!")


# ---------- шиппинг ----------
@dp.message(lambda m: m.text and "шиппери" in m.text.lower())
async def ship(message: types.Message):
    users = list({u for u, _ in chat_memory[message.chat.id]})

    if len(users) < 2:
        await message.answer("💔 мало людей для шиппа")
        return

    if "меня" in message.text.lower():
        user1 = message.from_user.username or message.from_user.first_name
        user2 = random.choice([u for u in users if u != user1])
    else:
        user1, user2 = random.sample(users, 2)

    await message.answer(f"💘 шип дня: {user1} × {user2}")


# ---------- запуск ----------
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())