# 🎯 حدسیا - بازی پیش‌بینی قیمت تلگرام

پلتفرم پیش‌بینی قیمت با بات تلگرام و Mini App که کاربران می‌توانند روی قیمت دلار، بیت کوین و سایر موارد شرط ببندند.

## 📋 ویژگی‌ها

- 🤖 **بات تلگرام کامل** با منوهای تعاملی
- 📱 **Mini App** زیبا و ریسپانسیو 
- 💰 **سیستم سکه** و امتیازدهی
- 🎮 **بازی پیش‌بینی دلار** (فاز اول)
- 📊 **آمار و رنکینگ** کاربران
- 🗄️ **دیتابیس SQLite** برای ذخیره داده‌ها
- 🎨 **رابط کاربری فارسی** و زیبا
- ⚡ **قابلیت توسعه** برای بازی‌های جدید

## 🏗️ ساختار پروژه

```
hadssia-game/
├── bot/                     # Backend Python
│   ├── main.py             # بات اصلی تلگرام
│   ├── database.py         # مدیریت دیتابیس SQLite
│   ├── game_logic.py       # منطق بازی‌ها
│   ├── config.py           # تنظیمات پروژه
│   └── utils.py            # توابع کمکی
├── miniapp/                # Frontend Mini App
│   ├── index.html          # صفحه اصلی
│   ├── css/
│   │   ├── style.css       # استایل اصلی
│   │   └── components.css  # استایل کامپوننت‌ها
│   ├── js/
│   │   ├── app.js          # منطق اصلی
│   │   ├── games.js        # منطق بازی‌ها
│   │   └── utils.js        # توابع کمکی JS
│   └── assets/
├── requirements.txt        # وابستگی‌های Python
├── run.py                  # فایل اجرای اصلی
├── README.md              # این فایل
└── .gitignore            # فایل‌های نادیده گرفته شده
```

## 🚀 نصب و راه‌اندازی

### 1. نیازمندی‌ها

- Python 3.8 یا بالاتر
- pip (مدیر پکیج Python)
- Git
- نگروک (ngrok) برای تست محلی
- بات تلگرام

### 2. کلون کردن پروژه

```bash
git clone <repository-url>
cd hadssia-game
```

### 3. نصب وابستگی‌ها

```bash
# ایجاد محیط مجازی (اختیاری اما توصیه می‌شود)
python -m venv venv

# فعال‌سازی محیط مجازی
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# نصب وابستگی‌ها
pip install -r requirements.txt
```

### 4. تنظیم بات تلگرام

