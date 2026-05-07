"""
╔══════════════════════════════════════════════════════════╗
║           BOT YASASH ZAKAZ BOTI - Python                ║
║  O'zbek / Rus tilli | Telegram Bot API (polling)        ║
╚══════════════════════════════════════════════════════════╝

O'rnatish:
  pip install pyTelegramBotAPI requests

Ishga tushirish:
  python zakaz_bot.py
"""

import telebot
from telebot import types
import requests
import os

# ═══════════════════════════════════════════
#   SOZLAMALAR — bu yerlarni o'zgartiring!
# ═══════════════════════════════════════════
BOT_TOKEN  = "8698235844:AAHXEl-aM7jQQ8zCUgHBzolK545BM6zKVS8"
ADMIN_ID   = 8698235844

# ═══════════════════════════════════════════
#   PORTFOLIO MA'LUMOTLARI
# ═══════════════════════════════════════════
PORTFOLIO = [
    {
        "name": "🛒 ShopBot",
        "desc_uz": "Onlayn do'kon uchun Telegram bot. Mahsulot katalogi, savat, to'lov.",
        "desc_ru": "Telegram-бот для интернет-магазина. Каталог, корзина, оплата.",
        "price": "1 500 000 so'm"
    },
    {
        "name": "📞 SupportBot",
        "desc_uz": "Mijozlarga 24/7 yordam boti. Savol-javob, operator bilan bog'lanish.",
        "desc_ru": "Бот поддержки клиентов 24/7. Вопросы, ответы, связь с оператором.",
        "price": "2 000 000 so'm"
    },
    {
        "name": "📝 FormBot",
        "desc_uz": "Ro'yxatdan o'tish va anketa boti. Ma'lumot yig'ish, Excel eksport.",
        "desc_ru": "Бот регистрации и анкетирования. Сбор данных, экспорт в Excel.",
        "price": "800 000 so'm"
    },
    {
        "name": "🚚 DeliveryBot",
        "desc_uz": "Yetkazib berish xizmati boti. Buyurtma, manzil, kuryer holati.",
        "desc_ru": "Бот службы доставки. Заказ, адрес, статус курьера.",
        "price": "2 500 000 so'm"
    },
]

# ═══════════════════════════════════════════

bot = telebot.TeleBot(BOT_TOKEN)

# Foydalanuvchi holatlari
user_states = {}
user_data   = {}
user_lang   = {}

# Holat konstantalari
STATE_LANG       = "lang"
STATE_MENU       = "menu"
STATE_NAME       = "name"
STATE_PHONE      = "phone"
STATE_CITY       = "city"
STATE_BOT_TYPE   = "bot_type"
STATE_BUDGET     = "budget"
STATE_DEADLINE   = "deadline"
STATE_FILE       = "file"
STATE_CONFIRM    = "confirm"
STATE_PORTFOLIO  = "portfolio"


def txt(uz, ru, uid):
    return uz if user_lang.get(uid) == "uz" else ru


def lang_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add("🇺🇿 O'zbek", "🇷🇺 Русский")
    return kb


def menu_keyboard(uid):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    if user_lang.get(uid) == "uz":
        kb.add("📦 Zakaz berish")
        kb.add("🗂 Portfolio", "📞 Bog'lanish")
    else:
        kb.add("📦 Оформить заказ")
        kb.add("🗂 Портфолио", "📞 Контакты")
    return kb


def skip_keyboard(uid):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add(txt("⏭ O'tkazib yuborish", "⏭ Пропустить", uid))
    return kb


def confirm_keyboard(uid):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add(
        txt("✅ Yuborish", "✅ Отправить", uid),
        txt("✏️ Qayta kiritish", "✏️ Заново", uid)
    )
    return kb


