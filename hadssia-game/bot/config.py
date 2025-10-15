import os
from typing import Dict, Any

class Config:
    # Bot Configuration
    BOT_TOKEN = os.getenv('8275816322:AAH1SFtimic0tG7oZDsC5xjqvaSYv-9xApc')
    
    # Database Configuration
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'hadssia.db')
    
    # Web App Configuration
    WEBAPP_URL = os.getenv('WEBAPP_URL', 'https://your-ngrok-url.ngrok.io/miniapp/')
    
    # Game Configuration
    DEFAULT_COINS = 100
    GAME_DURATION_MINUTES = 30
    
    # Betting Configuration
    BET_AMOUNTS = [10, 25, 50]
    WIN_MULTIPLIER = 1.8
    
    # Mock Price Configuration
    MOCK_PRICES = {
        'dollar': {
            'current': 110500,
            'change_range': (-2000, 2000),
            'update_interval': 30  # minutes
        },
        'bitcoin': {
            'current': 43000,
            'change_range': (-2000, 2000),
            'update_interval': 30
        },
        'gold': {
            'current': 2100,
            'change_range': (-50, 50),
            'update_interval': 30
        }
    }
    
    # Messages Configuration (Persian)
    MESSAGES = {
        'welcome': """🎯 سلام به حدسیا خوش اومدی!

🎮 اینجا می‌تونی روی قیمت دلار، بیت کوین و موارد دیگه پیش‌بینی کنی و سکه ببری!

💰 موجودی اولیه: {coins} سکه

برای شروع روی دکمه "🎮 شروع بازی" بزن!""",
        
        'balance': """💰 موجودی شما: {coins} سکه

📊 آمار شما:
🎮 کل بازی‌ها: {total_games}
🏆 برد: {won_games}
💎 کل برنده شده: {total_winnings} سکه
📈 درصد برد: {win_rate}%""",
        
        'stats': """📊 آمار کامل شما:

👤 نام کاربری: @{username}
💰 موجودی فعلی: {coins} سکه
🎮 کل بازی‌ها: {total_games}
🏆 بازی‌های برده: {won_games}
💸 بازی‌های باخته: {lost_games}
💎 کل برنده شده: {total_winnings} سکه
📈 درصد برد: {win_rate}%
📅 عضو از: {join_date}""",
        
        'help': """❓ راهنمای حدسیا

🎮 نحوه بازی:
• روی دکمه "🎮 شروع بازی" بزن
• بازی دلخواهت رو انتخاب کن
• مقدار سکه شرط رو مشخص کن
• پیش‌بینی کن: بالا یا پایین؟
• منتظر نتیجه باش و سکه ببر!

💰 سیستم سکه:
• هر کاربر با 100 سکه شروع می‌کنه
• با برد، سکه‌هات 1.8 برابر میشه
• با باخت، سکه‌های شرط بسته رو از دست میدی

⏰ زمان‌بندی:
• هر بازی 30 دقیقه طول می‌کشه
• می‌تونی تا آخرین لحظه شرط ببندی
• نتیجه بعد از پایان زمان اعلام میشه

🎯 بازی‌های موجود:
• 💵 دلار آمریکا (فعال)
• ₿ بیت کوین (بزودی)
• 🥇 طلا (بزودی)
• ⚽ فوتبال (بزودی)""",
        
        'no_coins': "😔 سکه کافی نداری! برای شارژ سکه از منوی اصلی استفاده کن.",
        
        'game_not_found': "❌ بازی فعالی پیدا نشد. لطفاً بعداً تلاش کن.",
        
        'prediction_exists': "⚠️ شما قبلاً در این بازی شرط بسته‌اید!",
        
        'prediction_success': """✅ پیش‌بینی شما ثبت شد!

🎯 بازی: {game_title}
💰 شرط: {coins_bet} سکه
📈 پیش‌بینی: {prediction}
⏰ زمان باقی‌مانده: {time_left}

موفق باشید! 🍀""",
        
        'game_ended': """🎉 بازی تمام شد!

📊 نتیجه نهایی:
🎯 بازی: {game_title}
📈 تغییر قیمت: {price_change}
🏆 نتیجه: {result}

{winners_text}""",
        
        'you_won': "🎉 تبریک! شما برنده شدید و {coins_won} سکه بردید!",
        
        'you_lost': "😔 متاسفانه باختید. بهتر شانس دفعه بعد!",
        
        'coming_soon': "🔜 این بخش بزودی فعال می‌شود!",
    }
    
    # Keyboard Buttons (Persian)
    KEYBOARDS = {
        'main_menu': [
            [{"text": "🎮 شروع بازی", "web_app": {"url": WEBAPP_URL}}],
            [{"text": "💰 موجودی من", "callback_data": "balance"}, 
             {"text": "📊 آمار من", "callback_data": "stats"}],
            [{"text": "💎 شارژ سکه", "callback_data": "charge"}, 
             {"text": "💸 برداشت", "callback_data": "withdraw"}],
            [{"text": "🏆 رنکینگ", "callback_data": "ranking"}, 
             {"text": "❓ راهنما", "callback_data": "help"}]
        ]
    }
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # API Configuration
    API_TIMEOUT = 30
    MAX_RETRIES = 3
    
    @classmethod
    def get_message(cls, key: str, **kwargs) -> str:
        """Get formatted message by key"""
        message = cls.MESSAGES.get(key, f"Message '{key}' not found")
        try:
            return message.format(**kwargs)
        except KeyError as e:
            return f"Error formatting message '{key}': missing {e}"
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate configuration"""
        if cls.BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
            return False
        
        if not cls.WEBAPP_URL or 'your-ngrok-url' in cls.WEBAPP_URL:
            return False
            
        return True
    
    @classmethod
    def update_webapp_url(cls, url: str):
        """Update WebApp URL (useful for ngrok)"""
        cls.WEBAPP_URL = url
        cls.KEYBOARDS['main_menu'][0][0]['web_app']['url'] = url