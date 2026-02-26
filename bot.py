import telebot
import requests
import time
import threading
from telebot import types

# 🔑 Твой токен
TOKEN = "8790363455:AAHUFHZZ1kApjMMRtdjImIfkabuMHWKrvKw"

bot = telebot.TeleBot(TOKEN)

# Словарь для хранения почт каждого пользователя
user_emails = {}

# Генерация случайной временной почты
def generate_email():
    r = requests.get("https://www.1secmail.com/api/v1/?action=genRandomMailbox&count=1")
    return r.json()[0]

# Проверка входящих писем для почты
def check_mail(email, chat_id):
    login, domain = email.split("@")
    while True:
        url = f"https://www.1secmail.com/api/v1/?action=getMessages&login={login}&domain={domain}"
        messages = requests.get(url).json()
        if messages:
            for msg in messages:
                bot.send_message(chat_id, f"📩 Новое письмо\nОт: {msg['from']}\nТема: {msg['subject']}")
            break
        time.sleep(15)  # проверяем каждые 15 секунд

# Команда /start
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📬 Создать почту", "📂 Мои почты")
    bot.send_message(message.chat.id, "Выбирай действие:", reply_markup=markup)

# Кнопка "Создать почту"
@bot.message_handler(func=lambda message: message.text == "📬 Создать почту")
def new_mail(message):
    email = generate_email()
    user_emails.setdefault(message.chat.id, []).append(email)
    bot.send_message(message.chat.id, f"✅ Почта создана:\n{email}")
    threading.Thread(target=check_mail, args=(email, message.chat.id)).start()

# Кнопка "Мои почты"
@bot.message_handler(func=lambda message: message.text == "📂 Мои почты")
def list_mails(message):
    mails = user_emails.get(message.chat.id, [])
    if not mails:
        bot.send_message(message.chat.id, "У тебя пока нет почт.")
    else:
        bot.send_message(message.chat.id, "Твои почты:\n" + "\n".join(mails))

# Запуск бота
bot.polling()