# ─────────────────────────────────────────
#   /start
# ─────────────────────────────────────────
@bot.message_handler(commands=["start"])
def start(msg):
    uid = msg.chat.id
    user_states[uid] = STATE_LANG
    user_data[uid]   = {}
    bot.send_message(
        uid,
        "🌐 Tilni tanlang / Выберите язык:",
        reply_markup=lang_keyboard()
    )


# ─────────────────────────────────────────
#   Til tanlash
# ─────────────────────────────────────────
@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_LANG)
def choose_lang(msg):
    uid = msg.chat.id
    if "O'zbek" in msg.text:
        user_lang[uid] = "uz"
    elif "Русский" in msg.text:
        user_lang[uid] = "ru"
    else:
        bot.send_message(uid, "Iltimos, tugmadan tanlang / Пожалуйста, выберите кнопку.",
                         reply_markup=lang_keyboard())
        return

    user_states[uid] = STATE_MENU
    greeting = txt(
        "Assalomu alaykum! 👋\nBiz <b>Bot Yasash Xizmati</b>ni taqdim etamiz.\n\nQuyidagi bo'limlardan birini tanlang:",
        "Здравствуйте! 👋\nМы предлагаем <b>услуги разработки ботов</b>.\n\nВыберите один из разделов:",
        uid
    )
    bot.send_message(uid, greeting, parse_mode="HTML", reply_markup=menu_keyboard(uid))


# ─────────────────────────────────────────
#   Asosiy menyu
# ─────────────────────────────────────────
@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_MENU)
def menu_handler(msg):
    uid = msg.chat.id
    t   = msg.text

    if "Zakaz" in t or "заказ" in t.lower():
        user_states[uid] = STATE_NAME
        user_data[uid]   = {}
        bot.send_message(
            uid,
            txt("📝 Ismingiz va familiyangizni kiriting:",
                "📝 Введите ваше имя и фамилию:", uid),
            reply_markup=types.ReplyKeyboardRemove()
        )

    elif "Portfolio" in t or "Портфолио" in t:
        show_portfolio(uid)

    elif "Bog'lanish" in t or "Контакт" in t:
        bot.send_message(
            uid,
            txt(
                "📞 <b>Aloqa ma'lumotlari:</b>\n\n👤 Mas'ul: @admin_username\n📱 Telefon: +998 90 000 00 00\n🕐 Ish vaqti: 9:00 – 18:00",
                "📞 <b>Контактная информация:</b>\n\n👤 Ответственный: @admin_username\n📱 Телефон: +998 90 000 00 00\n🕐 Рабочие часы: 9:00 – 18:00",
                uid
            ),
            parse_mode="HTML",
            reply_markup=menu_keyboard(uid)
        )
    else:
        bot.send_message(uid,
                         txt("Iltimos, menyudan tanlang.", "Пожалуйста, выберите из меню.", uid),
                         reply_markup=menu_keyboard(uid))


def show_portfolio(uid):
    user_states[uid] = STATE_PORTFOLIO
    bot.send_message(
        uid,
        txt("🗂 <b>Bizning loyihalarimiz:</b>", "🗂 <b>Наши проекты:</b>", uid),
        parse_mode="HTML"
    )
    for p in PORTFOLIO:
        desc = p["desc_uz"] if user_lang.get(uid) == "uz" else p["desc_ru"]
        bot.send_message(
            uid,
            f"{p['name']}\n{desc}\n💰 {p['price']}",
        )

    user_states[uid] = STATE_MENU
    bot.send_message(
        uid,
        txt("Zakaz berish uchun asosiy menyuga qayting.", "Вернитесь в главное меню для оформления заказа.", uid),
        reply_markup=menu_keyboard(uid)
    )


# ─────────────────────────────────────────
#   Zakaz jarayoni
# ─────────────────────────────────────────
@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_NAME)
def get_name(msg):
    uid = msg.chat.id
    user_data[uid]["name"] = msg.text.strip()
    user_states[uid] = STATE_PHONE
    bot.send_message(
        uid,
        txt("📱 Telefon raqamingizni kiriting (masalan: +998901234567):",
            "📱 Введите ваш номер телефона (например: +998901234567):", uid)
    )


