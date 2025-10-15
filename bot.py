# bot.py - فایل اصلی بات
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import sqlite3
from datetime import datetime
import os

# Config - بعداً به فایل جدا منتقل می‌کنیم
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
WEBAPP_URL = "https://your-mini-app.com"  # بعداً تنظیم می‌کنیم
DATABASE_PATH = "game.db"

# لاگ ساده
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Database:
    """مدیریت دیتابیس - قابل توسعه"""
    
    def __init__(self):
        self.init_db()
    
    def init_db(self):
        """ایجاد جداول اولیه"""
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # جدول کاربران
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE,
                username TEXT,
                first_name TEXT,
                coins INTEGER DEFAULT 100,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول بازی‌ها (فعلاً ساده)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY,
                type TEXT,
                question TEXT,
                active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_user(self, telegram_id):
        """دریافت کاربر"""
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE telegram_id = ?', (telegram_id,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    def create_user(self, telegram_id, username, first_name):
        """ایجاد کاربر"""
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO users (telegram_id, username, first_name) 
                VALUES (?, ?, ?)
            ''', (telegram_id, username, first_name))
            conn.commit()
            logger.info(f"کاربر جدید: {first_name} ({telegram_id})")
        except sqlite3.IntegrityError:
            pass  # کاربر از قبل موجود
        finally:
            conn.close()

class GameLogic:
    """منطق بازی - قابل توسعه"""
    
    def __init__(self, db):
        self.db = db
    
    def get_user_stats(self, telegram_id):
        """آمار کاربر"""
        user = self.db.get_user(telegram_id)
        if not user:
            return None
        
        return {
            'coins': user[4],
            'username': user[2],
            'first_name': user[3]
        }

class TelegramBot:
    """مدیریت بات تلگرام"""
    
    def __init__(self):
        self.db = Database()
        self.game = GameLogic(self.db)
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """شروع بات"""
        user = update.effective_user
        
        # ایجاد کاربر در دیتابیس
        self.db.create_user(user.id, user.username, user.first_name)
        
        # دریافت آمار کاربر
        stats = self.game.get_user_stats(user.id)
        
        welcome_msg = f"""
🎯 **سلام {user.first_name}!**

به حدسیا خوش اومدی! 

💰 موجودی: {stats['coins']} سکه

**بازی‌های موجود:**
💵 قیمت دلار
🪙 بیت کوین
⚽ فوتبال

از دکمه‌های زیر استفاده کن:
"""
        
        # منوی اصلی
        keyboard = [
            [InlineKeyboardButton("🎮 شروع بازی", web_app=WebAppInfo(url=WEBAPP_URL))],
            [
                InlineKeyboardButton("💰 موجودی", callback_data="balance"),
                InlineKeyboardButton("🏆 آمار", callback_data="stats")
            ],
            [InlineKeyboardButton("❓ راهنما", callback_data="help")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if update.message:
            await update.message.reply_text(welcome_msg, reply_markup=reply_markup, parse_mode='Markdown')
        else:
            await update.callback_query.edit_message_text(welcome_msg, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """مدیریت دکمه‌ها"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        stats = self.game.get_user_stats(user_id)
        
        if query.data == "balance":
            text = f"""
💰 **موجودی شما**

🪙 سکه‌های فعلی: {stats['coins']}

💡 با بازی کردن سکه کسب کن!
"""
            keyboard = [[InlineKeyboardButton("🔙 منوی اصلی", callback_data="main_menu")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        
        elif query.data == "stats":
            text = f"""
📊 **آمار شما**

👤 نام: {stats['first_name']}
💰 سکه: {stats['coins']}
📅 عضو از: امروز!

🚀 بزودی آمار بیشتر!
"""
            keyboard = [[InlineKeyboardButton("🔙 منوی اصلی", callback_data="main_menu")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        
        elif query.data == "help":
            text = """
❓ **راهنمای حدسیا**

**نحوه بازی:**
1️⃣ دکمه "شروع بازی" رو بزن
2️⃣ یکی از بازی‌ها رو انتخاب کن  
3️⃣ پیش‌بینی‌ت رو ثبت کن
4️⃣ منتظر نتیجه باش!

**پشتیبانی:** @YourSupport
"""
            keyboard = [[InlineKeyboardButton("🔙 منوی اصلی", callback_data="main_menu")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        
        elif query.data == "main_menu":
            await self.start(update, context)
    
    def run(self):
        """اجرای بات"""
        app = Application.builder().token(BOT_TOKEN).build()
        
        # Handler ها
        app.add_handler(CommandHandler("start", self.start))
        app.add_handler(CallbackQueryHandler(self.button_handler))
        
        print("🤖 بات شروع شد!")
        print("برای توقف: Ctrl+C")
        
        # اجرا
        app.run_polling(allowed_updates=Update.ALL_TYPES)

# اجرای بات
if __name__ == '__main__':
    bot = TelegramBot()
    bot.run()