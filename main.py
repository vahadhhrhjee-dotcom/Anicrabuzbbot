import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ====== TOKEN VA VIP ID (hardcoded) ======
BOT_TOKEN = "8412266671:AAGiTKoaW-23t16eOzpFpkfs1x-UhVNkRLc"
VIP_ID = 7991544389

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ====== MEDIA VA ADMIN ======
users = set()
admins = set()
special_admins = set()
media_files = {}

# ====== MAJBURIY OBUNA ======
REQUIRED_CHANNELS = []
MIN_CHANNELS = 5
MAX_CHANNELS = 15

# ====== BOT SOZLAMALARI ======
settings = {
    "bot_name": "Anicrabuzbot",
    "start_text": "Salom! Botimizga xush kelibsiz!",
    "maintenance": False
}

# ====== FOYDALANUVCHI ROLI ======
def get_role(user_id):
    if user_id == VIP_ID:
        return "vip"
    elif user_id in special_admins:
        return "special"
    elif user_id in admins:
        return "admin"
    else:
        return "user"

# ====== ADMIN KANAL BOSHQAIRISH ======
@dp.message(lambda m: m.from_user.id in [VIP_ID] + list(special_admins))
async def admin_commands(message: types.Message):
    text = message.text
    if text.startswith("/addchannel "):
        ch = text.split("/addchannel ",1)[1].strip()
        if len(REQUIRED_CHANNELS) >= MAX_CHANNELS:
            await message.reply(f"❌ Maksimal kanal soni {MAX_CHANNELS}.")
            return
        if ch not in REQUIRED_CHANNELS:
            REQUIRED_CHANNELS.append(ch)
            await message.reply(f"✅ Kanal qo‘shildi: {ch}")
        else:
            await message.reply("❌ Bu kanal ro‘yxatda mavjud.")
    elif text.startswith("/delchannel "):
        ch = text.split("/delchannel ",1)[1].strip()
        if ch in REQUIRED_CHANNELS:
            REQUIRED_CHANNELS.remove(ch)
            await message.reply(f"🗑 Kanal o‘chirildi: {ch}")
        else:
            await message.reply("❌ Bu kanal ro‘yxatda mavjud emas.")
    elif text.startswith("/listchannels"):
        if REQUIRED_CHANNELS:
            await message.reply("📢 Majburiy kanallar:\n" + "\n".join(REQUIRED_CHANNELS))
        else:
            await message.reply("📂 Hozircha majburiy kanal yo‘q.")

# ====== OBUNA TEKSHIRISH ======
async def check_subscribe(user_id):
    count = 0
    for channel in REQUIRED_CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
            if member.status != "left":
                count += 1
        except:
            pass
    return count >= MIN_CHANNELS

# ====== START / KUTIB OLISH ======
@dp.message(CommandStart())
async def start(message: types.Message):
    user_id = message.from_user.id
    users.add(user_id)

    if settings["maintenance"] and user_id != VIP_ID:
        await message.answer("🛠 Bot texnik rejimda.")
        return

    if REQUIRED_CHANNELS:
        subscribed = await check_subscribe(user_id)
        if not subscribed:
            kb = InlineKeyboardBuilder()
            for ch in REQUIRED_CHANNELS:
                kb.button(text=f"📢 Kanalga obuna bo‘lish: {ch}", url=f"https://t.me/{ch[1:]}")
            await message.answer(f"❌ Botdan foydalanish uchun kamida {MIN_CHANNELS} kanallarga obuna bo‘ling:", reply_markup=kb.as_markup())
            return

    kb = InlineKeyboardBuilder()
    kb.button(text="📂 Media ro‘yxati", callback_data="media_menu")
    kb.button(text="🔍 Qidiruv", callback_data="search_media")
    kb.button(text="📊 Statistika", callback_data="stats")
    await message.answer(settings["start_text"], reply_markup=kb.as_markup())

# ====== MEDIA MENU ======
@dp.callback_query(lambda c: c.data=="media_menu")
async def media_menu(call: types.CallbackQuery):
    kb = InlineKeyboardBuilder()
    for name in media_files:
        kb.button(text=name, callback_data=f"media_{name}")
    await call.message.answer("📂 Media ro'yxati:", reply_markup=kb.as_markup())
    await call.answer()

@dp.callback_query(lambda c: c.data.startswith("media_"))
async def send_media(call: types.CallbackQuery):
    name = call.data.replace("media_","")
    if name in media_files:
        file_id = media_files[name]
        await call.message.answer_document(file_id)
    await call.answer()

# ====== FILE QO‘SHISH (Admin) ======
@dp.message(lambda m: m.document is not None)
async def add_file(message: types.Message):
    role = get_role(message.from_user.id)
    if role not in ["admin","special","vip"]:
        return

    file_name = message.document.file_name
    file_id = message.document.file_id
    media_files[file_name] = file_id
    await message.answer("Media qo‘shildi.")

# ====== STATISTIKA ======
@dp.callback_query(lambda c: c.data=="stats")
async def stats(call: types.CallbackQuery):
    role = get_role(call.from_user.id)
    if role in ["admin","special","vip"]:
        await call.message.answer(f"👥 Foydalanuvchilar soni: {len(users)}")
    await call.answer()

# ====== RUN BOT ======
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
