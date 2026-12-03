# ==========================================
# TELEGRAM WELCOME & ADMIN MANAGER BOT
# Owner ID: 8289191009
# Python 3.10+
# ==========================================

import json
import re
import logging
from pathlib import Path

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    WebAppInfo
)

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# ============== BOT CONFIG ==============

BOT_TOKEN = "8880465521:AAESdBfGZ6pvvj6rDpgTubKQuQPcNodIHhI"

OWNER_ID = 8289191009

SETTINGS_FILE = "bot_settings.json"
USERS_FILE = "bot_users.json"

logging.basicConfig(level=logging.INFO)

# ============== DEFAULT SETTINGS ==============

DEFAULT = {
    "owner": OWNER_ID,
    "admins": [],
    "welcome": (
        "🎉 Welcome to EasyIncomezBot!\n\n"
        "🚀 এখানে সহজ কিছু কাজ সম্পন্ন করে রিওয়ার্ড অর্জন করুন।\n\n"
        "✨ যা যা করতে পারবেন:\n"
        "📺 Ads দেখুন এবং পয়েন্ট অর্জন করুন\n"
        "✅ বিভিন্ন Task সম্পূর্ণ করে Reward নিন\n"
        "👥 বন্ধুদের Invite করে অতিরিক্ত Reward পান\n"
        "💳 নির্দিষ্ট ব্যালেন্স হলে Withdrawal Request করুন\n\n"
        "🔥 আপনার সময়কে কাজে লাগান, Task Complete করুন "
        "এবং Reward সংগ্রহ করুন!\n\n"
        "👇 শুরু করতে নিচের বাটনে ক্লিক করুন।\n\n"
        "💙 EasyIncomezBot\n"
        "⚡ Watch • Task • Earn"
    ),
    "banner": "",
    "buttons": {
        "app": ["🚀 Open App", "", True],
        "channel": ["📢 Channel", "", True],
        "support": ["💬 Support", "", True],
        "group": ["👥 Group", "", True],
        "reviews": ["⭐ Reviews", "", True]
    }
}


def load_file(filename, default):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


settings = load_file(SETTINGS_FILE, DEFAULT)
users = load_file(USERS_FILE, [])

pending = {}


def save_settings():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=4)


def save_users():
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)


def is_owner(uid):
    return uid == settings["owner"]


def is_admin(uid):
    return is_owner(uid) or uid in settings["admins"]


# ============== USER MENU ==============

def user_keyboard(uid):

    b = settings["buttons"]
    rows = []

    app = b["app"]

    if app[2] and app[1]:
        rows.append([
            InlineKeyboardButton(
                app[0],
                web_app=WebAppInfo(url=app[1])
            )
        ])

    for pair in [
        ("channel", "support"),
        ("group", "reviews")
    ]:
        row = []

        for key in pair:
            item = b[key]

            if item[2] and item[1]:
                row.append(
                    InlineKeyboardButton(
                        item[0],
                        url=item[1]
                    )
                )

        if row:
            rows.append(row)

    if is_admin(uid):
        rows.append([
            InlineKeyboardButton(
                "⚙️ Admin Panel",
                callback_data="admin"
            )
        ])

    return InlineKeyboardMarkup(rows)


async def send_start(message, uid):

    banner = settings.get("banner", "")
    text = settings["welcome"]

    if banner:
        text = f"{banner}\n\n{text}"

    await message.reply_text(
        text,
        reply_markup=user_keyboard(uid),
        disable_web_page_preview=True
    )


# ============== START ==============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    uid = update.effective_user.id

    if uid not in users:
        users.append(uid)
        save_users()

    await send_start(
        update.effective_message,
        uid
    )


# ============== ADMIN KEYBOARD ==============

