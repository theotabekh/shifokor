import logging
import google.generativeai as genai
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# === SOZLAMALAR ===
TELEGRAM_TOKEN = "8965956311:AAFRudXvB0rN294gcJmEMrBNP-wdovULRKk"
GEMINI_API_KEY = "AIzaSyBJpX0OYMgVxv8Rt8gf5DiFPYVlLUu9-58"

# Gemini sozlash
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

logging.basicConfig(level=logging.INFO)

BELGILAR = [
    "🧠 Bosh og'riq", "🌡️ Isitma", "💨 Yo'tal", "😷 Tomoq og'riq",
    "🫁 Qorin og'riq", "🤢 Ko'ngil aynish", "🦵 Bo'g'im og'riq", "🔋 Charchoq",
    "😮 Nafas qisilish", "💫 Bosh aylanish", "👁️ Ko'z og'riq", "🦴 Orqa og'riq",
    "❤️ Tez yurak urish", "🚽 Ich ketish", "🔴 Teri toshmasi"
]

def belgilar_klaviatura(tanlangan):
    tugmalar = []
    qator = []
    for i, belgi in enumerate(BELGILAR):
        matn = ("✅ " if belgi in tanlangan else "") + belgi
        qator.append(InlineKeyboardButton(matn, callback_data=f"belgi:{belgi}"))
        if len(qator) == 2:
            tugmalar.append(qator)
            qator = []
    if qator:
        tugmalar.append(qator)
    tugmalar.append([InlineKeyboardButton("✨ Tahlil qilish", callback_data="tahlil")])
    tugmalar.append([InlineKeyboardButton("🔄 Tozalash", callback_data="tozala")])
    return InlineKeyboardMarkup(tugmalar)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["belgilar"] = []
    matn = (
        "👋 Salom! Men *AI Shifokor* botiman 🩺\n\n"
        "Men sizning belgilaringizni tahlil qilib, maslahat beraman.\n\n"
        "⚠️ _Eslatma: Bu tibbiy tashxis emas. Aniq tashxis uchun shiforga murojaat qiling._\n\n"
        "Quyidagi belgilardan o'zingizda borlarini tanlang:"
    )
    await update.message.reply_text(
        matn,
        parse_mode="Markdown",
        reply_markup=belgilar_klaviatura([])
    )

async def tugma_bosildi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if "belgilar" not in context.user_data:
        context.user_data["belgilar"] = []

    tanlangan = context.user_data["belgilar"]

    if query.data.startswith("belgi:"):
        belgi = query.data.replace("belgi:", "")
        if belgi in tanlangan:
            tanlangan.remove(belgi)
        else:
            tanlangan.append(belgi)
        await query.edit_message_reply_markup(reply_markup=belgilar_klaviatura(tanlangan))

    elif query.data == "tozala":
        context.user_data["belgilar"] = []
        await query.edit_message_reply_markup(reply_markup=belgilar_klaviatura([]))

    elif query.data == "tahlil":
        if not tanlangan:
            await query.answer("⚠️ Kamida bitta belgi tanlang!", show_alert=True)
            return

        await query.edit_message_text("⏳ AI tahlil qilyapti, bir oz kuting...")

        prompt = (
            "Sen tajribali va mehribon o'zbek tilidagi shifokor yordamchisisisan.\n\n"
            f"Bemorning belgilari: {', '.join(tanlangan)}\n\n"
            "O'zbek tilida, oddiy va tushunarli qilib javob ber:\n\n"
            "🔍 EHTIMOLIY SABABLAR\n"
            "Eng ehtimoliy 2-3 kasallik (har birini qisqacha tushuntir)\n\n"
            "💊 TAVSIYALAR\n"
            "Nima qilish kerak, qanday dorilar yoki choralar\n\n"
            "🏥 SHIFORGA MUROJAAT\n"
            "Qachon va nima uchun shiforga borish shart\n\n"
            "⚠️ OGOHLANTIRISHLAR\n"
            "Nimalarga e'tibor berish kerak"
        )

        try:
            javob = model.generate_content(prompt)
            natija = javob.text

            xabar = (
                f"🩺 *AI Tahlili*\n\n"
                f"📋 Tanlangan belgilar: {', '.join(tanlangan)}\n\n"
                f"{natija}\n\n"
                "─────────────────\n"
                "⚠️ _Bu faqat ma'lumot uchun. Aniq tashxis uchun albatta shifokorga murojaat qiling._"
            )

            await query.message.reply_text(xabar, parse_mode="Markdown")
            await query.message.reply_text(
                "🔄 Qayta tahlil qilish uchun /start bosing",
            )
        except Exception as e:
            await query.message.reply_text(f"❌ Xato yuz berdi: {str(e)}\n\nQayta urinib ko'ring: /start")

async def matn_keldi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Boshlash uchun /start buyrug'ini yuboring!"
    )

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(tugma_bosildi))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, matn_keldi))
    print("✅ Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