1. به [@BotFather](https://t.me/BotFather) در تلگرام پیام دهید
2. دستور `/newbot` را ارسال کنید
3. نام و نام کاربری برای بات انتخاب کنید
4. توکن بات را کپی کنید

### 5. تنظیم متغیرهای محیطی

فایل `.env` در ریشه پروژه ایجاد کنید:

```env
# توکن بات تلگرام (اجباری)
BOT_TOKEN=YOUR_BOT_TOKEN_HERE

# آدرس Mini App (برای ngrok)
WEBAPP_URL=https://your-ngrok-url.ngrok.io/miniapp/

# مسیر دیتابیس (اختیاری)
DATABASE_PATH=hadssia.db

# سطح لاگ (اختیاری)
LOG_LEVEL=INFO
```

### 6. راه‌اندازی Mini App

برای تست محلی، Mini App باید روی یک سرور وب اجرا شود:

```bash
# ترمینال اول: اجرای سرور HTTP ساده
cd miniapp
python -m http.server 8000
```

```bash
# ترمینال دوم: راه‌اندازی ngrok
ngrok http 8000
```

URL نگروک را در فایل `.env` قرار دهید.

### 7. تنظیم WebApp در بات

1. به [@BotFather](https://t.me/BotFather) بروید
2. دستور `/mybots` را ارسال کنید
3. بات خود را انتخاب کنید
4. روی "Bot Settings" کلیک کنید
5. روی "Menu Button" کلیک کنید
6. URL نگروک + `/miniapp/` را وارد کنید

### 8. اجرای بات

```bash
python run.py
```

## 🎮 نحوه استفاده

### برای کاربران

1. بات را در تلگرام پیدا کنید
2. دستور `/start` را ارسال کنید
3. 100 سکه هدیه دریافت کنید
4. روی "🎮 شروع بازی" کلیک کنید
5. بازی دلار را انتخاب کنید
6. پیش‌بینی کنید: بالا یا پایین؟
7. مقدار شرط را انتخاب کنید
8. منتظر نتیجه باشید!

### دستورات بات

- `/start` - شروع و دریافت منوی اصلی
- `/balance` - نمایش موجودی سکه
- `/stats` - نمایش آمار شخصی
- `/help` - راهنمای کامل بازی

### منوی اصلی

- 🎮 **شروع بازی** - باز کردن Mini App
- 💰 **موجودی من** - نمایش سکه‌های موجود  
- 📊 **آمار من** - نمایش آمار کامل
- 🏆 **رنکینگ** - نمایش برترین بازیکنان
- ❓ **راهنما** - راهنمای استفاده

## 🎯 قوانین بازی

### بازی دلار

- **مدت زمان**: هر دور 30 دقیقه
- **مقادیر شرط**: 10، 25، یا 50 سکه
- **ضریب برد**: 1.8 برابر (80% سود)
- **پیش‌بینی**: بالا/پایین نسبت به قیمت فعلی
- **نتیجه**: بعد از 30 دقیقه اعلام می‌شود

### سیستم امتیازدهی

- هر کاربر جدید 100 سکه شروع می‌کند
- با برد، سکه‌هات 1.8 برابر می‌شود
- با باخت، سکه‌های شرط بسته از دست می‌رود
- آمار کامل شامل تعداد بازی‌ها، برد/باخت و درصد موفقیت

## 🔧 تنظیمات پیشرفته

### تغییر تنظیمات بازی

فایل `bot/config.py` را ویرایش کنید:

```python
# تنظیمات بازی
DEFAULT_COINS = 100          # سکه اولیه
GAME_DURATION_MINUTES = 30   # مدت زمان بازی
BET_AMOUNTS = [10, 25, 50]   # مقادیر شرط
WIN_MULTIPLIER = 1.8         # ضریب برد
```

### تغییر پیام‌ها

پیام‌های فارسی در `config.py` قابل تغییر هستند:

```python
MESSAGES = {
    'welcome': """🎯 سلام به حدسیا خوش اومدی!
    # متن دلخواه...
    """,
    # سایر پیام‌ها...
}
```

### افزودن بازی جدید

1. در `game_logic.py` منطق بازی جدید را اضافه کنید
2. در `config.py` تنظیمات بازی جدید را تعریف کنید  
3. در `miniapp/index.html` کارت بازی جدید اضافه کنید
4. در `miniapp/js/games.js` منطق فرانت‌اند اضافه کنید

## 🐛 عیب‌یابی

### مشکلات رایج

**1. خطای "BOT_TOKEN not found"**
```bash
# بررسی کنید که فایل .env وجود دارد و توکن صحیح است
cat .env
```

**2. Mini App باز نمی‌شود**
```bash
# بررسی کنید که ngrok در حال اجرا است
curl https://your-ngrok-url.ngrok.io/miniapp/
```

**3. دیتابیس قفل شده**
```bash
# فایل دیتابیس را حذف کنید (داده‌ها پاک می‌شود)
rm hadssia.db
```

### لاگ‌ها

لاگ‌های بات در فایل `hadssia_bot.log` ذخیره می‌شوند:

```bash
tail -f hadssia_bot.log
```

### حالت دیباگ

برای فعال‌سازی حالت دیباگ:

```env
LOG_LEVEL=DEBUG
```

## 📊 مانیتورینگ

### آمار عملکرد

```python
# در Python shell
from bot.database import Database
db = Database()

# تعداد کاربران
users = db.get_connection().execute("SELECT COUNT(*) FROM users").fetchone()
print(f"Total users: {users[0]}")

# تعداد بازی‌ها
games = db.get_connection().execute("SELECT COUNT(*) FROM games").fetchone()
print(f"Total games: {games[0]}")
```

### بک‌آپ دیتابیس

```bash
# بک‌آپ
cp hadssia.db backup_$(date +%Y%m%d_%H%M%S).db

# بازیابی
cp backup_20231201_120000.db hadssia.db
```

## 🚀 استقرار تولید

### سرور لینوکس

```bash
# نصب Python و pip
sudo apt update
sudo apt install python3 python3-pip python3-venv

# کلون پروژه
git clone <repository-url>
cd hadssia-game

# نصب وابستگی‌ها
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# تنظیم متغیرهای محیطی
nano .env

# اجرا با systemd
sudo nano /etc/systemd/system/hadssia-bot.service
```

### فایل systemd:

```ini
[Unit]
Description=Hadssia Telegram Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/path/to/hadssia-game
Environment=PATH=/path/to/hadssia-game/venv/bin
ExecStart=/path/to/hadssia-game/venv/bin/python run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### استقرار Mini App

برای استقرار تولید، Mini App را روی یک CDN یا سرور وب قرار دهید:

```bash
# آپلود به سرور
rsync -av miniapp/ user@server:/var/www/miniapp/

# تنظیم Nginx
sudo nano /etc/nginx/sites-available/miniapp
```

## 🔒 امنیت

### بهترین شیوه‌ها

1. **هرگز توکن بات را عمومی نکنید**
2. **از HTTPS برای Mini App استفاده کنید**
3. **دسترسی‌های دیتابیس را محدود کنید**
4. **لاگ‌ها را مرتب بررسی کنید**

### تأیید هویت WebApp

برای اطمینان از امنیت، داده‌های WebApp را تأیید کنید:

```python
# در main.py
import hmac
import hashlib
from urllib.parse import unquote

def verify_webapp_data(data_string, bot_token):
    # پیاده‌سازی تأیید هویت تلگرام
    pass
```

## 🤝 مشارکت

### نحوه مشارکت

1. پروژه را Fork کنید
2. شاخه جدید ایجاد کنید (`git checkout -b feature/amazing-feature`)
3. تغییرات را Commit کنید (`git commit -m 'Add amazing feature'`)
4. به شاخه Push کنید (`git push origin feature/amazing-feature`)
5. Pull Request ایجاد کنید

### استانداردهای کد

- از PEP 8 برای Python پیروی کنید
- کامنت‌های فارسی برای توضیح منطق
- تست کردن قبل از ارسال
- بروزرسانی مستندات

## 📝 نسخه‌ها

### v1.0.0 (فعلی)
- بازی پیش‌بینی دلار
- بات تلگرام کامل
- Mini App ریسپانسیو
- سیستم سکه و امتیاز

### برنامه آینده
- بازی بیت کوین و طلا
- پیش‌بینی نتایج فوتبال  
- سیستم دعوت دوستان
- جوایز و مسابقات

## 📞 پشتیبانی

- 📧 **ایمیل**: your-email@example.com
- 🐛 **گزارش باگ**: [GitHub Issues](https://github.com/your-username/hadssia-game/issues)
- 💬 **گفتگو**: [Telegram Channel](https://t.me/your-channel)

## 📄 مجوز

این پروژه تحت مجوز MIT منتشر شده است. فایل [LICENSE](LICENSE) را برای جزئیات بیشتر مطالعه کنید.

---

**ساخته شده با ❤️ برای جامعه ایرانی**

🎯 حدسیا - جایی که پیش‌بینی، سرگرمی می‌شود!