def admin_keyboard():

    buttons = [
        ["📝 Welcome Text", "🖼 Banner Text"],
        ["🚀 WebApp URL", "⭕ WebApp Button Name"],
        ["📢 Channel Link", "💬 Support Link"],
        ["👥 Group Link", "⭐ Reviews Link"],
        ["🏷 Labels", "🗑 Clear All Links"],
        ["👁 Preview Start", "📊 Stats"],
        ["➕ Add Admin", "🗑 Remove Admin"],
        ["👑 Ownership Transfer", "🏠 Close Admin"]
    ]

    return ReplyKeyboardMarkup(
        [
            [KeyboardButton(x) for x in row]
            for row in buttons
        ],
        resize_keyboard=True
    )


async def open_admin(update, context):

    uid = update.effective_user.id

    if not is_admin(uid):
        return

    await update.effective_message.reply_text(
        "⚙️ WELCOME BOT ADMIN PANEL\n\n"
        "নিচের Menu থেকে সেটিংস নিয়ন্ত্রণ করুন।",
        reply_markup=admin_keyboard()
    )


# ============== ADMIN ACTIONS ==============

async def admin_actions(update, context):

    uid = update.effective_user.id
    message = update.effective_message

    if not is_admin(uid):
        return

    text = message.text

    actions = {
        "📝 Welcome Text": ("welcome", None),
        "🖼 Banner Text": ("banner", None),
        "🚀 WebApp URL": ("url", "app"),
        "⭕ WebApp Button Name": ("name", "app"),
        "📢 Channel Link": ("url", "channel"),
        "💬 Support Link": ("url", "support"),
        "👥 Group Link": ("url", "group"),
        "⭐ Reviews Link": ("url", "reviews"),
        "➕ Add Admin": ("add_admin", None),
        "👑 Ownership Transfer": ("transfer", None)
    }

    if text == "🏠 Close Admin":

        await message.reply_text(
            "Admin Panel বন্ধ হয়েছে।",
            reply_markup=ReplyKeyboardRemove()
        )
        return

    if text == "👁 Preview Start":

        await send_start(message, uid)
        return

    if text == "📊 Stats":

        await message.reply_text(
            f"📊 BOT STATISTICS\n\n"
            f"👥 Total Users: {len(users)}\n"
            f"🛡 Total Admins: {len(settings['admins']) + 1}\n"
            f"👑 Owner: {settings['owner']}",
            reply_markup=admin_keyboard()
        )
        return

    if text == "🏷 Labels":

        rows = []

        for key, item in settings["buttons"].items():
            rows.append([
                InlineKeyboardButton(
                    item[0],
                    callback_data=f"label_{key}"
                )
            ])

        await message.reply_text(
            "কোন বাটনের নাম পরিবর্তন করবেন?",
            reply_markup=InlineKeyboardMarkup(rows)
        )
        return

    if text == "🗑 Clear All Links":

        await message.reply_text(
            "সব Link মুছে ফেলতে নিশ্চিত করুন।",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "✅ Confirm",
                    callback_data="clear_yes"
                )],
                [InlineKeyboardButton(
                    "❌ Cancel",
                    callback_data="admin"
                )]
            ])
        )
        return

    if text == "🗑 Remove Admin":

        if not is_owner(uid):
            return

        if not settings["admins"]:
            await message.reply_text("কোনো অতিরিক্ত Admin নেই।")
            return

        rows = [
            [InlineKeyboardButton(
                str(a),
                callback_data=f"remove_{a}"
            )]
            for a in settings["admins"]
        ]

        await message.reply_text(
            "যাকে Remove করতে চান নির্বাচন করুন:",
            reply_markup=InlineKeyboardMarkup(rows)
        )
        return

    if text in actions:

        action, key = actions[text]

        pending[uid] = (action, key)

        await message.reply_text(
            f"✏️ {text}\n\nনতুন তথ্য পাঠান।"
        )


# ============== ADMIN CALLBACKS ==============

