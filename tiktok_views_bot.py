import telebot
from telebot import types
import json
import os
import requests

# ── Config ──
API_TOKEN = '8214332980:AAGVdshYhmB-foxqbz7cTMB1VyCidd7z5qY'
ADMIN_ID = 7596820363
ADMIN_USERNAME = "Shuvo_ofc"
CHANNELS = ["@shuvo_bhai11", "@OnlineEarningZone3"]
DB_FILE = "users_db.json"

SMM_API_URL = "https://rxsmm.top/api/v2"
SMM_API_KEY = "dd70fd0310730fa0a5c3edcd2ae13439"
SMM_SERVICE_SUBSCRIBER = "13554"  # TikTok Views service ID এখানে দিন

# ── Button Labels ──
BTN_SUBSCRIBERS = "𝗧𝗶𝗸𝗧𝗼𝗸 𝗙𝗿𝗲𝗲 𝗩𝗶𝗲𝘄𝘀 ꪹ"
BTN_PROFILE     = "👤 𝗣𝗿𝗼𝗳𝗶𝗹𝗲"
BTN_REFER       = "🎁 𝗥𝗲𝗳𝗲𝗿 & 𝗘𝗮𝗿𝗻"
BTN_CANCEL      = "❌ 𝗖𝗮𝗻𝗰𝗲𝗹"
BTN_BACK_MAIN   = "🏠 𝗕𝗮𝗰𝗸 𝘁𝗼 𝗠𝗮𝗶𝗻"

bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")

# ── Database ──
def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            try:
                return json.load(f)
            except:
                return {"users": {}, "settings": {}}
    return {"users": {}, "settings": {}}

def save_data(db_data):
    with open(DB_FILE, "w") as f:
        json.dump(db_data, f, indent=4)

db = load_data()

def get_settings():
    defaults = {
        "coins_per_refer": 100,
        "coins_per_views": 1,        # প্রতি ৫ ভিউতে ১ পয়েন্ট (১০০ পয়েন্ট = ৫০০ ভিউ)
        "views_per_point": 5,        # ১ পয়েন্ট = ৫ ভিউ
        "min_order": 100,
        "auto_order": True
    }
    s = db.get("settings", {})
    for k, v in defaults.items():
        if k not in s:
            s[k] = v
    db["settings"] = s
    return s

# ── SMM API ──
def place_smm_order(link, quantity):
    payload = {
        'key': SMM_API_KEY, 'action': 'add',
        'service': SMM_SERVICE_SUBSCRIBER,
        'link': link, 'quantity': int(quantity)
    }
    try:
        return requests.post(SMM_API_URL, data=payload, timeout=15).json()
    except Exception as e:
        return {"error": str(e)}

def is_joined(user_id):
    for ch in CHANNELS:
        try:
            if bot.get_chat_member(ch, user_id).status in ['left', 'kicked', 'restricted']:
                return False
        except:
            return False
    return True

# ── Keyboards ──
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(types.KeyboardButton(BTN_SUBSCRIBERS))
    markup.add(types.KeyboardButton(BTN_PROFILE), types.KeyboardButton(BTN_REFER))
    return markup

def cancel_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton(BTN_CANCEL))
    return markup

def admin_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("➕ 𝗔𝗱𝗱 𝗣𝗼𝗶𝗻𝘁𝘀"), types.KeyboardButton("➖ 𝗥𝗲𝗺𝗼𝘃𝗲 𝗣𝗼𝗶𝗻𝘁𝘀"))
    markup.row(types.KeyboardButton("🗑 𝗗𝗲𝗹𝗲𝘁𝗲 𝗨𝘀𝗲𝗿"), types.KeyboardButton("🧨 𝗥𝗲𝘀𝗲𝘁 𝗔𝗹𝗹"))
    markup.row(types.KeyboardButton("📊 𝗦𝘁𝗮𝘁𝘀"), types.KeyboardButton("⚙️ 𝗦𝗲𝘁𝘁𝗶𝗻𝗴𝘀"))
    markup.row(types.KeyboardButton(BTN_BACK_MAIN))
    return markup

