# Telegram Contact Bot — Python

A private Telegram inbox bot built with Python, `pyTelegramBotAPI` and SQLite.

[🇺🇸 English](#-english) | [🇮🇷 فارسی](#-فارسی)

---

## 🇺🇸 English

### 📌 Overview

Telegram Contact Bot is a private messaging inbox for a Telegram bot owner.

Users start the bot and submit a message. The owner receives the message together with the sender's available profile information and can reply directly through Telegram. User records and message history are stored locally in SQLite.

### ✨ Features

- Private Contact Inbox — Receive messages sent to the bot.
- User Profiles — Store Telegram ID, name, username, bio and activity timestamps.
- Message History — Keep incoming and outgoing text-message records.
- Owner Replies — Reply to a user from the owner account.
- User Blocking — Block and unblock users.
- Labels — Assign a custom label to a user.
- User Search — Find users by numeric ID or username.
- Statistics — View user totals, blocked users, incoming-message totals and the most active user.
- Conversation History — Review the latest 20 stored messages.
- Manual Backup — Send the local SQLite database to the owner.

### 🛠️ Tech Stack

| Technology | Purpose |
| --- | --- |
| Python 3.11+ | Application logic |
| pyTelegramBotAPI | Telegram Bot API integration |
| SQLite | Local persistent storage |

### 📁 Project Structure

```text
telegram-contact-bot-python/
├── bot.py
├── requirements.txt
├── .gitignore
└── README.md
```

### 🚀 Getting Started

#### 1. Clone the repository

```bash
git clone https://github.com/AmirXplus/telegram-contact-bot-python.git
cd telegram-contact-bot-python
```

#### 2. Install dependencies

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the package:

```bash
pip install -r requirements.txt
```

#### 3. Configure the bot

Open `bot.py` and configure the following values:

```python
BOT_TOKEN = "YOUR_BOT_TOKEN"
OWNER_ID = 123456789
```

- `BOT_TOKEN`: Token created with Telegram's BotFather.
- `OWNER_ID`: Numeric Telegram user ID of the bot owner.

**Important:** Never commit a real bot token, credentials, or a personal database to a public repository. If a token has been exposed, revoke it and create a replacement.

#### 4. Run

```bash
python bot.py
```

The bot creates `bot.db` automatically when the database initialization function runs.

### 🤖 Owner Commands

| Command | Description |
| --- | --- |
| `/start` | Show the owner welcome message and command list |
| `/stats` | Display bot statistics |
| `/find <id or @username>` | Find a registered user |
| `/history <user_id>` | Show the latest 20 messages |
| `/msg <user_id> <text>` | Send a text message to a user |
| `/block <user_id>` | Block a user |
| `/unblock <user_id>` | Unblock a user |
| `/label <user_id> <text>` | Set a user label |
| `/backup` | Send the SQLite database to the owner |

The owner can also use the inline buttons attached to incoming-message notifications to block/unblock a user, reply, view a profile, set a label and view message history.

### 🗄️ Database

SQLite is stored in `bot.db`. The application initializes the `users` and `messages` tables. The database includes user profile fields, block status, message counters, timestamps and message direction (`in` / `out`).

### ⚙️ Notes and Limitations

- This version runs as a Python process and must remain running to receive updates.
- The supplied implementation stores its configuration values in `bot.py`; move secrets to environment variables before using it in a production deployment.
- Message content is stored as text. Non-text Telegram messages are represented by a placeholder in the supplied implementation; media forwarding is not documented as a supported feature.
- The manual backup command sends the local `bot.db` file to the owner.

### 🔒 Security

- Keep `BOT_TOKEN` private.
- Do not upload `bot.db`; it may contain user identifiers and private message content.
- Restrict access to the machine and files running the bot.
- Only the configured owner ID should be used for administrative actions.

### 🤝 Contributing

Contributions, suggestions and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Open a Pull Request.

### 📄 License

Choose and add a license file before publishing. No license is implied by this README.

---

## 🇮🇷 فارسی

### 📌 درباره پروژه

Telegram Contact Bot یک صندوق پیام خصوصی برای مالک ربات تلگرام است.

کاربر پس از اجرای دستور `/start` می‌تواند پیام خود را برای ربات ارسال کند. پیام همراه با اطلاعات پروفایل در دسترس فرستنده برای مالک ارسال می‌شود و مالک می‌تواند از طریق خود تلگرام پاسخ دهد. اطلاعات کاربران و تاریخچه پیام‌ها در دیتابیس محلی SQLite ذخیره می‌شوند.

### ✨ امکانات

- صندوق پیام خصوصی — دریافت پیام‌های کاربران از طریق ربات.
- پروفایل کاربران — ذخیره آیدی عددی، نام، یوزرنیم، بیو و زمان فعالیت.
- تاریخچه پیام‌ها — ذخیره پیام‌های ورودی و خروجی متنی.
- پاسخ مالک — پاسخ‌دادن مستقیم به کاربر از طریق حساب مالک.
- مدیریت بلاک — مسدودسازی و آزادسازی کاربران.
- لیبل — اختصاص برچسب دلخواه به کاربران.
- جست‌وجوی کاربر — جست‌وجو با آیدی عددی یا یوزرنیم.
- آمار — نمایش تعداد کاربران، کاربران بلاک‌شده، پیام‌های دریافتی و فعال‌ترین کاربر.
- تاریخچه گفتگو — مشاهده ۲۰ پیام ذخیره‌شده اخیر.
- بکاپ دستی — ارسال فایل دیتابیس SQLite برای مالک.

### 🛠️ تکنولوژی‌ها

| تکنولوژی | کاربرد |
| --- | --- |
| Python 3.11+ | منطق اصلی برنامه |
| pyTelegramBotAPI | ارتباط با Telegram Bot API |
| SQLite | ذخیره‌سازی محلی و دائمی اطلاعات |

### 🚀 راه‌اندازی

ابتدا Python را نصب و مخزن را دریافت کنید:

```bash
git clone https://github.com/AmirXplus/telegram-contact-bot-python.git
cd telegram-contact-bot-python
python -m venv .venv
pip install -r requirements.txt
```

سپس محیط مجازی را فعال کنید و مقادیر `BOT_TOKEN` و `OWNER_ID` را در `bot.py` تنظیم کنید. در نهایت:

```bash
python bot.py
```

**نکته امنیتی:** توکن واقعی ربات و فایل `bot.db` را در مخزن عمومی قرار ندهید.

### 📄 مجوز

پیش از انتشار عمومی، فایل License مناسب را به مخزن اضافه کنید. این README به‌تنهایی مجوزی برای استفاده یا بازتوزیع کد ایجاد نمی‌کند.

---

Developed with care by [AmirXplus](https://github.com/AmirXplus)

[GitHub](https://github.com/AmirXplus)
