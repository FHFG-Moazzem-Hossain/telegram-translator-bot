"""
🤖 Telegram Bengali Translation Bot
যেকোনো ইংরেজি মেসেজ ফরওয়ার্ড করুন → বাংলায় অনুবাদ পাবেন
Cloud (Koyeb) এর জন্য তৈরি
"""

import logging
import os
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes
from googletrans import Translator

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

translator = Translator()

# ✅ Koyeb-এ Environment Variable থেকে Token আসবে (নিরাপদ)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌟 *বাংলা অনুবাদ বট চালু হয়েছে!*\n\n"
        "📌 *ব্যবহার পদ্ধতি:*\n"
        "• যেকোনো ইংরেজি নিউজ মেসেজ এখানে ফরওয়ার্ড করুন\n"
        "• অথবা সরাসরি ইংরেজি টাইপ করুন\n"
        "• আমি সাথে সাথে বাংলায় অনুবাদ করে দেবো ✅\n\n"
        "🔹 /help — সাহায্য দেখুন",
        parse_mode='Markdown'
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *সাহায্য:*\n\n"
        "1️⃣ যেকোনো ইংরেজি নিউজ চ্যানেল থেকে মেসেজ *ফরওয়ার্ড* করুন এই বটে\n"
        "2️⃣ বট স্বয়ংক্রিয়ভাবে বাংলায় অনুবাদ করবে\n"
        "3️⃣ শুধু ইংরেজি টেক্সট টাইপ করলেও কাজ করবে\n\n"
        "⚡ *Google Translate* ব্যবহার করা হচ্ছে — সম্পূর্ণ বিনামূল্যে!",
        parse_mode='Markdown'
    )


async def translate_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or update.message.caption

    if not text or len(text.strip()) < 3:
        return

    try:
        detected = translator.detect(text)

        if detected.lang == 'bn':
            await update.message.reply_text("✅ এই মেসেজটি ইতোমধ্যে বাংলায় আছে।")
            return

        result = translator.translate(text, dest='bn')
        translated_text = result.text
        lang_name = get_language_name(detected.lang)

        response = (
            f"🌐 *{lang_name} → বাংলা অনুবাদ:*\n\n"
            f"{translated_text}"
        )

        await update.message.reply_text(response, parse_mode='Markdown')
        logger.info(f"Translated from {detected.lang} to Bengali")

    except Exception as e:
        logger.error(f"Translation error: {e}")
        await update.message.reply_text(
            "❌ অনুবাদ করতে সমস্যা হয়েছে। একটু পরে আবার চেষ্টা করুন।"
        )


def get_language_name(lang_code: str) -> str:
    languages = {
        'en': 'ইংরেজি', 'ar': 'আরবি', 'hi': 'হিন্দি',
        'ur': 'উর্দু', 'fr': 'ফরাসি', 'de': 'জার্মান',
        'es': 'স্প্যানিশ', 'zh-cn': 'চীনা', 'ja': 'জাপানি',
        'ko': 'কোরিয়ান', 'ru': 'রাশিয়ান', 'tr': 'তুর্কি',
    }
    return languages.get(lang_code, f'{lang_code.upper()} ভাষা')


def main():
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN পাওয়া যায়নি! Environment Variable সেট করুন।")
        return

    print("🤖 Telegram Translation Bot চালু হচ্ছে...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate_message))
    app.add_handler(MessageHandler(filters.CAPTION & ~filters.COMMAND, translate_message))

    print("✅ বট চালু! ফরওয়ার্ড করলেই বাংলায় অনুবাদ হবে।")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
