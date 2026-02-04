import logging
import subprocess
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# إعداد السجلات (Logging)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# الحصول على الرمز من المتغيرات البيئية (أفضل للأمان عند الرفع على GitHub)
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك! أنا بوت Sherlock المستضاف على Koyeb. أرسل لي أي اسم مستخدم (Username) وسأبحث عنه."
    )

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not TOKEN:
        await update.message.reply_text("خطأ: لم يتم ضبط TELEGRAM_BOT_TOKEN في إعدادات Koyeb.")
        return

    username = update.message.text.strip()
    
    if username.startswith('/'):
        return

    await update.message.reply_text(f"🔍 جاري البحث عن: {username}... يرجى الانتظار.")

    try:
        output_file = f"{username}.txt"
        # تشغيل Sherlock
        subprocess.run(
            ["sherlock", username, "--no-color", "--output", output_file],
            capture_output=True,
            text=True
        )

        if os.path.exists(output_file):
            with open(output_file, 'rb') as file:
                await update.message.reply_document(
                    document=file,
                    filename=output_file,
                    caption=f"✅ نتائج البحث عن {username}"
                )
            os.remove(output_file)
        else:
            await update.message.reply_text(f"❌ لم يتم العثور على نتائج لـ {username}.")

    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("⚠️ حدث خطأ أثناء البحث.")

if __name__ == '__main__':
    if not TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN environment variable is not set!")
        exit(1)
        
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler('start', start))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), search))
    
    print("البوت يعمل الآن على Koyeb...")
    application.run_polling()
