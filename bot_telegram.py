import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

from openai import OpenAI  # pakai OpenAI, bukan google.generativeai

# === Load .env ===
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# === Cek token (biar gampang debug) ===
if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN tidak ditemukan. Cek file .env kamu.")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY tidak ditemukan. Cek file .env kamu.")

# === Konfigurasi OpenAI (ChatGPT) ===
client = OpenAI(api_key=OPENAI_API_KEY)

# Pakai model ChatGPT via Responses API (disarankan untuk project baru)
# Bisa diganti ke "gpt-4.1" kalau mau yang lebih kuat. 
OPENAI_MODEL = "gpt-4.1-mini"

# === /start command ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_first = update.effective_user.first_name
    await update.message.reply_text(
        f"Halo {user_first}! 👋\n"
        "Saya bot Telegram yang terhubung ke ChatGPT (OpenAI).\n"
        "Kirim pesan apa saja, nanti saya jawab."
    )

# === Handler pesan teks ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text

    try:
        # Kirim teks user ke ChatGPT via Responses API
        response = client.responses.create(
            model=OPENAI_MODEL,
            input=user_message,
        )
        # Ambil teks jawaban
        reply = response.output_text

        await update.message.reply_text(reply)

    except Exception as e:
        print("Error dari OpenAI:", e)
        await update.message.reply_text(
            "⚠️ Maaf, terjadi kesalahan saat memproses permintaanmu."
        )

# === Main ===
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Daftar handler
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot Telegram + ChatGPT sedang berjalan...")
    app.run_polling()

if __name__ == "__main__":
    main()
