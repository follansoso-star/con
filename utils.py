# utils.py - نسخه نهایی بدون صفحه سیاه + استریم کامل
import yt_dlp
import os
import glob
from datetime import timedelta

def get_quality_keyboard():
    from telebot import types
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("360p", callback_data="q_360"),
        types.InlineKeyboardButton("720p", callback_data="q_720"),
        types.InlineKeyboardButton("1080p", callback_data="q_1080"),
        types.InlineKeyboardButton("بهترین کیفیت", callback_data="q_best"),
        types.InlineKeyboardButton("برگشت ↩", callback_data="back_main")
    )
    return markup

def back_button():
    from telebot import types
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("برگشت به منوی اصلی ↩", callback_data="back_main"))
    return markup

def download_video(url, chat_id, bot, quality="best"):
    try:
        msg = bot.send_message(chat_id, "در حال دانلود ویدیو...")

        format_str = {
            "360": "best[height<=360]/worst",
            "720": "best[height<=720]/best",
            "1080": "best[height<=1080]/best",
            "best": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        }.get(quality, "best")

        ydl_opts = {
            'format': format_str,
            'outtmpl': f'{chat_id}_%(id)s.%(ext)s',
            'merge_output_format': 'mp4',
            'noplaylist': True,
            'quiet': True,
            'postprocessors': [{
                'key': 'FFmpegMetadata',      # اضافه کردن متادیتا
            }],
            'remuxvideo': 'mp4',              # ← این خط صفحه سیاه رو کاملاً حل می‌کنه
            'fixup': 'detect_or_warn',        # ← تعمیر خودکار فایل
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'بدون عنوان')
            uploader = info.get('uploader', 'ناشناس')
            duration = info.get('duration', 0)
            views = info.get('view_count', 0)
            dur_str = str(timedelta(seconds=duration)) if duration else "نامشخص"

            bot.edit_message_text("در حال پردازش و آماده‌سازی ویدیو...", chat_id, msg.message_id)
            ydl.download([url])

            files = glob.glob(f"{chat_id}_*")
            if not files:
                bot.edit_message_text("دانلود ناموفق بود، دوباره تلاش کنید", chat_id, msg.message_id)
                return

            file_path = max(files, key=os.path.getsize)
            file_size = os.path.getsize(file_path) / (1024*1024)

            if file_size > 50:
                os.remove(file_path)
                bot.edit_message_text("حجم ویدیو بیشتر از ۵۰ مگابایت است!", chat_id, msg.message_id)
                return

            bot.edit_message_text("در حال ارسال ویدیو...", chat_id, msg.message_id)

            caption = f"""
{title}

آپلودکننده: {uploader}
مدت زمان: {dur_str}
کیفیت: {quality if quality != 'best' else 'بهترین موجود'}
حجم تقریبی: {file_size:.1f} مگابایت

دانلودر فونیکس
@PhoenixDownloaderBot
            """.strip()

            with open(file_path, 'rb') as video:
                bot.send_video(
                    chat_id=chat_id,
                    video=video,
                    caption=caption,
                    supports_streaming=True,
                    reply_markup=back_button()
                )

            os.remove(file_path)
            bot.delete_message(chat_id, msg.message_id)

    except Exception as e:
        try:
            bot.edit_message_text("مشکلی پیش آمد، دوباره تلاش کنید", chat_id, msg.message_id)
        except:
            pass

def download_audio(url, chat_id, bot):
    try:
        msg = bot.send_message(chat_id, "در حال استخراج صدا...")

        ydl_opts = {
            'format': 'bestaudio',
            'outtmpl': f'{chat_id}_%(id)s.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'آهنگ')
            uploader = info.get('uploader', 'ناشناس')

            bot.edit_message_text("در حال ارسال صدا...", chat_id, msg.message_id)
            ydl.download([url])

            audio_files = glob.glob(f"{chat_id}_*.mp3")
            if not audio_files:
                bot.edit_message_text("استخراج صدا ناموفق بود", chat_id, msg.message_id)
                return

            file_path = audio_files[0]

            caption = f"""
{title}

آپلودکننده: {uploader}
فرمت: MP3 • کیفیت 192kbps

دانلودر فونیکس
@PhoenixDownloaderBot
            """.strip()

            with open(file_path, 'rb') as audio:
                bot.send_audio(chat_id=chat_id, audio=audio, caption=caption, title=title, reply_markup=back_button())

            os.remove(file_path)
            bot.delete_message(chat_id, msg.message_id)

    except:
        bot.send_message(chat_id, "استخراج صدا ناموفق بود", reply_markup=back_button())

def get_info(url, chat_id, bot):
    try:
        msg = bot.send_message(chat_id, "در حال دریافت اطلاعات لینک...")

        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info = ydl.extract_info(url, download=False)

            title = info.get('title', 'نامشخص')
            uploader = info.get('uploader', 'نامشخص')
            duration = info.get('duration', 0)
            views = info.get('view_count', 0)
            upload_date = info.get('upload_date', 'نامشخص')
            if upload_date and len(upload_date) == 8:
                upload_date = f"{upload_date[6:]}/{upload_date[4:6]}/{upload_date[:4]}"

            dur_str = str(timedelta(seconds=duration)) if duration else "نامشخص"
            formats = info.get('formats', [])
            qualities = sorted(set([f.get('height') for f in formats if f.get('height')]), reverse=True)

            text = f"""
اطلاعات کامل ویدیو

عنوان: {title}
آپلودکننده: {uploader}
تاریخ آپلود: {upload_date}
مدت زمان: {dur_str}
تعداد بازدید: {views:,}
کیفیت‌های موجود: {', '.join([f"{q}p" for q in qualities if q]) or "نامشخص"}

لینک دریافت شده و آماده دانلود است
            """.strip()

            bot.edit_message_text(text, chat_id, msg.message_id, reply_markup=back_button())

    except:
        bot.edit_message_text("اطلاعات لینک در دسترس نیست یا لینک اشتباه است", chat_id, msg.message_id, reply_markup=back_button())
