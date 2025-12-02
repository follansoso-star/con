import telebot
from telebot import types
from config import TOKEN, WELCOME_TEXT
from utils import download_video, download_audio, get_info, get_quality_keyboard, back_button

bot = telebot.TeleBot(TOKEN)
user_data = {}

def main_menu():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("دانلود ویدیو با کیفیت دلخواه", callback_data="mode_video"),
        types.InlineKeyboardButton("استخراج صدا از ویدیو", callback_data="mode_audio"),
        types.InlineKeyboardButton("اطلاعات کامل لینک", callback_data="mode_info")
    )
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    name = message.from_user.first_name
    text = WELCOME_TEXT.format(name=name)
    bot.send_message(message.chat.id, text, reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    chat_id = call.message.chat.id

    if call.data == "back_main":
        bot.edit_message_text("برگشت به منوی اصلی", chat_id, call.message.message_id, reply_markup=main_menu())
        if chat_id in user_data:
            del user_data[chat_id]
        return

    if call.data == "mode_video":
        msg = bot.edit_message_text("لینک ویدیو را ارسال کنید:", chat_id, call.message.message_id)
        user_data[chat_id] = {"mode": "video"}
    elif call.data == "mode_audio":
        msg = bot.edit_message_text("لینک ویدیو را برای استخراج صدا ارسال کنید:", chat_id, call.message.message_id)
        user_data[chat_id] = {"mode": "audio"}
    elif call.data == "mode_info":
        msg = bot.edit_message_text("لینک را ارسال کنید تا اطلاعات کامل آن را ببینید:", chat_id, call.message.message_id)
        user_data[chat_id] = {"mode": "info"}

    elif call.data.startswith("q_"):
        if chat_id not in user_data or user_data[chat_id].get("mode") != "video":
            return
        quality = call.data.split("_")[1]
        url = user_data[chat_id]["url"]
        bot.delete_message(chat_id, call.message.message_id)
        download_video(url, chat_id, bot, quality)

@bot.message_handler(func=lambda m: True)
def handle_message(message):
    chat_id = message.chat.id
    url = message.text.strip()

    if "http" not in url:
        bot.reply_to(message, "لطفاً یک لینک معتبر ارسال کنید", reply_markup=back_button())
        return

    if chat_id not in user_data:
        bot.reply_to(message, "لطفاً ابتدا از منو گزینه مورد نظر را انتخاب کنید", reply_markup=main_menu())
        return

    mode = user_data[chat_id]["mode"]

    if mode == "video":
        user_data[chat_id]["url"] = url
        bot.reply_to(message, "کیفیت مورد نظر را انتخاب کنید:", reply_markup=get_quality_keyboard())
    elif mode == "audio":
        download_audio(url, chat_id, bot)
        del user_data[chat_id]
    elif mode == "info":
        get_info(url, chat_id, bot)
        del user_data[chat_id]

print("دانلودر فونیکس نسخه نهایی ۲۰۲۵ فعال شد!")
bot.infinity_polling()