async def callbacks(update, context):

    query = update.callback_query
    uid = query.from_user.id
    data = query.data

    if not is_admin(uid):
        await query.answer("Access Denied", show_alert=True)
        return

    if data == "admin":

        await query.answer()

        await query.message.reply_text(
            "⚙️ Admin Panel",
            reply_markup=admin_keyboard()
        )

    elif data.startswith("label_"):

        key = data.replace("label_", "")

        pending[uid] = ("name", key)

        await query.answer()

        await query.message.reply_text(
            "নতুন Button Name পাঠান:"
        )

    elif data == "clear_yes":

        for item in settings["buttons"].values():
            item[1] = ""

        save_settings()

        await query.answer("All links cleared", show_alert=True)

        await query.message.reply_text(
            "✅ সব লিংক মুছে ফেলা হয়েছে।",
            reply_markup=admin_keyboard()
        )

    elif data.startswith("remove_"):

        if not is_owner(uid):
            return

        target = int(data.split("_", 1)[1])

        if target in settings["admins"]:
            settings["admins"].remove(target)

        save_settings()

        await query.answer("Admin Removed")

        await query.message.reply_text(
            "Admin Removed Successfully"
        )


# ============== RECEIVE ADMIN INPUT ==============

async def receive_input(update, context):

    uid = update.effective_user.id
    message = update.effective_message

    if not is_admin(uid):
        return

    if uid not in pending:
        await admin_actions(update, context)
        return

    action, key = pending.pop(uid)
    value = message.text.strip()

    if action == "welcome":

        settings["welcome"] = value

    elif action == "banner":

        settings["banner"] = "" if value.upper() == "CLEAR" else value

    elif action == "url":

        if not re.match(r"^https://\S+$", value):
            await message.reply_text(
                "❌ সঠিক HTTPS URL দিন।"
            )
            pending[uid] = (action, key)
            return

        settings["buttons"][key][1] = value

    elif action == "name":

        settings["buttons"][key][0] = value

    elif action == "add_admin":

        if not is_owner(uid):
            return

        if not value.isdigit():
            await message.reply_text("সঠিক Numeric User ID দিন।")
            pending[uid] = (action, key)
            return

        target = int(value)

        if target != settings["owner"] and target not in settings["admins"]:
            settings["admins"].append(target)

    elif action == "transfer":

        if not is_owner(uid):
            return

        if not value.isdigit():
            await message.reply_text("সঠিক User ID দিন।")
            pending[uid] = (action, key)
            return

        context.user_data["new_owner"] = int(value)

        await message.reply_text(
            f"নতুন Owner ID: {value}\nনিশ্চিত করতে নিচে চাপ দিন।",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "👑 Confirm Transfer",
                    callback_data="transfer_yes"
                )],
                [InlineKeyboardButton(
                    "❌ Cancel",
                    callback_data="admin"
                )]
            ])
        )
        return

    save_settings()

    await message.reply_text(
        "✅ সফলভাবে Update ও Save হয়েছে।",
        reply_markup=admin_keyboard()
    )


# ============== OWNER TRANSFER ==============

async def transfer_callback(update, context):

    q = update.callback_query

    if not is_owner(q.from_user.id):
        await q.answer("Only Owner", show_alert=True)
        return

    if q.data == "transfer_yes":

        new_owner = context.user_data.pop("new_owner", None)

        if not new_owner:
            await q.answer("No pending transfer", show_alert=True)
            return

        old_owner = settings["owner"]

        settings["owner"] = new_owner

        if old_owner not in settings["admins"]:
            settings["admins"].append(old_owner)

        if new_owner in settings["admins"]:
            settings["admins"].remove(new_owner)

        save_settings()

        await q.answer("Ownership transferred", show_alert=True)

        await q.message.reply_text(
            f"👑 New Owner: {new_owner}"
        )


# ============== MAIN ==============

def main():

    if BOT_TOKEN == "PASTE_YOUR_BOT_TOKEN_HERE":
        raise ValueError("প্রথমে BOT_TOKEN বসান!")

    if not BOT_TOKEN:
        raise ValueError("Bot Token missing!")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        CallbackQueryHandler(
            transfer_callback,
            pattern="^transfer_yes$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(callbacks)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            receive_input
        )
    )

    print("BOT STARTED SUCCESSFULLY")

    app.run_polling()


if __name__ == "__main__":
    main()
