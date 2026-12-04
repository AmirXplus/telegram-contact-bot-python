# language: Python 3.11 | file: bot.py | runtime: pyTelegramBotAPI | target: Linux/Windows

import telebot
import sqlite3
import threading
import time
from datetime import datetime
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = "9144843397:AAGCCFgTtygzIgCj0VwELkUJp0ZRLhdXwvQ"
OWNER_ID  = 7549513123

bot = telebot.TeleBot(BOT_TOKEN)

# ─── DB ───────────────────────────────────────────────────────────────────────

def db_connect():
    conn = sqlite3.connect("bot.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def db_init():
    conn = db_connect()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            first_name  TEXT,
            last_name   TEXT,
            username    TEXT,
            bio         TEXT,
            label       TEXT DEFAULT '',
            msg_count   INTEGER DEFAULT 0,
            is_blocked  INTEGER DEFAULT 0,
            first_seen  TEXT,
            last_seen   TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER,
            direction   TEXT,
            content     TEXT,
            timestamp   TEXT
        )
    """)
    conn.commit()
    conn.close()

def upsert_user(user, bio=None):
    conn = db_connect()
    c = conn.cursor()
    now = datetime.now().isoformat()
    existing = c.execute("SELECT * FROM users WHERE user_id=?", (user.id,)).fetchone()
    if existing:
        c.execute("""
            UPDATE users SET first_name=?, last_name=?, username=?, last_seen=?
            WHERE user_id=?
        """, (user.first_name, user.last_name, user.username, now, user.id))
        if bio:
            c.execute("UPDATE users SET bio=? WHERE user_id=?", (bio, user.id))
    else:
        c.execute("""
            INSERT INTO users
                (user_id, first_name, last_name, username, bio, label, msg_count, is_blocked, first_seen, last_seen)
            VALUES (?, ?, ?, ?, ?, '', 0, 0, ?, ?)
        """, (user.id, user.first_name, user.last_name, user.username, bio or "", now, now))
    conn.commit()
    conn.close()

def increment_msg_count(user_id):
    conn = db_connect()
    conn.execute("UPDATE users SET msg_count = msg_count + 1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = db_connect()
    row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    return row

def set_blocked(user_id, state: int):
    conn = db_connect()
    conn.execute("UPDATE users SET is_blocked=? WHERE user_id=?", (state, user_id))
    conn.commit()
    conn.close()

def is_blocked(user_id):
    row = get_user(user_id)
    return bool(row and row["is_blocked"])

def save_message(user_id, direction, content):
    conn = db_connect()
    conn.execute("""
        INSERT INTO messages (user_id, direction, content, timestamp)
        VALUES (?, ?, ?, ?)
    """, (user_id, direction, content, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def set_label(user_id, label: str):
    conn = db_connect()
    conn.execute("UPDATE users SET label=? WHERE user_id=?", (label, user_id))
    conn.commit()
    conn.close()

def get_stats():
    conn = db_connect()
    total   = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    blocked = conn.execute("SELECT COUNT(*) FROM users WHERE is_blocked=1").fetchone()[0]
    msgs    = conn.execute("SELECT COUNT(*) FROM messages WHERE direction='in'").fetchone()[0]
    top     = conn.execute("""
        SELECT user_id, first_name, username, msg_count
        FROM users ORDER BY msg_count DESC LIMIT 1
    """).fetchone()
    conn.close()
    return total, blocked, msgs, top

def get_history(user_id, limit=20):
    conn = db_connect()
    rows = conn.execute("""
        SELECT direction, content, timestamp FROM messages
        WHERE user_id=? ORDER BY id DESC LIMIT ?
    """, (user_id, limit)).fetchall()
    conn.close()
    return list(reversed(rows))

def find_user_by_username(username: str):
    username = username.lstrip("@")
    conn = db_connect()
    row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    conn.close()
    return row

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def fmt_dt(iso_str):
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%Y/%m/%d  %H:%M")
    except:
        return iso_str

def fetch_bio(user_id):
    try:
        chat = bot.get_chat(user_id)
        return chat.bio or "—"
    except:
        return "—"

def build_owner_keyboard(user_id):
    blocked = is_blocked(user_id)
    markup  = InlineKeyboardMarkup(row_width=3)
    block_btn = InlineKeyboardButton(
        "🔴 بلاک" if not blocked else "🟢 آنبلاک",
        callback_data=f"{'block' if not blocked else 'unblock'}:{user_id}"
    )
    reply_btn   = InlineKeyboardButton("🔵 پاسخ",    callback_data=f"reply:{user_id}")
    info_btn    = InlineKeyboardButton("🟡 پروفایل", callback_data=f"info:{user_id}")
    label_btn   = InlineKeyboardButton("🏷 لیبل",    callback_data=f"label:{user_id}")
    history_btn = InlineKeyboardButton("📜 تاریخچه", callback_data=f"history:{user_id}")
    markup.add(block_btn, reply_btn, info_btn)
    markup.add(label_btn, history_btn)
    return markup

def format_user_info(row, incoming_msg):
    name     = f"{row['first_name'] or ''} {row['last_name'] or ''}".strip() or "—"
    username = f"@{row['username']}" if row['username'] else "—"
    label    = f"🏷 <b>لیبل:</b> {row['label']}\n" if row['label'] else ""
    return (
        f"📩 <b>پیام جدید</b>\n\n"
        f"👤 <b>نام:</b> {name}\n"
        f"🔖 <b>یوزرنیم:</b> {username}\n"
        f"🆔 <b>آیدی عددی:</b> <code>{row['user_id']}</code>\n"
        f"📝 <b>بیو:</b> {row['bio'] or '—'}\n"
        f"{label}"
        f"📊 <b>تعداد پیام‌ها:</b> {row['msg_count']}\n"
        f"🕐 <b>اولین بازدید:</b> {fmt_dt(row['first_seen'])}\n"
        f"🕑 <b>آخرین فعالیت:</b> {fmt_dt(row['last_seen'])}\n\n"
        f"💬 <b>پیام:</b>\n{incoming_msg}"
    )

# ─── STATE ────────────────────────────────────────────────────────────────────

waiting_msg        = {}   # user_id -> True
owner_reply_target = {}   # OWNER_ID -> target_user_id
owner_label_target = {}   # OWNER_ID -> target_user_id

# ─── USER HANDLERS ────────────────────────────────────────────────────────────

@bot.message_handler(commands=["start"])
def handle_start(message):
    uid = message.from_user.id
    if uid == OWNER_ID:
        bot.send_message(uid, "👋 خوش اومدی امیر. ربات آماده‌ست.")
        return

    bio = fetch_bio(uid)
    upsert_user(message.from_user, bio)

    if is_blocked(uid):
        bot.send_message(uid, "⛔ شما بلاک شده‌اید و امکان ارسال پیام ندارید.")
        return

    waiting_msg[uid] = True
    bot.send_message(uid, "👋 سلام! پیامت رو بنویس تا برام ارسال بشه.")

@bot.message_handler(func=lambda m: m.from_user.id != OWNER_ID and m.from_user.id in waiting_msg)
def handle_user_message(message):
    uid = message.from_user.id

    if is_blocked(uid):
        bot.send_message(uid, "⛔ شما بلاک شده‌اید و امکان ارسال پیام ندارید.")
        return

    bio = fetch_bio(uid)
    upsert_user(message.from_user, bio)
    increment_msg_count(uid)
    save_message(uid, "in", message.text or "[non-text]")

    row    = get_user(uid)
    info   = format_user_info(row, message.text or "[پیام غیرمتنی]")
    markup = build_owner_keyboard(uid)

    bot.send_message(OWNER_ID, info, parse_mode="HTML", reply_markup=markup)
    bot.send_message(uid, "✅ پیامت فرستاده شد. منتظر پاسخ باش.")
    waiting_msg.pop(uid, None)

# ─── OWNER COMMANDS ───────────────────────────────────────────────────────────

@bot.message_handler(commands=["block"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_block(message):
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "استفاده: /block [user_id]")
        return
    target = int(parts[1])
    set_blocked(target, 1)
    bot.reply_to(message, f"✅ کاربر {target} بلاک شد.")
    try:
        bot.send_message(target, "⛔ توسط امیر بلاک شدید.")
    except:
        pass

@bot.message_handler(commands=["unblock"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_unblock(message):
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "استفاده: /unblock [user_id]")
        return
    target = int(parts[1])
    set_blocked(target, 0)
    bot.reply_to(message, f"✅ کاربر {target} آنبلاک شد.")
    try:
        bot.send_message(target, "✅ بلاک شما برداشته شد. می‌تونی دوباره پیام بدی.")
    except:
        pass

@bot.message_handler(commands=["msg"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_msg(message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        bot.reply_to(message, "استفاده: /msg [user_id] [متن]")
        return
    target = int(parts[1])
    text   = parts[2]
    try:
        bot.send_message(target, f"📨 پیام از امیر:\n\n{text}")
        save_message(target, "out", text)
        bot.reply_to(message, "✅ پیام ارسال شد.")
    except Exception as e:
        bot.reply_to(message, f"❌ خطا: {e}")

@bot.message_handler(commands=["stats"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_stats(message):
    total, blocked, msgs, top = get_stats()
    if top:
        top_name = top["first_name"] or "—"
        top_user = f"@{top['username']}" if top["username"] else f"ID: {top['user_id']}"
        top_line = f"🏆 <b>فعال‌ترین کاربر:</b> {top_name} ({top_user}) — {top['msg_count']} پیام"
    else:
        top_line = "🏆 <b>فعال‌ترین کاربر:</b> —"

    text = (
        f"📊 <b>آمار ربات</b>\n\n"
        f"👥 <b>کل کاربرها:</b> {total}\n"
        f"⛔ <b>بلاک‌شده‌ها:</b> {blocked}\n"
        f"📨 <b>کل پیام‌های دریافتی:</b> {msgs}\n"
        f"{top_line}"
    )
    bot.reply_to(message, text, parse_mode="HTML")

@bot.message_handler(commands=["find"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_find(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "استفاده: /find @username یا /find [user_id]")
        return

    query = parts[1].strip()
    if query.isdigit():
        row = get_user(int(query))
    else:
        row = find_user_by_username(query)

    if not row:
        bot.reply_to(message, "❌ کاربری پیدا نشد.")
        return

    name     = f"{row['first_name'] or ''} {row['last_name'] or ''}".strip() or "—"
    username = f"@{row['username']}" if row['username'] else "—"
    label    = row['label'] or "—"
    text = (
        f"🔍 <b>نتیجه جستجو</b>\n\n"
        f"👤 <b>نام:</b> {name}\n"
        f"🔖 <b>یوزرنیم:</b> {username}\n"
        f"🆔 <b>آیدی:</b> <code>{row['user_id']}</code>\n"
        f"📝 <b>بیو:</b> {row['bio'] or '—'}\n"
        f"🏷 <b>لیبل:</b> {label}\n"
        f"📊 <b>تعداد پیام:</b> {row['msg_count']}\n"
        f"🚫 <b>وضعیت:</b> {'⛔ بلاک' if row['is_blocked'] else '✅ آزاد'}\n"
        f"🕐 <b>اولین بازدید:</b> {fmt_dt(row['first_seen'])}\n"
        f"🕑 <b>آخرین فعالیت:</b> {fmt_dt(row['last_seen'])}"
    )
    bot.reply_to(message, text, parse_mode="HTML", reply_markup=build_owner_keyboard(row["user_id"]))

@bot.message_handler(commands=["history"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_history(message):
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "استفاده: /history [user_id]")
        return
    _send_history(message.chat.id, int(parts[1]))

@bot.message_handler(commands=["backup"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_backup(message):
    try:
        with open("bot.db", "rb") as f:
            bot.send_document(
                OWNER_ID, f,
                caption=f"📦 بکاپ دستی — {datetime.now().strftime('%Y/%m/%d  %H:%M')}"
            )
    except Exception as e:
        bot.reply_to(message, f"❌ خطا: {e}")

@bot.message_handler(commands=["label"], func=lambda m: m.from_user.id == OWNER_ID)
def cmd_label(message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        bot.reply_to(message, "استفاده: /label [user_id] [متن لیبل]")
        return
    target = int(parts[1])
    label  = parts[2]
    set_label(target, label)
    bot.reply_to(message, f"✅ لیبل «{label}» برای کاربر {target} ثبت شد.")

# ─── OWNER REPLY / LABEL STATE ────────────────────────────────────────────────

@bot.message_handler(func=lambda m: m.from_user.id == OWNER_ID and OWNER_ID in owner_label_target)
def handle_owner_label(message):
    target = owner_label_target.pop(OWNER_ID, None)
    if not target:
        return
    set_label(target, message.text.strip())
    bot.reply_to(message, f"✅ لیبل «{message.text.strip()}» ثبت شد.")

@bot.message_handler(func=lambda m: m.from_user.id == OWNER_ID and OWNER_ID in owner_reply_target)
def handle_owner_reply(message):
    target = owner_reply_target.pop(OWNER_ID, None)
    if not target:
        return
    try:
        bot.send_message(target, f"📨 پیام از امیر:\n\n{message.text}")
        save_message(target, "out", message.text)
        bot.reply_to(message, "✅ پیام ارسال شد.")
    except Exception as e:
        bot.reply_to(message, f"❌ خطا در ارسال: {e}")

# ─── HELPER: SEND HISTORY ─────────────────────────────────────────────────────

def _send_history(chat_id, user_id):
    rows = get_history(user_id)
    if not rows:
        bot.send_message(chat_id, "❌ هیچ پیامی یافت نشد.")
        return

    row  = get_user(user_id)
    name = f"{row['first_name'] or ''} {row['last_name'] or ''}".strip() if row else str(user_id)
    lines = [f"📜 <b>تاریخچه مکالمه با {name}</b>\n"]

    for m in rows:
        arrow   = "📥" if m["direction"] == "in" else "📤"
        sender  = "کاربر" if m["direction"] == "in" else "امیر"
        content = m["content"] or "[non-text]"
        lines.append(f"{arrow} <b>{sender}</b> [{fmt_dt(m['timestamp'])}]\n{content}\n")

    text = "\n".join(lines)
    # تلگرام حداکثر ۴۰۹۶ کاراکتر — اگه بیشتر شد، تقسیم می‌کنیم
    if len(text) <= 4096:
        bot.send_message(chat_id, text, parse_mode="HTML")
    else:
        for i in range(0, len(text), 4096):
            bot.send_message(chat_id, text[i:i+4096], parse_mode="HTML")

# ─── CALLBACKS ────────────────────────────────────────────────────────────────

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data   = call.data
    parts  = data.split(":")
    action = parts[0]
    uid    = int(parts[1]) if len(parts) > 1 else None

    if action == "block":
        set_blocked(uid, 1)
        try:
            bot.send_message(uid, "⛔ توسط امیر بلاک شدید.")
        except:
            pass
        bot.edit_message_reply_markup(
            call.message.chat.id, call.message.message_id,
            reply_markup=build_owner_keyboard(uid)
        )
        bot.answer_callback_query(call.id, "✅ بلاک شد.")

    elif action == "unblock":
        set_blocked(uid, 0)
        try:
            bot.send_message(uid, "✅ بلاک شما برداشته شد.")
        except:
            pass
        bot.edit_message_reply_markup(
            call.message.chat.id, call.message.message_id,
            reply_markup=build_owner_keyboard(uid)
        )
        bot.answer_callback_query(call.id, "✅ آنبلاک شد.")

    elif action == "reply":
        owner_reply_target[OWNER_ID] = uid
        bot.send_message(OWNER_ID, f"✏️ پیامت رو بنویس تا برای کاربر {uid} ارسال بشه:")
        bot.answer_callback_query(call.id)

    elif action == "info":
        row = get_user(uid)
        if row:
            name     = f"{row['first_name'] or ''} {row['last_name'] or ''}".strip() or "—"
            label    = row['label'] or "—"
            text = (
                f"👤 <b>پروفایل کاربر</b>\n\n"
                f"<b>نام:</b> {name}\n"
                f"<b>یوزرنیم:</b> @{row['username'] or '—'}\n"
                f"<b>آیدی:</b> <code>{row['user_id']}</code>\n"
                f"<b>بیو:</b> {row['bio'] or '—'}\n"
                f"<b>لیبل:</b> {label}\n"
                f"<b>تعداد پیام:</b> {row['msg_count']}\n"
                f"<b>وضعیت:</b> {'⛔ بلاک' if row['is_blocked'] else '✅ آزاد'}\n"
                f"<b>اولین بازدید:</b> {fmt_dt(row['first_seen'])}\n"
                f"<b>آخرین بازدید:</b> {fmt_dt(row['last_seen'])}"
            )
            bot.send_message(OWNER_ID, text, parse_mode="HTML")
        bot.answer_callback_query(call.id)

    elif action == "label":
        owner_label_target[OWNER_ID] = uid
        bot.send_message(OWNER_ID, f"🏷 لیبل جدید برای کاربر {uid} رو بنویس:")
        bot.answer_callback_query(call.id)

    elif action == "history":
        _send_history(call.message.chat.id, uid)
        bot.answer_callback_query(call.id)

# ─── 24H DB SENDER ────────────────────────────────────────────────────────────

def send_db_daily():
    while True:
        time.sleep(86400)
        try:
            with open("bot.db", "rb") as f:
                bot.send_document(
                    OWNER_ID, f,
                    caption=f"📦 بکاپ دیتابیس — {datetime.now().strftime('%Y/%m/%d  %H:%M')}"
                )
        except Exception as e:
            bot.send_message(OWNER_ID, f"❌ خطا در ارسال دیتابیس: {e}")

# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    db_init()
    threading.Thread(target=send_db_daily, daemon=True).start()
    print("bot running...")
    bot.infinity_polling(timeout=30, long_polling_timeout=20)