def settings_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("🔄 𝗥𝗲𝗳𝗲𝗿 𝗣𝗼𝗶𝗻𝘁𝘀"), types.KeyboardButton("🎵 𝗩𝗶𝗲𝘄𝘀 𝗣𝗲𝗿 𝗣𝗼𝗶𝗻𝘁"))
    markup.row(types.KeyboardButton("📦 𝗠𝗶𝗻 𝗢𝗿𝗱𝗲𝗿"), types.KeyboardButton("🤖 𝗔𝘂𝘁𝗼 𝗢𝗿𝗱𝗲𝗿"))
    markup.row(types.KeyboardButton("🔙 𝗔𝗱𝗺𝗶𝗻 𝗠𝗲𝗻𝘂"))
    return markup

# ── /start ──
def send_join_message(chat_id, name):
    markup = types.InlineKeyboardMarkup(row_width=1)
    for ch in CHANNELS:
        markup.add(types.InlineKeyboardButton(
            "𝗧𝗔𝗟𝗘𝗚𝗥𝗔𝗠 𝗝𝗢𝗜𝗡",
            url=f"https://t.me/{ch[1:]}"
        ))
    markup.add(types.InlineKeyboardButton("✅𝗖𝗼𝗻𝘁𝗶𝗻𝘂𝗲", callback_data="check_join"))
    bot.send_message(
        chat_id,
        f"<b>👋 𝗛𝗲𝗹𝗹𝗼, {name}!\n"
        f"বট ব্যবহার করতে নিচের চ্যানেল গুলোতে জয়েন করুন !</b>",
        reply_markup=markup
    )

@bot.message_handler(commands=['start'])
def start(message):
    user_id = str(message.chat.id)
    args = message.text.split() if message.text else []

    if user_id not in db["users"]:
        db["users"][user_id] = {
            "coins": 0, "referred_by": None, "is_new": True,
            "refer_count": 0, "name": message.from_user.first_name,
            "temp_link": "", "pending_service": None
        }
        if len(args) > 1:
            ref_id = args[1]
            if ref_id in db["users"] and ref_id != user_id:
                db["users"][user_id]["referred_by"] = ref_id
        save_data(db)

    if not is_joined(message.chat.id):
        name = message.from_user.first_name or "বন্ধু"
        send_join_message(message.chat.id, name)
        return
    else:
        settings = get_settings()
        if db["users"][user_id].get("is_new") and db["users"][user_id].get("referred_by"):
            ref_id = db["users"][user_id]["referred_by"]
            if ref_id in db["users"]:
                refer_coins = settings["coins_per_refer"]
                db["users"][ref_id]["coins"] += refer_coins
                db["users"][ref_id]["refer_count"] = db["users"][ref_id].get("refer_count", 0) + 1
                db["users"][user_id]["is_new"] = False
                save_data(db)
                try:
                    bot.send_message(int(ref_id),
                        f"<b>🎉 Referral Bonus Received!</b>\n"
                        f"<b>━━━━━━━━━━━━━━━━━━</b>\n"
                        f"<b>💰 আপনার অ্যাকাউন্টে +{refer_coins} Points যোগ হয়েছে!</b>"
                    )
                except:
                    pass

        name = message.from_user.first_name or "বন্ধু"
        bot.send_message(
            message.chat.id,
            f"<b>╔━━━━━━━━━━━━━━━━━━╗\n"
            f"       ✨ 𝚆𝚎𝚕𝚌𝚘𝚖𝚎! ✨\n"
            f"╚━━━━━━━━━━━━━━━━━━╝\n\n"
            f"🌟 হ্যালো {name}, স্বাগতম!</b>",
            reply_markup=main_menu()
        )

# ── Admin Command ──
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.chat.id == ADMIN_ID:
        bot.send_message(ADMIN_ID, "🛠️ <b>Admin Panel</b>\n\n<b>Option বেছে নিন:</b>", reply_markup=admin_menu())

