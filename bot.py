
import os
import sqlite3
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = 301877181

db = sqlite3.connect("hisob.db", check_same_thread=False)
db.execute("""
CREATE TABLE IF NOT EXISTS winners (
    chat_id INTEGER,
    name TEXT,
    wins INTEGER DEFAULT 1,
    PRIMARY KEY (chat_id, name)
)
""")
db.commit()


async def is_admin(update):
    user = update.effective_user
    chat = update.effective_chat

    if user.id == OWNER_ID:
        return True

    if chat.type == "private":
        return False

    member = await chat.get_member(user.id)
    return member.status in ("administrator", "creator")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Assalomu alaykum! 🏆\n"
        "Uch Komanda Hisob Botiga xush kelibsiz!\n\n"
        "/golib Ism Familiya — g‘olibni yozish\n"
        "/statistika — guruh reytingi\n"
        "/yordam — yordam"
    )


async def golib(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update):
        await update.message.reply_text("❌ Faqat guruh adminlari natija kirita oladi.")
        return

    if not context.args:
        await update.message.reply_text(
            "Ism familiyani kiriting:\n/golib Ali Valiyev"
        )
        return

    name = " ".join(context.args).strip()
    chat_id = update.effective_chat.id

    db.execute("""
    INSERT INTO winners (chat_id, name, wins)
    VALUES (?, ?, 1)
    ON CONFLICT(chat_id, name)
    DO UPDATE SET wins = wins + 1
    """, (chat_id, name))
    db.commit()

    await update.message.reply_text(
        f"🏆 {name} g‘oliblar ro‘yxatiga qo‘shildi!"
    )


async def statistika(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    rows = db.execute("""
        SELECT name, wins FROM winners
        WHERE chat_id = ?
        ORDER BY wins DESC, name ASC
    """, (chat_id,)).fetchall()

    if not rows:
        await update.message.reply_text("Hozircha statistika mavjud emas.")
        return

    text = "🏆 G‘OLIBLAR STATISTIKASI\n\n"
    for i, (name, wins) in enumerate(rows, 1):
        text += f"{i}. {name} — {wins} ta g‘alaba\n"

    await update.message.reply_text(text)


async def yordam(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 Buyruqlar:\n"
        "/golib Ism Familiya — g‘olibni kiritish\n"
        "/statistika — reytingni ko‘rish\n"
        "/start — boshlash"
    )


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("golib", golib))
    app.add_handler(CommandHandler("statistika", statistika))
    app.add_handler(CommandHandler("yordam", yordam))
    app.run_polling()


if __name__ == "__main__":
    main()
