import sqlite3
import os
import logging
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CallbackQueryHandler, CommandHandler, filters

# TOKEN របស់ Telegram Bot 
TOKEN = "8857229710:AAGsI-9cvdBfPOkZnwSchJQPIFilhcui7cc"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- Flask Server សម្រាប់ទប់កុំឱ្យ Glitch Sleep ---
app_web = Flask('')

@app_web.route('/')
def home():
    return "🤖 Telegram Bot is running 24/7 on Glitch!"

def run_web():
    app_web.run(host='0.0.0.0', port=3000)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

# --- ផ្នែក Database Setup ---
def init_db():
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (telegram_id INTEGER PRIMARY KEY, balance REAL DEFAULT 0.0)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS iid_history (iid TEXT PRIMARY KEY, telegram_id INTEGER, status TEXT, cid TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS saved_messages (message_id INTEGER, telegram_id INTEGER)''')
    conn.commit()
    conn.close()

init_db()

def get_user_balance(telegram_id):
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT balance FROM users WHERE telegram_id = ?", (telegram_id,))
    row = cursor.fetchone()
    if not row:
        cursor.execute("INSERT INTO users (telegram_id, balance) VALUES (?, ?)", (telegram_id, 0.0))
        conn.commit()
        balance = 0.0
    else:
        balance = row[0]
    conn.close()
    return balance

# --- Handlers ---
def get_reply_keyboard():
    keyboard = [[KeyboardButton("🔄 Restart")]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    balance = get_user_balance(user_id)
    keyboard = [
        [InlineKeyboardButton("💰 ឆែកសមតុល្យ", callback_data="check_balance")],
        [InlineKeyboardButton("💳 បញ្ចូលទឹកប្រាក់", callback_data="topup_menu")],
        [InlineKeyboardButton("📋 តារាងតម្លៃ", callback_data="pricing_menu")]
    ]
    await update.message.reply_text(
        f"🤖 **ស្វាគមន៍មកកាន់ Microsoft Activation Bot!**\n\n👤 ID: `{user_id}`\n💵 សមតុល្យ: `${balance:.2f}`",
        reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown"
    )
    await update.message.reply_text("👇 ចុច Restart ដើម្បីចាប់ផ្តើមថ្មី៖", reply_markup=get_reply_keyboard())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "home":
        await start(update, context)

async def handle_text_commands(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "🔄 Restart":
        await start(update, context)

# --- Run Bot & Web Server ---
if __name__ == '__main__':
    keep_alive()
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT, handle_text_commands))
    print("🤖 Telegram Bot កំពុងដំណើរការលើ Glitch...")
    application.run_polling()