# ── Main Handler ──
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    user_id = str(message.chat.id)
    text = message.text
    if not text:
        return
    if not is_joined(message.chat.id) and text != "/start":
        name = message.from_user.first_name or "বন্ধু"
        send_join_message(message.chat.id, name)
        return

    if text == BTN_CANCEL:
        bot.send_message(message.chat.id, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=main_menu())

    elif text == BTN_PROFILE:
        u = db["users"].get(user_id, {})
        bot.send_message(message.chat.id,
            f"<b>⟡ 𝐌𝐲 𝐏𝐫𝐨𝐟𝐢𝐥𝐞</b>\n\n"
            f"<b>◈ 𝐔𝐬𝐞𝐫 𝐈𝐃: <code>{user_id}</code></b>\n"
            f"<b>◉ 𝐁𝐚𝐥𝐚𝐧𝐜𝐞: {u.get('coins', 0)} 𝐏𝐨𝐢𝐧𝐭𝐬</b>\n"
            f"<b>⬢ 𝐓𝐨𝐭𝐚𝐥 𝐑𝐞𝐟𝐞𝐫: {u.get('refer_count', 0)}</b>")

    elif text == BTN_REFER:
        s = get_settings()
        link = f"https://t.me/{bot.get_me().username}?start={user_id}"
        rc = db["users"].get(user_id, {}).get("refer_count", 0)
        bot.send_message(message.chat.id,
            f"<b>⌯ Refer Link:</b>\n<code>{link}</code>\n\n"
            f"<b>✦ প্রতি Refer = {s['coins_per_refer']} Points</b>\n"
            f"<b>⌁ Total Refer: {rc}</b>")

    elif text == BTN_SUBSCRIBERS:
        s = get_settings()
        msg = bot.send_message(message.chat.id,
            f"<b>➣ নিচে আপনার TikTok ভিডিওর লিংক দিন ⌯</b>\n"
            f"<b>✦ ১০০ পয়েন্ট = ৫০০ ভিউ ⌁</b>\n\n"
            f"<b>⧖ ডেলিভারি সময়: মাত্র ১০ মিনিট ❂</b>",
            reply_markup=cancel_menu())
        db["users"][user_id]["pending_service"] = "views"
        save_data(db)
        bot.register_next_step_handler(msg, get_link)

    # ── Admin Handlers ──
    elif message.chat.id == ADMIN_ID:
        if text == BTN_BACK_MAIN:
            bot.send_message(ADMIN_ID, "🏠 <b>Main Menu</b>", reply_markup=main_menu())

        elif text == "➕ 𝗔𝗱𝗱 𝗣𝗼𝗶𝗻𝘁𝘀":
            msg = bot.send_message(ADMIN_ID, "<b>👤 User ID লিখুন:</b>", reply_markup=cancel_menu())
            bot.register_next_step_handler(msg, process_add_id)

        elif text == "➖ 𝗥𝗲𝗺𝗼𝘃𝗲 𝗣𝗼𝗶𝗻𝘁𝘀":
            msg = bot.send_message(ADMIN_ID, "<b>👤 User ID লিখুন:</b>", reply_markup=cancel_menu())
            bot.register_next_step_handler(msg, process_rem_id)

        elif text == "🗑 𝗗𝗲𝗹𝗲𝘁𝗲 𝗨𝘀𝗲𝗿":
            msg = bot.send_message(ADMIN_ID, "<b>👤 User ID লিখুন:</b>", reply_markup=cancel_menu())
            bot.register_next_step_handler(msg, process_delete_user)

        elif text == "🧨 𝗥𝗲𝘀𝗲𝘁 𝗔𝗹𝗹":
            msg = bot.send_message(ADMIN_ID, "<b>⚠️ সব data মুছে যাবে!\nCONFIRM লিখুন:</b>", reply_markup=cancel_menu())
            bot.register_next_step_handler(msg, process_reset_all)

        elif text == "📊 𝗦𝘁𝗮𝘁𝘀":
            s = get_settings()
            auto_status = "✅ ON" if s["auto_order"] else "❌ OFF"
            total_coins = sum(u.get("coins", 0) for u in db["users"].values())
            bot.send_message(ADMIN_ID,
                f"📊 <b>Bot Stats</b>\n\n"
                f"👥 Total Users: <b>{len(db['users'])}</b>\n"
                f"💰 Total Points: <b>{total_coins}</b>\n"
                f"🤖 Auto Order: <b>{auto_status}</b>\n"
                f"🎁 Refer Points: <b>{s['coins_per_refer']}</b>\n"
                f"📦 Min Order: <b>{s['min_order']}</b>\n"
                f"💵 Views/Point: <b>{s['coins_per_views']}</b>",
                reply_markup=admin_menu())

        elif text == "⚙️ 𝗦𝗲𝘁𝘁𝗶𝗻𝗴𝘀":
            s = get_settings()
            auto_status = "✅ ON" if s["auto_order"] else "❌ OFF"
            bot.send_message(ADMIN_ID,
                f"⚙️ <b>Settings</b>\n\n"
                f"🎁 Refer Points: <b>{s['coins_per_refer']}</b>\n"
                f"💵 Views/Point: <b>{s['coins_per_views']}</b>\n"
                f"📦 Min Order: <b>{s['min_order']}</b>\n"
                f"🤖 Auto Order: <b>{auto_status}</b>",
                reply_markup=settings_menu())

        elif text == "🔙 𝗔𝗱𝗺𝗶𝗻 𝗠𝗲𝗻𝘂":
            bot.send_message(ADMIN_ID, "🛠️ <b>Admin Panel</b>", reply_markup=admin_menu())

        elif text == "🔄 𝗥𝗲𝗳𝗲𝗿 𝗣𝗼𝗶𝗻𝘁𝘀":
            msg = bot.send_message(ADMIN_ID,
                f"🎁 Current: <b>{get_settings()['coins_per_refer']} Points</b>\n\n<b>New value লিখুন:</b>",
                reply_markup=cancel_menu())
            bot.register_next_step_handler(msg, lambda m: update_setting(m, "coins_per_refer", "Refer Points"))

        elif text == "📊 𝗣𝗼𝗶𝗻𝘁𝘀 𝗣𝗲𝗿 𝗦𝘂𝗯":
            msg = bot.send_message(ADMIN_ID,
                f"🎵 Current: <b>{get_settings().get('views_per_point', 5)} Views/Point</b>\n\n<b>New value লিখুন:</b>",
                reply_markup=cancel_menu())
            bot.register_next_step_handler(msg, lambda m: update_setting(m, "views_per_point", "Views/Point"))

        elif text == "📦 𝗠𝗶𝗻 𝗢𝗿𝗱𝗲𝗿":
            msg = bot.send_message(ADMIN_ID,
                f"📦 Current: <b>{get_settings()['min_order']}</b>\n\n<b>New value লিখুন:</b>",
                reply_markup=cancel_menu())
            bot.register_next_step_handler(msg, lambda m: update_setting(m, "min_order", "Min Order"))

        elif text == "🤖 𝗔𝘂𝘁𝗼 𝗢𝗿𝗱𝗲𝗿":
            s = get_settings()
            s["auto_order"] = not s["auto_order"]
            db["settings"] = s
            save_data(db)
            status = "✅ ON" if s["auto_order"] else "❌ OFF"
            bot.send_message(ADMIN_ID, f"🤖 Auto Order: <b>{status}</b>", reply_markup=settings_menu())