@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_PHONE)
def get_phone(msg):
    uid = msg.chat.id
    user_data[uid]["phone"] = msg.text.strip()
    user_states[uid] = STATE_CITY
    bot.send_message(
        uid,
        txt("🏙 Shahar / manzilni kiriting:",
            "🏙 Введите ваш город / адрес:", uid)
    )


@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_CITY)
def get_city(msg):
    uid = msg.chat.id
    user_data[uid]["city"] = msg.text.strip()
    user_states[uid] = STATE_BOT_TYPE
    bot.send_message(
        uid,
        txt("🤖 Qanday bot kerak? Qisqacha tavsiflang (maqsadi, funksiyalari):",
            "🤖 Какой бот вам нужен? Опишите кратко (цель, функции):", uid)
    )


@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_BOT_TYPE)
def get_bot_type(msg):
    uid = msg.chat.id
    user_data[uid]["bot_type"] = msg.text.strip()
    user_states[uid] = STATE_BUDGET
    bot.send_message(
        uid,
        txt("💰 Taxminiy byudjetingiz? (masalan: 1 000 000 so'm):",
            "💰 Ваш примерный бюджет? (например: 1 000 000 сум):", uid)
    )


@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_BUDGET)
def get_budget(msg):
    uid = msg.chat.id
    user_data[uid]["budget"] = msg.text.strip()
    user_states[uid] = STATE_DEADLINE
    bot.send_message(
        uid,
        txt("📅 Muddat (deadline) bormi? Kiriting yoki o'tkazib yuboring:",
            "📅 Есть дедлайн? Укажите или пропустите:", uid),
        reply_markup=skip_keyboard(uid)
    )


@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_DEADLINE)
def get_deadline(msg):
    uid = msg.chat.id
    skip_words = ["o'tkazib", "пропустить", "skip"]
    if any(w in msg.text.lower() for w in skip_words):
        user_data[uid]["deadline"] = txt("Ko'rsatilmagan", "Не указан", uid)
    else:
        user_data[uid]["deadline"] = msg.text.strip()
    user_states[uid] = STATE_FILE
    bot.send_message(
        uid,
        txt("📎 Qo'shimcha fayl yoki rasm yuklang (bриف, eskiz va h.k.). O'tkazib yuborish mumkin:",
            "📎 Прикрепите файл или фото (ТЗ, эскиз и т.д.). Можно пропустить:", uid),
        reply_markup=skip_keyboard(uid)
    )


@bot.message_handler(
    content_types=["document", "photo"],
    func=lambda m: user_states.get(m.chat.id) == STATE_FILE
)
def get_file(msg):
    uid = msg.chat.id
    if msg.content_type == "photo":
        file_id = msg.photo[-1].file_id
        user_data[uid]["file_id"]   = file_id
        user_data[uid]["file_type"] = "photo"
    else:
        user_data[uid]["file_id"]   = msg.document.file_id
        user_data[uid]["file_type"] = "document"
        user_data[uid]["file_name"] = msg.document.file_name
    proceed_to_confirm(uid)


@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_FILE)
def skip_file(msg):
    uid = msg.chat.id
    user_data[uid]["file_id"] = None
    proceed_to_confirm(uid)


