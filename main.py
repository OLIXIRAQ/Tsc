import os
import random
import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

# جلب الرمز السري للبوت (Token) من متغيرات النظام للاسترشاد والأمان، أو وضعه مباشرة هنا
TOKEN = os.getenv("TOKEN", "ضع_الرمز_السري_هنا_إذا_لم_تستخدم_المتغيرات")

# مفتاح TMDB API لجلب الأفلام تلقائياً
TMDB_API_KEY = "c126d427d14d88e040f666f27b9148d2"

# معرّفات التصنيفات في موقع TMDB (Genres IDs)
GENRES = {
    "action": 28,
    "comedy": 35,
    "drama": 18,
    "horror": 27,
    "romance": 10749,
    "scifi": 878,
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
  """رسالة الترحيب وعرض أزرار التصنيفات عند إرسال /start"""
  user_name = update.effective_user.first_name
  welcome_text = (
      f"أهلاً بك يا {user_name} في بوت **روح السينما (TSC)** 🎬✨\n\nصالتك"
      " السينمائية الخاصة. اختر التصنيف الذي تفضل أن تشاهد ليلتك فيه:"
  )

  keyboard = [
      [
          InlineKeyboardButton("🔥 أكشن", callback_data="action"),
          InlineKeyboardButton("😂 كوميدي", callback_data="comedy"),
      ],
      [
          InlineKeyboardButton("🥺 دراما", callback_data="drama"),
          InlineKeyboardButton("😱 رعب", callback_data="horror"),
      ],
      [
          InlineKeyboardButton("❤️ رومانسي", callback_data="romance"),
          InlineKeyboardButton("🌌 خيال علمي", callback_data="scifi"),
      ],
  ]
  reply_markup = InlineKeyboardMarkup(keyboard)

  await update.message.reply_text(
      welcome_text, reply_markup=reply_markup, parse_mode="Markdown"
  )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
  """التعامل مع الضغط على الأزرار وجلب فيلم عشوائي من الإنترنت"""
  query = update.callback_query
  await query.answer()

  genre_key = query.data
  genre_id = GENRES.get(genre_key)

  # اختيار صفحة عشوائية لضمان تنوع الأفلام وعدم تكرارها
  page = random.randint(1, 5)
  url = f"https://api.themoviedb.org/3/discover/movie?api_key={TMDB_API_KEY}&with_genres={genre_id}&page={page}&sort_by=popularity.desc"

  try:
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
      data = response.json()
      movies = data.get("results", [])

      if movies:
        movie = random.choice(movies)
        title = movie.get("title", "اسم غير متوفر")
        overview = movie.get("overview", "لا توجد قصة متاحة حالياً.")
        vote_average = movie.get("vote_average", "N/A")
        release_date = movie.get("release_date", "غير معروف")[:4]
        poster_path = movie.get("poster_path")

        poster_url = (
            f"https://image.tmdb.org/t/p/w500{poster_path}"
            if poster_path
            else None
        )

        message_text = (
            f"🎬 **اسم الفيلم:** {title} ({release_date})\n⭐ **التقييم:**"
            f" {vote_average}/10\n\n📝 **الملخص التشويقي:**\n{overview}\n\n🍿"
            " *صُنعت هذه اللحظة في روح السينما (TSC)*"
        )

        if poster_url:
          await query.message.reply_photo(
              photo=poster_url, caption=message_text, parse_mode="Markdown"
          )
        else:
          await query.message.reply_text(message_text, parse_mode="Markdown")
      else:
        await query.message.reply_text(
            "عذراً، لم نجد أفلاماً لهذا التصنيف حالياً."
        )
    else:
      await query.message.reply_text(
          "حدث خطأ أثناء الاتصال بقاعدة بيانات الأفلام."
      )
  except Exception as e:
    await query.message.reply_text("عذراً، حدث خطأ في الاتصال بالشبكة.")


def main():
  # التحقق من وجود التوكن وتشغيل البوت
  bot_token = os.getenv("TOKEN", "8956160538:AAGbbDxFY1N27qyYHxaES8XkANXxwS_ydxwات")

  if bot_token == "8956160538:AAGbbDxFY1N27qyYHxaES8XkANXxwS_ydxwات":
    print(
        "تنبيه: يرجى وضع الرمز السري (Token) الخاص ببوتك داخل الكود أو في متغيرات"
        " النظام!"
    )

  application = ApplicationBuilder().token(bot_token).build()

  application.add_handler(CommandHandler("start", start))
  application.add_handler(CallbackQueryHandler(button_handler))

  print("Bot 'TSC' (روح السينما) is running...")
  application.run_polling()


if __name__ == "__main__":
  main()