# ── Setting Update ──
def update_setting(message, key, label):
    if message.text == BTN_CANCEL:
        bot.send_message(ADMIN_ID, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=settings_menu())
        return
    if message.text.isdigit():
        val = int(message.text)
        s = get_settings()
        s[key] = val
        db["settings"] = s
        save_data(db)
        bot.send_message(ADMIN_ID, f"✅ <b>{label}</b> → <b>{val}</b> Updated!", reply_markup=settings_menu())
    else:
        bot.send_message(ADMIN_ID, "<b>❌ শুধু সংখ্যা লিখুন!</b>", reply_markup=settings_menu())

# ── Admin Functions ──
def process_delete_user(message):
    if message.text == BTN_CANCEL:
        bot.send_message(ADMIN_ID, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=admin_menu())
        return
    tid = message.text.strip()
    if tid in db["users"]:
        del db["users"][tid]
        save_data(db)
        bot.send_message(ADMIN_ID, f"✅ User <code>{tid}</code> deleted.", reply_markup=admin_menu())
    else:
        bot.send_message(ADMIN_ID, f"<b>❌ User <code>{tid}</code> পাওয়া যায়নি!</b>", reply_markup=admin_menu())

def process_reset_all(message):
    if message.text == BTN_CANCEL:
        bot.send_message(ADMIN_ID, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=admin_menu())
        return
    if message.text == "CONFIRM":
        db["users"] = {}
        save_data(db)
        bot.send_message(ADMIN_ID, "<b>🧨 সব data রিসেট হয়েছে!</b>", reply_markup=admin_menu())
    else:
        bot.send_message(ADMIN_ID, "<b>❌ Reset বাতিল।</b>", reply_markup=admin_menu())