def proceed_to_confirm(uid):
    d = user_data[uid]
    user_states[uid] = STATE_CONFIRM
    summary = txt(
        f"📋 <b>Zakaz xulosasi:</b>\n\n"
        f"👤 Ism: {d.get('name','-')}\n"
        f"📱 Telefon: {d.get('phone','-')}\n"
        f"🏙 Shahar: {d.get('city','-')}\n"
        f"🤖 Bot turi: {d.get('bot_type','-')}\n"
        f"💰 Byudjet: {d.get('budget','-')}\n"
        f"📅 Muddat: {d.get('deadline','-')}\n"
        f"📎 Fayl: {'Yuklangan ✅' if d.get('file_id') else 'Yo'q'}",

        f"📋 <b>Сводка заказа:</b>\n\n"
        f"👤 Имя: {d.get('name','-')}\n"
        f"📱 Телефон: {d.get('phone','-')}\n"
        f"🏙 Город: {d.get('city','-')}\n"
        f"🤖 Тип бота: {d.get('bot_type','-')}\n"
        f"💰 Бюджет: {d.get('budget','-')}\n"
        f"📅 Дедлайн: {d.get('deadline','-')}\n"
        f"📎 Файл: {'Прикреплён ✅' if d.get('file_id') else 'Нет'}",
        uid
    )
    bot.send_message(uid, summary, parse_mode="HTML", reply_markup=confirm_keyboard(uid))


# ─────────────────────────────────────────
#   Tasdiqlash
# ─────────────────────────────────────────
@bot.message_handler(func=lambda m: user_states.get(m.chat.id) == STATE_CONFIRM)
def confirm(msg):
    uid = msg.chat.id
    t   = msg.text

    if "Yuborish" in t or "Отправить" in t:
        send_to_admin(uid)
        send_confirm_to_user(uid)
        user_states[uid] = STATE_MENU
        bot.send_message(
            uid,
            txt("✅ Zakaringiz qabul qilindi! Tez orada siz bilan bog'lanamiz. 🚀",
                "✅ Ваш заказ принят! Свяжемся с вами в ближайшее время. 🚀", uid),
            reply_markup=menu_keyboard(uid)
        )
        user_data[uid] = {}

    elif "Qayta" in t or "Заново" in t:
        user_states[uid] = STATE_NAME
        user_data[uid]   = {}
        bot.send_message(
            uid,
            txt("📝 Ismingizni qayta kiriting:", "📝 Введите ваше имя заново:", uid),
            reply_markup=types.ReplyKeyboardRemove()
        )
    else:
        bot.send_message(uid,
                         txt("Iltimos, tugmadan tanlang.", "Пожалуйста, выберите кнопку.", uid),
                         reply_markup=confirm_keyboard(uid))


def send_to_admin(uid):
    d = user_data[uid]
    text = (
        f"🔔 <b>YANGI ZAKAZ!</b>\n\n"
        f"👤 Ism: {d.get('name','-')}\n"
        f"📱 Telefon: {d.get('phone','-')}\n"
        f"🏙 Shahar: {d.get('city','-')}\n"
        f"🤖 Bot turi: {d.get('bot_type','-')}\n"
        f"💰 Byudjet: {d.get('budget','-')}\n"
        f"📅 Muddat: {d.get('deadline','-')}\n"
        f"🆔 User ID: <code>{uid}</code>"
    )
    bot.send_message(ADMIN_ID, text, parse_mode="HTML")

    if d.get("file_id"):
        if d.get("file_type") == "photo":
            bot.send_photo(ADMIN_ID, d["file_id"], caption="📎 Mijoz yuklaган rasm")
        else:
            bot.send_document(ADMIN_ID, d["file_id"],
                              caption=f"📎 Fayl: {d.get('file_name','fayl')}")


def send_confirm_to_user(uid):
    bot.send_message(
        uid,
        txt(
            "📨 Zakaringiz bizga yetib keldi!\n\n"
            "⏳ Ko'rib chiqish vaqti: <b>1-2 ish kuni</b>\n"
            "📞 Aloqa uchun: @admin_username",

            "📨 Ваш заказ получен!\n\n"
            "⏳ Время рассмотрения: <b>1-2 рабочих дня</b>\n"
            "📞 Для связи: @admin_username",
            uid
        ),
        parse_mode="HTML"
    )


# ─────────────────────────────────────────
#   Botni ishga tushirish
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("✅ Bot ishga tushdi!")
    print("Toxtatish uchun: Ctrl + C")
    bot.infinity_polling()