def process_add_id(message):
    if message.text == BTN_CANCEL:
        bot.send_message(ADMIN_ID, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=admin_menu())
        return
    tid = message.text.strip()
    if tid in db["users"]:
        msg = bot.send_message(ADMIN_ID, f"<b>💰 <code>{tid}</code> — কতো Points যোগ করবেন?</b>", reply_markup=cancel_menu())
        bot.register_next_step_handler(msg, lambda m: process_add_final(m, tid))
    else:
        bot.send_message(ADMIN_ID, f"<b>❌ User <code>{tid}</code> পাওয়া যায়নি!</b>", reply_markup=admin_menu())

def process_add_final(message, tid):
    if message.text == BTN_CANCEL:
        bot.send_message(ADMIN_ID, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=admin_menu())
        return
    if message.text.isdigit():
        amount = int(message.text)
        db["users"][tid]["coins"] += amount
        save_data(db)
        new_bal = db["users"][tid]["coins"]
        bot.send_message(ADMIN_ID,
            f"✅ <b>Done!</b>\n"
            f"👤 User: <code>{tid}</code>\n"
            f"➕ Added: <b>+{amount} Points</b>\n"
            f"💰 New Balance: <b>{new_bal} Points</b>",
            reply_markup=admin_menu())
        try:
            bot.send_message(int(tid),
                f"<b>💰 Points পেয়েছেন!</b>\n\n"
                f"<b>✅ +{amount} Points যোগ হয়েছে!</b>\n"
                f"<b>💰 Balance: {new_bal} Points</b>")
        except:
            pass
    else:
        bot.send_message(ADMIN_ID, "<b>❌ শুধু সংখ্যা লিখুন!</b>", reply_markup=admin_menu())

def process_rem_id(message):
    if message.text == BTN_CANCEL:
        bot.send_message(ADMIN_ID, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=admin_menu())
        return
    tid = message.text.strip()
    if tid in db["users"]:
        cur_bal = db["users"][tid]["coins"]
        msg = bot.send_message(ADMIN_ID,
            f"<b>💰 <code>{tid}</code> Balance: {cur_bal} Points</b>\n\n<b>কতো Points কাটবেন?</b>",
            reply_markup=cancel_menu())
        bot.register_next_step_handler(msg, lambda m: process_rem_final(m, tid))
    else:
        bot.send_message(ADMIN_ID, f"<b>❌ User <code>{tid}</code> পাওয়া যায়নি!</b>", reply_markup=admin_menu())

def process_rem_final(message, tid):
    if message.text == BTN_CANCEL:
        bot.send_message(ADMIN_ID, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=admin_menu())
        return
    if message.text.isdigit():
        amount = int(message.text)
        db["users"][tid]["coins"] = max(0, db["users"][tid]["coins"] - amount)
        save_data(db)
        new_bal = db["users"][tid]["coins"]
        bot.send_message(ADMIN_ID,
            f"✅ <b>Done!</b>\n"
            f"👤 User: <code>{tid}</code>\n"
            f"➖ Removed: <b>-{amount} Points</b>\n"
            f"💰 New Balance: <b>{new_bal} Points</b>",
            reply_markup=admin_menu())
    else:
        bot.send_message(ADMIN_ID, "<b>❌ শুধু সংখ্যা লিখুন!</b>", reply_markup=admin_menu())

# ── Order Flow ──
def get_link(message):
    if message.text == BTN_CANCEL:
        bot.send_message(message.chat.id, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=main_menu())
        return
    if not message.text or "tiktok.com" not in message.text and "vm.tiktok.com" not in message.text:
        bot.send_message(message.chat.id,
            "<b>❌ সঠিক TikTok ভিডিও লিংক দিন!</b>\n<i>উদাহরণ: https://www.tiktok.com/@username/video/123456</i>",
            reply_markup=cancel_menu())
        bot.register_next_step_handler(message, get_link)
        return
    user_id = str(message.chat.id)
    db["users"][user_id]["temp_link"] = message.text
    save_data(db)
    s = get_settings()
    msg = bot.send_message(message.chat.id,
        f"<b>➤ কত Views চান ?</b>\n"
        f"<b>▣ Minimum Order: {s['min_order']} Views</b>"
        ,
        reply_markup=cancel_menu())
    bot.register_next_step_handler(msg, get_quantity)

def get_quantity(message):
    if message.text == BTN_CANCEL:
        bot.send_message(message.chat.id, "<b>❌ বাতিল হয়েছে।</b>", reply_markup=main_menu())
        return
    user_id = str(message.chat.id)
    s = get_settings()
    price = s["coins_per_views"]
    min_order = s["min_order"]

    if not message.text or not message.text.isdigit():
        bot.send_message(message.chat.id, "<b>❌ শুধু সংখ্যা লিখুন!</b>", reply_markup=cancel_menu())
        bot.register_next_step_handler(message, get_quantity)
        return

    qty = int(message.text)
    if qty < min_order:
        bot.send_message(message.chat.id,
            f"<b>❌ Minimum {min_order} Views order করতে হবে!</b>",
            reply_markup=cancel_menu())
        bot.register_next_step_handler(message, get_quantity)
        return

    views_per_point = s.get("views_per_point", 5)
    coins_needed = max(1, qty // views_per_point)  # ১০০ পয়েন্ট = ৫০০ ভিউ
    user_coins = db["users"][user_id]["coins"]
    if coins_needed > user_coins:
        bot.send_message(message.chat.id,
            f"<b>❌ Points কম!</b>",
            reply_markup=main_menu())
        return

    link = db["users"][user_id]["temp_link"]
    db["users"][user_id]["coins"] -= coins_needed
    save_data(db)
    bot.send_message(message.chat.id, "<b>🔄 Order Processing...</b>", reply_markup=main_menu())
    _process_smm_order(message.chat.id, user_id, link, qty, coins_needed, s)

def _process_smm_order(chat_id, user_id, link, qty, coins_needed, settings):
    if settings["auto_order"]:
        res = place_smm_order(link, qty)
        if "order" in res:
            bot.send_message(chat_id,
                f"✅ <b>Order Successful!</b>\n\n"
                f"🔗 Link: <code>{link}</code>\n"
                f"📦 Qty: <b>{qty} Views</b>\n"
                f"🆔 Order ID: <code>{res['order']}</code>\n\n"
                f"<b>⏳ Views শীঘ্রই আসবে!</b>",
                reply_markup=main_menu())
        else:
            db["users"][user_id]["coins"] += coins_needed
            save_data(db)
            bot.send_message(chat_id,
                f"❌ <b>Order Failed!</b>\n\n"
                f"⚠️ {res.get('error', 'Unknown error')}\n"
                f"<b>💰 Points ফেরত দেওয়া হয়েছে।</b>",
                reply_markup=main_menu())
    else:
        bot.send_message(chat_id,
            f"📨 <b>Order Submitted!</b>\n\n"
            f"🔗 Link: <code>{link}</code>\n"
            f"📦 Qty: <b>{qty} Views</b>\n\n"
            f"<b>⏳ Admin approve করলে শুরু হবে।</b>",
            reply_markup=main_menu())
        admin_markup = types.InlineKeyboardMarkup()
        admin_markup.add(
            types.InlineKeyboardButton("✅ Approve", callback_data=f"ord_acc:{user_id}:{qty}:{link}:{coins_needed}"),
            types.InlineKeyboardButton("❌ Reject", callback_data=f"ord_rej:{user_id}:{coins_needed}")
        )
        bot.send_message(ADMIN_ID,
            f"📥 <b>New TikTok Views Order</b>\n\n"
            f"👤 User: <code>{user_id}</code>\n"
            f"🔗 Link: {link}\n"
            f"📦 Qty: <b>{qty} Views</b>\n"
            f"💰 Points Used: <b>{coins_needed}</b>\n"
            f"🟡 Status: Pending",
            reply_markup=admin_markup)

# ── Callback Handler ──
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.data == "check_join":
        if is_joined(call.message.chat.id):
            bot.delete_message(call.message.chat.id, call.message.message_id)
            start(call.message)
        else:
            bot.answer_callback_query(call.id,
                "🚫 এখনো সব চ্যানেলে Join করেননি!\nআগে Join করুন, তারপর Verify করুন। ✅",
                show_alert=True)

    elif call.data.startswith("ord_acc"):
        parts = call.data.split(":")
        tid = parts[1]
        qty = int(parts[2])
        link = parts[3]
        coins_needed = int(parts[4]) if len(parts) > 4 else 0

        bot.answer_callback_query(call.id, "⏳ Sending to SMM...")
        res = place_smm_order(link, qty)

        if "order" in res:
            bot.edit_message_text(
                f"✅ <b>Approved & Sent!</b>\n"
                f"👤 <code>{tid}</code>\n"
                f"📦 {qty} Views\n"
                f"🆔 Order ID: <code>{res['order']}</code>",
                call.message.chat.id, call.message.message_id)
            try:
                bot.send_message(int(tid),
                    f"✅ <b>Order Approved!</b>\n\n"
                    f"<b>📦 {qty} Views আসছে!</b>\n"
                    f"🆔 Order ID: <code>{res['order']}</code>")
            except:
                pass
        else:
            if tid in db["users"] and coins_needed > 0:
                db["users"][tid]["coins"] += coins_needed
                save_data(db)
            bot.edit_message_text(
                f"❌ <b>SMM Error!</b>\n⚠️ {res.get('error', 'Unknown')}\n💰 Points refunded.",
                call.message.chat.id, call.message.message_id)
            try:
                bot.send_message(int(tid),
                    f"❌ <b>Order Failed</b>\n\n"
                    f"<b>💰 {coins_needed} Points ফেরত দেওয়া হয়েছে।</b>")
            except:
                pass

    elif call.data.startswith("ord_rej"):
        parts = call.data.split(":")
        tid = parts[1]
        coins_refund = int(parts[2]) if len(parts) > 2 else 0
        if tid in db["users"] and coins_refund > 0:
            db["users"][tid]["coins"] += coins_refund
            save_data(db)
        bot.edit_message_text(
            f"❌ <b>Order Rejected!</b>\n👤 <code>{tid}</code> | 💰 Refunded {coins_refund} Points.",
            call.message.chat.id, call.message.message_id)
        try:
            bot.send_message(int(tid),
                f"❌ <b>Order Rejected</b>\n\n"
                f"<b>💰 {coins_refund} Points ফেরত দেওয়া হয়েছে।</b>")
        except:
            pass

# ── Run ──
if __name__ == "__main__":
    # Flask আলাদা thread-এ চালাও — Render HTTP health check-এর জন্য
    import threading
    import time
    from flask import Flask

    flask_app = Flask(__name__)

    @flask_app.route('/')
    def home():
        return "Bot is running!", 200

    def run_flask():
        port = int(os.environ.get("PORT", 10000))
        flask_app.run(host="0.0.0.0", port=port)

    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()

    print("✦ TikTok Views Bot is running... ✦")

    # Crash হলে auto-restart
    while True:
        try:
            bot.delete_webhook()
            bot.infinity_polling(timeout=60, long_polling_timeout=60)
        except Exception as e:
            print(f"Polling error: {e} — restarting in 5s...")
            time.sleep(5)
