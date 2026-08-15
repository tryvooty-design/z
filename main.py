import telebot
from telebot import types
import json
import os
import random
import string
import uuid
import requests
from datetime import datetime
import pytz
import urllib3
import time
import re
import traceback

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Configuration ---
API_TOKEN = '8775615134:AAGJ_FFSutts6IsxBANiA_ZPukoSlhJIWlI'
ADMIN_ID = 6931544887
bot = telebot.TeleBot(API_TOKEN)

# Data Files
PENDING_FILE = "formula_x_pending.json"
USAGE_FILE = "formula_x_usage.json"
STOCK_FILE = "formula_x_stock.json"
USERS_FILE = "formula_x_users.json"
HISTORY_FILE = "formula_x_history.json"
SETTINGS_FILE = "formula_x_settings.json" 
KEYS_FILE = "formula_x_keys.json" 
DEPOSIT_FILE = "formula_x_deposits.json"
CUSTOM_PRODS_FILE = "formula_x_custom_products.json"
MAX_LIMIT_GB = 3000

# --- Emoji IDs & Tags ---
def tg_emoji(emoji_id, fallback):
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'

E_CHATGPT_ID = "6242255100924924923"
E_ALIGHT_ID = "6239810925231084514"
E_BACK_ID = "6084482488078437565"
E_GEMINI_ID = "5796314805564346672"
E_ZOOM_ID = "6239869452750428117"
E_KPAY_ID = "6201684659458280710"
E_WAVE_ID = "6143387285938245920"
E_SPOTIFY_ID = "5352614520332240585"
E_GROK_ID = "5454065032298009119"
E_YOUTUBE_ID = "5934029049260150525"
E_VERIFIED_ID = "5206607081334906820"
E_APPROVED_DEP_ID = "5206607081334906820"
E_REJECTED_DEP_ID = "5210952531676504517"

E_TIP = tg_emoji("5841359499146825803", "⌨️")
E_STORE = tg_emoji("5229064374403998351", "🛍️")
E_MYINFO = tg_emoji("5258011929993026890", "👤") 
E_WAVE = tg_emoji(E_WAVE_ID, "🌊")
E_KPAY = tg_emoji(E_KPAY_ID, "🔵")
E_WELCOME = tg_emoji("5461151367559141950", "🎉")
E_DOWN = tg_emoji("5406745015365943482", "⬇️")
E_ORDER = tg_emoji("5841276284155467413", "🆔")
E_EMAIL_PREM = tg_emoji("5253742260054409879", "📧")
E_PASS_PREM = tg_emoji("5307843983102204243", "🔑")

PROD_LABEL = {
    "capcut":          "CapCut (Team 35D)",
    "alight":          "Alight Motion (1Y)",
    "chatgpt_go":      "ChatGPT Go (3M)",
    "chatgpt_renew":   "ChatGPT Plus Renew (1M)",
    "chatgpt_biz":     "ChatGPT Business (1M)",
    "spotify_2":       "Spotify (2M)",
    "spotify_3":       "Spotify (3M)",
    "gemini_pro":      "Gemini Pro (1Y)",
    "gemini_veo":      "Veo3 Ultra (25K Cr)",
    "zoom":            "Zoom (28D)",
    "grok_30":         "Grok Super (30D)",
    "youtube":         "YouTube Premium (1M)",
    "expressvpn":      "ExpressVPN (1M)",
    "expressvpn_year": "ExpressVPN (1Y)",
    "canva":           "Canva Edu (Lifetime)",
    "picsart":         "Picsart (1M)",
    "manus":           "Manus (7D 8000Cr)",
}

PROD_INFO = {
    "capcut": ("✂️", "CapCut", "Team 35 Days"),
    "alight": ("🌀", "Alight Motion", "Private - 1 Year"),
    "gemini_pro": ("✨", "Gemini Pro", "1 Year"),
    "gemini_veo": ("✨", "Gemini Veo3 Ultra", "25K Credit"),
    "zoom": ("📹", "Zoom Premium", "100p | 28 Days"),
    "grok_30": ("👁", "Grok Super", "30 Days"),
    "youtube": ("▶️", "YouTube Premium", "1 Month"),
    "chatgpt_go": ("🤖", "ChatGPT Go", "3 Months"),
    "chatgpt_renew": ("🤖", "ChatGPT Plus Renew", "1 Month"),
    "chatgpt_biz": ("🤖", "ChatGPT Business", "1 Month"),
    "spotify_2": ("🎵", "Spotify", "2 Months"),
    "spotify_3": ("🎵", "Spotify", "3 Months"),
    "expressvpn": ("🛡️", "Express VPN", "1 Month"),
    "expressvpn_year": ("🛡️", "Express VPN", "1 Year"),
    "canva": ("🎨", "Canva Edu", "Lifetime"),
    "picsart": ("🖼️", "Picsart", "1 Month"),
    "manus": ("🤖", "Manus", "7 Days - 8000 Credit")
}

DEFAULT_PRICES = {
    "capcut": 6000, "alight": 1000, "chatgpt_go": 16500, "chatgpt_renew": 35000, "chatgpt_biz": 25000,
    "spotify_2": 9000, "spotify_3": 9000, "gemini_pro": 8000, "gemini_veo": 16000, "zoom": 2000,
    "grok_30": 14500, "youtube": 8000, "expressvpn": 1500, "expressvpn_year": 10000, "canva": 4000,
    "picsart": 7000, "manus": 10000
}

# --- Database Management ---
def save_db(file, data):
    with open(file, "w", encoding="utf-8") as f: json.dump(data, f, indent=4)

def load_db(file):
    if not os.path.exists(file): return {}
    with open(file, "r", encoding="utf-8") as f:
        try: return json.load(f)
        except: return {}

def toggle_visibility(prod):
    db = load_db(SETTINGS_FILE)
    hidden = db.get("hidden_prods", [])
    if prod in hidden: hidden.remove(prod)
    else: hidden.append(prod)
    db["hidden_prods"] = hidden
    save_db(SETTINGS_FILE, db)

def is_hidden(prod): return prod in load_db(SETTINGS_FILE).get("hidden_prods", [])
def get_stock(prod): return load_db(STOCK_FILE).get(prod, [])

def pop_stock(prod):
    db = load_db(STOCK_FILE)
    if prod not in db or len(db[prod]) == 0: return None
    acc = db[prod].pop(0) 
    save_db(STOCK_FILE, db)
    return acc

def add_user(uid, name):
    db = load_db(USERS_FILE)
    if str(uid) not in db:
        db[str(uid)] = {"name": name, "joined": datetime.now(pytz.timezone('Asia/Yangon')).strftime("%Y-%m-%d %H:%M"), "is_authorized": False, "is_banned": False}
        save_db(USERS_FILE, db)

def is_user_authorized(uid):
    if uid == ADMIN_ID: return True
    users_db = load_db(USERS_FILE)
    return users_db.get(str(uid), {}).get("is_authorized", False)

def is_banned(uid):
    if uid == ADMIN_ID: return False
    users_db = load_db(USERS_FILE)
    return users_db.get(str(uid), {}).get("is_banned", False)

def add_order_history(uid, oid, prod_desc, status, date_str):
    db = load_db(HISTORY_FILE)
    if str(uid) not in db: db[str(uid)] = []
    db[str(uid)].append({"oid": oid, "desc": prod_desc, "status": status, "date": date_str})
    save_db(HISTORY_FILE, db)

def get_wallet_balance(uid): return load_db(USERS_FILE).get(str(uid), {}).get("balance", 0)

def add_wallet_balance(uid, amount):
    db = load_db(USERS_FILE)
    if str(uid) not in db: db[str(uid)] = {"name": "", "joined": "", "is_authorized": True, "is_banned": False, "balance": 0}
    db[str(uid)]["balance"] = db[str(uid)].get("balance", 0) + amount
    save_db(USERS_FILE, db)

def deduct_wallet_balance(uid, amount):
    db = load_db(USERS_FILE)
    if str(uid) not in db: return False
    current = db[str(uid)].get("balance", 0)
    if current < amount: return False
    db[str(uid)]["balance"] = current - amount
    save_db(USERS_FILE, db)
    return True

def get_bot_status(): return load_db(SETTINGS_FILE).get("bot_status", "on")
def set_bot_status(status):
    db = load_db(SETTINGS_FILE)
    db["bot_status"] = status
    save_db(SETTINGS_FILE, db)

def get_price(prod): 
    custom_db = load_db(CUSTOM_PRODS_FILE)
    fallback_price = custom_db[prod]["price"] if prod in custom_db else DEFAULT_PRICES.get(prod, 0)
    return load_db(SETTINGS_FILE).get("prices", {}).get(prod, fallback_price)

def set_price(prod, amount):
    db = load_db(SETTINGS_FILE)
    if "prices" not in db: db["prices"] = {}
    db["prices"][prod] = amount
    save_db(SETTINGS_FILE, db)

def format_acc_details(raw_data):
    raw = str(raw_data).strip()
    if ":" in raw:
        parts = raw.split(":", 1)
        return f"{E_EMAIL_PREM} <b>Email:</b>\n<code>{parts[0].strip()}</code>\n\n{E_PASS_PREM} <b>Password:</b>\n<code>{parts[1].strip()}</code>"
    elif "\n" in raw:
        parts = raw.split("\n", 1)
        return f"{E_EMAIL_PREM} <b>Email:</b>\n<code>{parts[0].strip()}</code>\n\n{E_PASS_PREM} <b>Password:</b>\n<code>{parts[1].strip()}</code>"
    return f"<code>{raw}</code>"

# --- Raw API Requests ---
def send_styled(chat_id, text, kb_json, mid=None):
    markup_str = json.dumps(kb_json) if isinstance(kb_json, dict) else kb_json
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "reply_markup": markup_str, "link_preview_options": {"is_disabled": True}}
    if mid:
        payload["message_id"] = mid
        res = requests.post(f"https://api.telegram.org/bot{API_TOKEN}/editMessageText", json=payload)
        if not res.json().get('ok'):
            requests.post(f"https://api.telegram.org/bot{API_TOKEN}/deleteMessage", json={"chat_id": chat_id, "message_id": mid})
            del payload["message_id"]
            return requests.post(f"https://api.telegram.org/bot{API_TOKEN}/sendMessage", json=payload)
        return res
    else: return requests.post(f"https://api.telegram.org/bot{API_TOKEN}/sendMessage", json=payload)

def send_photo_with_raw_keyboard(chat_id, photo_url, caption, reply_markup=None):
    payload = {"chat_id": chat_id, "photo": photo_url, "caption": caption, "parse_mode": "HTML"}
    if reply_markup: payload["reply_markup"] = json.dumps(reply_markup)
    res = requests.post(f"https://api.telegram.org/bot{API_TOKEN}/sendPhoto", data=payload)
    if not res.json().get('ok'):
        payload_text = {"chat_id": chat_id, "text": caption, "parse_mode": "HTML"}
        if reply_markup: payload_text["reply_markup"] = json.dumps(reply_markup)
        requests.post(f"https://api.telegram.org/bot{API_TOKEN}/sendMessage", data=payload_text)

# --- Access Prompt Function ---
def send_access_prompt(chat_id, mid=None):
    text = (
        "⚠️ <b>သင်သည် reseller program auto approved ကို အသုံးပြုနိုင်ရန် access code လိုအပ်ပါသည် ။</b>\n\n"
        "🔑 access code အား @minkhant8792 တွင်တောင်းခံပါ သို့မဟုတ် Code ရရှိပါက <code>/access CODE</code> ဟု ပေးပို့ပါ။"
    )
    kb = {"inline_keyboard": [[
        {"text": "Contact Admin", "url": "https://t.me/minkhant8792"}
    ]]}
    send_styled(chat_id, text, kb, mid)

# --- Keyboards Layout ---
def get_main_menu(uid):
    rows = []
    all_prods = [
        ("CapCut", "capcut"), ("Alight Motion", "alight"), ("ChatGPT", "chatgpt"), ("Spotify", "spotify"),
        ("Grok", "grok"), ("Gemini", "gemini"), ("YouTube", "youtube"), ("Zoom", "zoom"),
        ("Express VPN", "expressvpn"), ("Canva Edu", "canva"), ("Picsart", "picsart"), ("Manus 7D", "manus")
    ]
    
    custom_db = load_db(CUSTOM_PRODS_FILE)
    for k, v in custom_db.items(): all_prods.append((v["name"], k))
        
    visible_prods = [p for p in all_prods if not is_hidden(p[1])]
    for i in range(0, len(visible_prods), 2):
        row = []
        for p in visible_prods[i:i+2]: row.append({"text": p[0], "callback_data": f"prod_{p[1]}"})
        rows.append(row)
        
    if uid == ADMIN_ID:
        rows.append([{"text": "➕ Add Stock", "callback_data": "admin_stock_btn"}, {"text": "👁 Visibility", "callback_data": "admin_vis_btn"}])
        rows.append([
            {"text": "📦 ➕ Add New Product", "callback_data": "admin_add_prod_btn"},
            {"text": "🗑 Delete Product", "callback_data": "admin_del_prod_menu"}
        ])
        
    rows.append([{"text": "💳 Deposit", "callback_data": "deposit_start"}])
    rows.append([{"text": "💰 Balance", "callback_data": "check_balance"}])
    rows.append([{"text": "🔄 Refresh", "callback_data": "refresh_menu"}])
    return {"inline_keyboard": rows}

def contact_admin_kb(back_data="back_home"):
    return {"inline_keyboard": [[{"text": "Contact Admin", "url": "https://t.me/minkhant8792"}], [{"text": "Back", "callback_data": back_data, "style": "danger"}]]}

# --- Control Commands (Admin Only) ---
@bot.message_handler(commands=['off'])
def bot_off_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    set_bot_status("off")
    users_db = load_db(USERS_FILE)
    msg = "⚠️ <b>ဆိုင်ပိတ်ပါပြီ မနက် ၉ ခွဲမှ ဖွင့်ပါမယ်ခင်မျာ</b>"
    success = 0
    for uid_str in users_db.keys():
        try:
            bot.send_message(int(uid_str), msg, parse_mode="HTML")
            success += 1
            time.sleep(0.02)
        except: pass
    bot.reply_to(m, f"✅ ဆိုင်ပိတ်ပြီးပါပြီ။ User {success} ဆီစာပို့ပြီး။", parse_mode="HTML")

@bot.message_handler(commands=['on'])
def bot_on_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    set_bot_status("on")
    users_db = load_db(USERS_FILE)
    msg = "🎉 <b>ဆိုင်ဖွင့်ပါပြီခင်ဗျာ</b>"
    success = 0
    for uid_str in users_db.keys():
        try:
            bot.send_message(int(uid_str), msg, parse_mode="HTML")
            success += 1
            time.sleep(0.02)
        except: pass
    bot.reply_to(m, f"✅ ဆိုင်ဖွင့်ပြီးပါပြီ။ User {success} ဆီစာပို့ပြီး။", parse_mode="HTML")

# --- Admin Command: /approve <user_id> ---
@bot.message_handler(commands=['approve'])
def approve_user_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    parts = m.text.strip().split()
    if len(parts) < 2:
        bot.reply_to(m, "⚠️ ကျေးဇူးပြု၍ User ID ထည့်သွင်းပေးပါခင်ဗျာ။\nဥပမာ: <code>/approve 123456789</code>", parse_mode="HTML")
        return
    try:
        target_uid = str(int(parts[1]))
    except ValueError:
        bot.reply_to(m, "⚠️ User ID မှာ ဂဏန်းဖြစ်ရပါမည်။", parse_mode="HTML")
        return
    
    users_db = load_db(USERS_FILE)
    if target_uid not in users_db:
        users_db[target_uid] = {"name": "", "joined": "", "is_authorized": True, "is_banned": False, "balance": 0}
    else:
        users_db[target_uid]["is_authorized"] = True
    save_db(USERS_FILE, users_db)
    
    bot.reply_to(m, f"✅ User ID <code>{target_uid}</code> အား Bot အသုံးပြုခွင့် (Approved) ပေးလိုက်ပါပြီ။", parse_mode="HTML")
    try:
        bot.send_message(int(target_uid), "🎉 <b>သင်၏ Account ကို Admin မှ Approved လုပ်ပေးလိုက်ပါပြီ။ ယခုအခါ Bot ကို အပြည့်အစုံ အသုံးပြုနိုင်ပါပြီခင်ဗျာ။</b>", parse_mode="HTML")
    except:
        pass

# --- Admin Command: /ban <user_id> ---
@bot.message_handler(commands=['ban'])
def ban_user_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    parts = m.text.strip().split()
    if len(parts) < 2:
        bot.reply_to(m, "⚠️ ကျေးဇူးပြု၍ User ID ထည့်သွင်းပေးပါခင်ဗျာ။\nဥပမာ: <code>/ban 123456789</code>", parse_mode="HTML")
        return
    try:
        target_uid = str(int(parts[1]))
    except ValueError:
        bot.reply_to(m, "⚠️ User ID မှာ ဂဏန်းဖြစ်ရပါမည်။", parse_mode="HTML")
        return
    
    users_db = load_db(USERS_FILE)
    if target_uid not in users_db:
        users_db[target_uid] = {"name": "", "joined": "", "is_authorized": False, "is_banned": True, "balance": 0}
    else:
        users_db[target_uid]["is_banned"] = True
    save_db(USERS_FILE, users_db)
    bot.reply_to(m, f"✅ User ID <code>{target_uid}</code> အား Bot အသုံးပြုခွင့်မှ ပိတ်ပင် (Ban) လိုက်ပါပြီ။", parse_mode="HTML")

# --- Admin Command: /unban <user_id> ---
@bot.message_handler(commands=['unban'])
def unban_user_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    parts = m.text.strip().split()
    if len(parts) < 2:
        bot.reply_to(m, "⚠️ ကျေးဇူးပြု၍ User ID ထည့်သွင်းပေးပါခင်ဗျာ။\nဥပမာ: <code>/unban 123456789</code>", parse_mode="HTML")
        return
    try:
        target_uid = str(int(parts[1]))
    except ValueError:
        bot.reply_to(m, "⚠️ User ID မှာ ဂဏန်းဖြစ်ရပါမည်။", parse_mode="HTML")
        return
    
    users_db = load_db(USERS_FILE)
    if target_uid in users_db:
        users_db[target_uid]["is_banned"] = False
        save_db(USERS_FILE, users_db)
        bot.reply_to(m, f"✅ User ID <code>{target_uid}</code> အား ပိတ်ပင်မှုမှ ပြန်လည်ရုပ်သိမ်း (Unban) ပြီးပါပြီ။", parse_mode="HTML")
    else:
        bot.reply_to(m, f"⚠️ User ID <code>{target_uid}</code> ကို Database ထဲတွင် မတွေ့ရပါ။", parse_mode="HTML")

# --- Admin Command: /setprice <product> <price> ---
@bot.message_handler(commands=['setprice'])
def setprice_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    parts = m.text.strip().split()
    if len(parts) < 3:
        bot.reply_to(m, "⚠️ ပုံစံအမှန်ဖြင့် ရိုက်ထည့်ပါခင်ဗျာ။\nဥပမာ: <code>/setprice capcut 7000</code>", parse_mode="HTML")
        return
    prod = parts[1].strip().lower()
    try:
        price = int(parts[2].strip().replace(",", ""))
    except ValueError:
        bot.reply_to(m, "⚠️ ဈေးနှုန်းသည် ဂဏန်းသီးသန့် ဖြစ်ရပါမည်။", parse_mode="HTML")
        return
    
    set_price(prod, price)
    bot.reply_to(m, f"✅ Product: <b>{prod}</b> ၏ ဈေးနှုန်းကို <b>{price:,} MMK</b> သို့ အောင်မြင်စွာ ပြောင်းလဲသတ်မှတ်ပြီးပါပြီ။", parse_mode="HTML")

# --- Admin Command: /gen or /genkey ---
@bot.message_handler(commands=['gen', 'genkey'])
def gen_key_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    code = f"NK-{''.join(random.choices(string.digits, k=5))}"
    keys_db = load_db(KEYS_FILE)
    if not isinstance(keys_db, list):
        keys_db = []
    keys_db.append(code)
    save_db(KEYS_FILE, keys_db)
    bot.reply_to(m, f"🔑 <b>New Access Code Generated:</b>\n<code>{code}</code>", parse_mode="HTML")

# --- User Command: /access <code> ---
@bot.message_handler(commands=['access'])
def access_cmd(m):
    uid = m.from_user.id
    if is_banned(uid):
        bot.reply_to(m, "❌ <b>သင်သည် ဤ Bot ကို အသုံးပြုခွင့် ပိတ်ပင်ခံထားရပါသည် (Banned)။</b>", parse_mode="HTML")
        return
        
    parts = m.text.strip().split()
    if len(parts) < 2:
        bot.reply_to(m, "⚠️ ကျေးဇူးပြု၍ Access Code ထည့်သွင်းပေးပါခင်ဗျာ။\nဥပမာ: <code>/access NK-00977</code>", parse_mode="HTML")
        return
    code = parts[1].strip()
    
    keys_db = load_db(KEYS_FILE)
    if not isinstance(keys_db, list):
        keys_db = []
        
    if code in keys_db:
        keys_db.remove(code)
        save_db(KEYS_FILE, keys_db)
        
        users_db = load_db(USERS_FILE)
        if str(uid) not in users_db:
            users_db[str(uid)] = {"name": m.from_user.first_name, "joined": datetime.now(pytz.timezone('Asia/Yangon')).strftime("%Y-%m-%d %H:%M"), "is_authorized": True, "is_banned": False}
        else:
            users_db[str(uid)]["is_authorized"] = True
        save_db(USERS_FILE, users_db)
        
        bot.reply_to(m, "✅ <b>Access Code အောင်မြင်စွာ အတည်ပြုပြီးပါပြီ။ Bot ကို အစအဆုံး အသုံးပြုနိုင်ပါပြီခင်ဗျာ။</b>", parse_mode="HTML")
        start_cmd(m)
    else:
        bot.reply_to(m, "❌ <b>Access Code မှားယွင်းနေပါသည် သို့မဟုတ် အသုံးပြီးသား ဖြစ်နေပါသည်ခင်ဗျာ။</b>", parse_mode="HTML")

_pending_alert = {}
@bot.message_handler(commands=['alert'])
def alert_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    raw = m.text.strip()
    alert_text = raw.split('\n', 1)[1].strip() if '\n' in raw else (raw.split(' ', 1)[1].strip() if len(raw.split(' ', 1)) > 1 else "")
    if alert_text:
        _pending_alert[ADMIN_ID] = alert_text
        _show_alert_preview(m.chat.id, alert_text)
    else:
        sent = bot.send_message(m.chat.id, "🔔 <b>Alert message ရိုက်ထည့်ပါ:</b>", parse_mode="HTML")
        bot.register_next_step_handler(sent, _process_alert_input)

def _show_alert_preview(chat_id, alert_text):
    preview = f"🔥 <b>Preview:</b>\n━━━━━━━━━━━━━━━━━━\n\n🔔 <b>ALERT</b>\n\n{alert_text}\n\n━━━━━━━━━━━━━━━━━━\nConfirm လုပ်မည်လား?"
    kb = {"inline_keyboard": [[{"text": "✅ Send to All", "callback_data": "alert_confirm", "style": "success"}, {"text": "❌ Cancel", "callback_data": "alert_cancel", "style": "danger"}]]}
    send_styled(chat_id, preview, kb)

def _process_alert_input(m):
    if m.from_user.id != ADMIN_ID or not m.text: return
    _pending_alert[ADMIN_ID] = m.text.strip()
    _show_alert_preview(m.chat.id, m.text.strip())

def _do_alert_broadcast(admin_chat_id, alert_text):
    users_db = load_db(USERS_FILE)
    all_users = list(users_db.keys())
    full_msg = f"🔔 <b>ALERT</b>\n\n{alert_text}"
    success, failed = 0, 0
    for uid_str in all_users:
        try:
            bot.send_message(int(uid_str), full_msg, parse_mode="HTML")
            success += 1
            time.sleep(0.03)
        except: failed += 1
    bot.send_message(admin_chat_id, f"✅ <b>Alert Sent Successfully!</b>\n\n🟢 Success: <b>{success}</b> users\n🔴 Failed: <b>{failed}</b> users", parse_mode="HTML")

@bot.message_handler(commands=['start'])
def start_cmd(m):
    uid = m.from_user.id
    if uid != ADMIN_ID and is_banned(uid):
        bot.send_message(m.chat.id, "❌ <b>သင်သည် ဤ Bot ကို အသုံးပြုခွင့် ပိတ်ပင်ခံထားရပါသည် (Banned)။</b>", parse_mode="HTML")
        return
        
    if uid != ADMIN_ID and get_bot_status() == "off":
        bot.send_message(m.chat.id, "🔒 <b>ဆိုင်ပိတ်ပါပြီ မနက် ၉ ခွဲမှ ဖွင့်ပါမယ်ခင်မျာ</b>", parse_mode="HTML")
        return
    add_user(uid, m.from_user.first_name)
    
    if uid != ADMIN_ID and not is_user_authorized(uid):
        send_access_prompt(m.chat.id)
        return

    reply_markup = {"keyboard": [[{"text": "Discover Products"}], [{"text": "Contact Admin"}, {"text": "My Info"}], [{"text": "Order History"}], [{"text": "Help"}, {"text": "Main Menu"}]], "resize_keyboard": True}
    send_photo_with_raw_keyboard(m.chat.id, "", f"{m.from_user.first_name} — Hope your day is going smoothly", reply_markup)
    send_styled(m.chat.id, f"{E_STORE} <b>Discover our products:</b>", get_main_menu(uid))

@bot.message_handler(func=lambda m: m.text and any(btn in m.text for btn in ["Discover", "Contact", "My Info", "History", "Help", "Main Menu"]))
def text_reply(m):
    uid = m.from_user.id
    if uid != ADMIN_ID and is_banned(uid):
        bot.send_message(m.chat.id, "❌ <b>သင်သည် ဤ Bot ကို အသုံးပြုခွင့် ပိတ်ပင်ခံထားရပါသည် (Banned)။</b>", parse_mode="HTML")
        return

    if uid != ADMIN_ID and get_bot_status() == "off":
        bot.send_message(m.chat.id, "🔒 <b>ဆိုင်ပိတ်ပါပြီ မနက် ၉ ခွဲမှ ဖွင့်ပါမယ်ခင်မျာ</b>", parse_mode="HTML")
        return
    
    if uid != ADMIN_ID and not is_user_authorized(uid):
        send_access_prompt(m.chat.id)
        return

    text = m.text
    if "Discover" in text or "Main Menu" in text: send_styled(m.chat.id, f"{E_WELCOME} <b>Welcome to Niko Digital Store Bot!</b>", get_main_menu(uid))
    elif "Contact" in text: send_styled(m.chat.id, "<b>Contact Admin</b>\n@minkhant8792", contact_admin_kb())
    elif "My Info" in text: send_styled(m.chat.id, f"{E_MYINFO} <b>My Info</b>\n💰 <b>Balance:</b> {get_wallet_balance(uid):,} MMK", contact_admin_kb())

# --- Callback Actions ---
@bot.callback_query_handler(func=lambda call: True)
def query_handler(call):
    uid, cid, mid = call.from_user.id, call.message.chat.id, call.message.message_id
    data = call.data
    
    if uid != ADMIN_ID and is_banned(uid):
        try: bot.answer_callback_query(call.id, text="သင်သည် Bot အသုံးပြုခွင့် ပိတ်ပင်ခံထားရပါသည် ။", show_alert=True)
        except: pass
        return

    if uid != ADMIN_ID and get_bot_status() == "off":
        try: bot.answer_callback_query(call.id, text="ဆိုင်ပိတ်ပါပြီ မနက် ၉ ခွဲမှ ဖွင့်ပါမယ်ခင်မျာ", show_alert=True)
        except: pass
        return

    try: bot.answer_callback_query(call.id)
    except: pass

    if data == "dismiss_noti":
        try: bot.delete_message(cid, mid)
        except: pass
        return

    if data == "alert_confirm" and uid == ADMIN_ID:
        alert_text = _pending_alert.pop(ADMIN_ID, None)
        if not alert_text:
            send_styled(cid, "⚠️ စာသား မရှိတော့ပါ။ /alert command ကို ပြန်သုံးပါ။", {"inline_keyboard": []}, mid)
            return
        send_styled(cid, "🚀 <b>Sending alert broadcast... ခဏစောင့်ပါ။</b>", {"inline_keyboard": []}, mid)
        _do_alert_broadcast(cid, alert_text)
        return

    if data == "alert_cancel" and uid == ADMIN_ID:
        _pending_alert.pop(ADMIN_ID, None)
        send_styled(cid, "❌ <b>Alert အား ဖျက်သိမ်းလိုက်ပါပြီ။</b>", {"inline_keyboard": []}, mid)
        return

    if data == "admin_del_prod_menu" and uid == ADMIN_ID:
        custom_db = load_db(CUSTOM_PRODS_FILE)
        if not custom_db:
            bot.send_message(cid, "⚠️ <b>ဖျက်စရာ Product အသစ် လုံးဝမရှိသေးပါဗျာ။</b>", parse_mode="HTML")
            return
        kb = {"inline_keyboard": []}
        for k, v in custom_db.items():
            kb["inline_keyboard"].append([{"text": f"❌ {v['name']}", "callback_data": f"delprod_{k}"}])
        kb["inline_keyboard"].append([{"text": "Back", "callback_data": "back_home", "style": "danger"}])
        send_styled(cid, "🗑️ <b>အပြီးတိုင်ဖျက်လိုသော Product ကို ရွေးချယ်ပါ:</b>\n(⚠️ ဖျက်ပြီးပါက အကောင့်နှင့် Stock များပါ အပြီးပျက်သွားမည်)", kb, mid)
        return

    if data.startswith("delprod_") and uid == ADMIN_ID:
        p_key = data.replace("delprod_", "")
        custom_db = load_db(CUSTOM_PRODS_FILE)
        if p_key in custom_db:
            p_name = custom_db[p_key]["name"]
            del custom_db[p_key]
            save_db(CUSTOM_PRODS_FILE, custom_db)
            
            settings_db = load_db(SETTINGS_FILE)
            if "prices" in settings_db and p_key in settings_db["prices"]:
                del settings_db["prices"][p_key]
                save_db(SETTINGS_FILE, settings_db)
                
            stock_db = load_db(STOCK_FILE)
            if p_key in stock_db:
                del stock_db[p_key]
                save_db(STOCK_FILE, stock_db)

            bot.answer_callback_query(call.id, text=f"✅ {p_name} ကို အပြီးတိုင်ဖျက်လိုက်ပါပြီ။", show_alert=True)
            send_styled(cid, f"{E_STORE} <b>Discover our products:</b>", get_main_menu(uid), mid)
        return

    # Check user authorization for callback queries
    access_exempt = (uid == ADMIN_ID or data.startswith("dep_") or data.startswith("approve_") or data.startswith("reject_") or data in ("alert_confirm", "alert_cancel", "admin_add_prod_btn", "admin_del_prod_menu") or data.startswith("delprod_") or data == "back_home")
    if not access_exempt and not is_user_authorized(uid):
        send_access_prompt(cid, mid)
        return

    if data == "admin_add_prod_btn" and uid == ADMIN_ID:
        sent = bot.send_message(cid, "📝 <b>ထည့်သွင်းလိုသော Product နာမည်အသစ်ကို ရိုက်ထည့်ပါ:</b>\n(ဥပမာ- <code>Netflix Premium</code>)", parse_mode="HTML")
        bot.register_next_step_handler(sent, process_add_prod_name)
        return

    if data.startswith("prod_"):
        stock_map = {
            "prod_capcut": ["capcut"], "prod_alight": ["alight"], "prod_youtube": ["youtube"], "prod_zoom": ["zoom"],
            "prod_chatgpt": ["chatgpt_plus", "chatgpt_renew", "chatgpt_biz"], "prod_spotify": ["spotify_2", "spotify_3"],
            "prod_grok": ["grok_30"], "prod_gemini": ["gemini_pro", "gemini_veo"], "prod_expressvpn": ["expressvpn", "expressvpn_year"],
            "prod_canva": ["canva"], "prod_picsart": ["picsart"], "prod_manus": ["manus"]
        }
        current_key = data.replace("prod_", "")
        check_keys = stock_map[data] if data in stock_map else [current_key]
        if all(len(load_db(STOCK_FILE).get(k, [])) == 0 for k in check_keys):
            send_styled(cid, "⚠️ <b>Out of Stock!</b>", contact_admin_kb("back_home"), mid)
            return

    if data == "back_home" or data == "refresh_menu": send_styled(cid, f"{E_STORE} <b>Discover our products:</b>", get_main_menu(uid), mid)
    elif data == "prod_capcut": send_styled(cid, f"<b>CapCut Premium:</b>", {"inline_keyboard": [[{"text": f"Team 35D | {get_price('capcut'):,} MMK", "callback_data": f"buy_acc_capcut_{get_price('capcut')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "prod_alight": send_styled(cid, f"<b>Alight Motion:</b>", {"inline_keyboard": [[{"text": f"Private 1Y | {get_price('alight'):,} MMK", "callback_data": f"buy_acc_alight_{get_price('alight')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "prod_chatgpt":
        kb = {"inline_keyboard": [[{"text": f"Go 3M | {get_price('chatgpt_go'):,} MMK", "callback_data": f"buy_acc_chatgpt_go_{get_price('chatgpt_go')}"}], [{"text": f"Plus Renew 1M | {get_price('chatgpt_renew'):,} MMK", "callback_data": f"buy_acc_chatgpt_renew_{get_price('chatgpt_renew')}"}], [{"text": f"Biz 1M | {get_price('chatgpt_biz'):,} MMK", "callback_data": f"buy_acc_chatgpt_biz_{get_price('chatgpt_biz')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}
        send_styled(cid, f"<b>Select a plan:</b>", kb, mid)
    elif data == "prod_spotify":
        kb = {"inline_keyboard": [[{"text": f"Spotify 2M | {get_price('spotify_2'):,} MMK", "callback_data": f"buy_acc_spotify_2_{get_price('spotify_2')}"}], [{"text": f"Spotify 3M | {get_price('spotify_3'):,} MMK", "callback_data": f"buy_acc_spotify_3_{get_price('spotify_3')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}
        send_styled(cid, f"<b>Spotify:</b>", kb, mid)
    elif data == "prod_gemini":
        kb = {"inline_keyboard": [[{"text": f"Gemini Pro 1Y | {get_price('gemini_pro'):,} MMK", "callback_data": f"buy_acc_gemini_pro_{get_price('gemini_pro')}"}], [{"text": f"Veo3 Ultra | {get_price('gemini_veo'):,} MMK", "callback_data": f"buy_acc_gemini_veo_{get_price('gemini_veo')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}
        send_styled(cid, f"<b>Select Gemini Plan:</b>", kb, mid)
    elif data == "prod_zoom": send_styled(cid, f"<b>Zoom Premium:</b>", {"inline_keyboard": [[{"text": f"100p | {get_price('zoom'):,} MMK", "callback_data": f"buy_acc_zoom_{get_price('zoom')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "prod_grok": send_styled(cid, f"<b>Grok Select Plan:</b>", {"inline_keyboard": [[{"text": f"Super 30D | {get_price('grok_30'):,} MMK", "callback_data": f"buy_acc_grok_30_{get_price('grok_30')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "prod_youtube": send_styled(cid, f"<b>YouTube Premium:</b>", {"inline_keyboard": [[{"text": f"Premium 1M | {get_price('youtube'):,} MMK", "callback_data": f"buy_acc_youtube_{get_price('youtube')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "prod_expressvpn":
        kb = {"inline_keyboard": [[{"text": f"1 Month | {get_price('expressvpn'):,} MMK", "callback_data": f"buy_acc_expressvpn_{get_price('expressvpn')}"}], [{"text": f"1 Year | {get_price('expressvpn_year'):,} MMK", "callback_data": f"buy_acc_expressvpn_year_{get_price('expressvpn_year')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}
        send_styled(cid, f"<b>Express VPN:</b>", kb, mid)
    elif data == "prod_canva": send_styled(cid, f"<b>Canva Edu:</b>", {"inline_keyboard": [[{"text": f"Lifetime | {get_price('canva'):,} MMK", "callback_data": f"buy_acc_canva_{get_price('canva')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "prod_picsart": send_styled(cid, f"<b>Picsart:</b>", {"inline_keyboard": [[{"text": f"1 Month | {get_price('picsart'):,} MMK", "callback_data": f"buy_acc_picsart_{get_price('picsart')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "prod_manus": send_styled(cid, f"<b>Manus 7D:</b>", {"inline_keyboard": [[{"text": f"7 Days | {get_price('manus'):,} MMK", "callback_data": f"buy_acc_manus_{get_price('manus')}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)

    elif data.startswith("prod_") and data.replace("prod_", "") in load_db(CUSTOM_PRODS_FILE):
        p_key = data.replace("prod_", "")
        p_info = load_db(CUSTOM_PRODS_FILE)[p_key]
        send_styled(cid, f"{p_info.get('emoji', '📦')} <b>{p_info['name']}:</b>", {"inline_keyboard": [[{"text": f"Buy Now | {get_price(p_key):,} MMK", "callback_data": f"buy_acc_{p_key}_{get_price(p_key)}"}], [{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)

    elif data == "admin_stock_btn" and uid == ADMIN_ID:
        prods = [("CapCut", "capcut"), ("Alight", "alight"), ("Gemini Pro", "gemini_pro"), ("Gemini Veo", "gemini_veo"), ("Zoom", "zoom"), ("Grok 30D", "grok_30"), ("YouTube", "youtube"), ("CGPT Go", "chatgpt_go"), ("CGPT Renew", "chatgpt_renew"), ("CGPT Biz", "chatgpt_biz"), ("Spotify 2M", "spotify_2"), ("Spotify 3M", "spotify_3"), ("Express VPN 1M", "expressvpn"), ("Express VPN 1Y", "expressvpn_year"), ("Canva Edu", "canva"), ("Picsart", "picsart"), ("Manus 7D", "manus")]
        custom_db = load_db(CUSTOM_PRODS_FILE)
        for k, v in custom_db.items(): prods.append((v["name"], k))
        kb = {"inline_keyboard": [[{"text": n, "callback_data": f"astk_{p}"}] for n, p in prods] + [[{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}
        send_styled(cid, "<b>Admin: Select product to add stock:</b>", kb, mid)
    elif data.startswith("astk_") and uid == ADMIN_ID:
        p = data.split("_", 1)[1]
        sent = bot.send_message(cid, f"✍️ Send account details for <b>{p.upper()}</b>:", parse_mode="HTML")
        bot.register_next_step_handler(sent, process_stock, p)
    elif data == "admin_vis_btn" and uid == ADMIN_ID:
        prods = [("CapCut", "capcut"), ("Alight", "alight"), ("ChatGPT", "chatgpt"), ("Spotify", "spotify"), ("Grok", "grok"), ("Gemini", "gemini"), ("YouTube", "youtube"), ("Zoom", "zoom"), ("Express VPN 1M", "expressvpn"), ("Express VPN 1Y", "expressvpn_year"), ("Canva Edu", "canva"), ("Picsart", "picsart"), ("Manus 7D", "manus")]
        custom_db = load_db(CUSTOM_PRODS_FILE)
        for k, v in custom_db.items(): prods.append((v["name"], k))
        kb = {"inline_keyboard": [[{"text": f"{n} [{'🔴 Hidden' if is_hidden(p) else '🟢 Visible'}]", "callback_data": f"tvis_{p}"}] for n, p in prods] + [[{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}
        send_styled(cid, f"<b>Manage Visibility:</b>", kb, mid)
    elif data.startswith("tvis_") and uid == ADMIN_ID:
        p = data.split("_")[1]
        toggle_visibility(p)
        query_handler(types.CallbackQuery(id=call.id, from_user=call.from_user, data="admin_vis_btn", chat_instance=call.chat_instance, message=call.message, json_string=""))

    elif data.startswith("buy_acc_"):
        stripped = data[8:]
        last_us_idx = stripped.rfind('_')
        prod, price = stripped[:last_us_idx], int(stripped[last_us_idx+1:])
        if not get_stock(prod):
            send_styled(cid, "⚠️ <b>Out of Stock!</b>", contact_admin_kb("back_home"), mid)
            return
        balance = get_wallet_balance(uid)
        if balance >= price:
            acc = pop_stock(prod)
            if not acc: return
            deduct_wallet_balance(uid, price)
            oid = ''.join(random.choices(string.digits, k=5))
            custom_db = load_db(CUSTOM_PRODS_FILE)
            if prod in custom_db:
                info = (custom_db[prod].get("emoji", "📦"), custom_db[prod]["name"], "Premium Account")
            else:
                info = PROD_INFO.get(prod, ("🛍️", prod.replace('_', ' ').title(), ""))
            text = f"✅ <b>Order confirmed via Balance!</b>\n\n{info[0]} <b>{info[1]} — {info[2]}</b>\nOrder ID: #{oid}\n\n<b>Your account:</b>\n{format_acc_details(acc['data'])}\n\n💰 Balance: {get_wallet_balance(uid):,} MMK"
            add_order_history(uid, oid, info[1], "confirmed", datetime.now(pytz.timezone('Asia/Yangon')).strftime('%Y-%m-%d'))
            send_styled(cid, text, {"inline_keyboard": [[{"text": "Contact Admin", "url": "https://t.me/minkhant8792"}]]}, mid)
            return
        oid = ''.join(random.choices(string.digits, k=5))
        pending = load_db(PENDING_FILE)
        pending[oid] = {"uid": uid, "product": prod, "total": price, "qty": 1}
        save_db(PENDING_FILE, pending)
        kb = {"inline_keyboard": [[{"text": "Wave Pay", "callback_data": f"pay_wav_{oid}"}], [{"text": "KPay", "callback_data": f"pay_kpy_{oid}"}], [{"text": "Cancel Order", "callback_data": "back_home", "style": "danger"}]]}
        custom_db = load_db(CUSTOM_PRODS_FILE)
        if prod in custom_db:
            info = (custom_db[prod].get("emoji", "📦"), custom_db[prod]["name"], "Premium Account")
        else:
            info = PROD_INFO.get(prod, ("🛍️", prod.replace('_', ' ').title(), ""))
        summary = f"📦 <b>Order Summary</b>\n\n{info[0]} {info[1]} - {info[2]}\nTotal: <b>{price:,} MMK</b>\nOrder ID: #{oid}\n\nSelect Payment Method:"
        send_styled(cid, summary, kb, mid)

    elif data.startswith("pay_"):
        parts = data.split("_")
        method, oid = parts[1], parts[-1]
        pending = load_db(PENDING_FILE)
        if not oid in pending: return
        order = pending[oid]
        custom_db = load_db(CUSTOM_PRODS_FILE)
        if order['product'] in custom_db:
            info = (custom_db[order['product']].get("emoji", "📦"), custom_db[order['product']]["name"], "Premium Account")
        else:
            info = PROD_INFO.get(order['product'], ("🛍️", order['product'].title(), ""))
        summary = f"{info[0]} {info[1]}\nPrice: <b>{order['total']:,} MMK</b>\nOrder ID: #{oid}\n\n"
        summary += f"{E_WAVE if method=='wav' else E_KPAY} Pay via {'Wave Pay' if method=='wav' else 'KPay'}\n\nAccount: <code>09682764695</code>\nName: Ko Thant Zin Maung\n\n📸 Please send your payment screenshot to complete."
        send_styled(cid, summary, {"inline_keyboard": [[{"text": "Cancel Order", "callback_data": "back_home", "style": "danger"}]]}, mid)

    elif data == "check_balance":
        db = load_db(USERS_FILE)
        send_styled(cid, f"Your Balance — <b>{db.get(str(uid), {}).get('balance', 0):,} MMK</b>", {"inline_keyboard": [[{"text": "Back", "callback_data": "back_home", "style": "danger"}]]}, mid)
    elif data == "deposit_start":
        kb = {"inline_keyboard": [[{"text": "KPay", "callback_data": "deposit_kpay"}], [{"text": "Wave", "callback_data": "deposit_wave"}], [{"text": "Back", "callback_data": "back_home", "style": "success"}]]}
        send_styled(cid, "<b>Choose deposit payment method</b>", kb, mid)
    elif data in ["deposit_kpay", "deposit_wave"]:
        dep_db = load_db(DEPOSIT_FILE)
        dep_db[str(uid)] = {"method": "kpay" if data=="deposit_kpay" else "wave", "status": "waiting_receipt"}
        save_db(DEPOSIT_FILE, dep_db)
        send_styled(cid, "<b>To deposit successfully:\n\nPhone - 09682764695\nName - Thant Zin Maung\n\nThen, send your receipt screenshot.</b>", {"inline_keyboard": [[{"text": "Back", "callback_data": "deposit_start"}]]}, mid)
    elif data.startswith("dep_approve_"):
        parts = data.split("_")
        target_uid, amount = parts[2], int(parts[3])
        bot.edit_message_reply_markup(cid, mid, reply_markup=None)
        if amount == 0:
            sent = bot.send_message(cid, f"✍️ Enter deposit amount (MMK) for user <code>{target_uid}</code>:", parse_mode="HTML")
            bot.register_next_step_handler(sent, process_deposit_amount, target_uid)
        else:
            add_wallet_balance(target_uid, amount)
            dep_db = load_db(DEPOSIT_FILE)
            dep_db[target_uid] = {"status": "approved"}
            save_db(DEPOSIT_FILE, dep_db)
            bot.send_message(int(target_uid), f"✅ <b>Your submitted deposit of {amount:,} MMK has been successfully received.</b>", parse_mode="HTML")
            bot.edit_message_caption((call.message.caption or "") + f"\n\n✅ <b>DEPOSIT APPROVED — {amount:,} MMK</b>", cid, mid, parse_mode="HTML")
    elif data.startswith("dep_reject_"):
        target_uid = data.split("_")[2]
        bot.edit_message_reply_markup(cid, mid, reply_markup=None)
        bot.send_message(int(target_uid), "Please check again your receipt.", parse_mode="HTML")
        bot.edit_message_caption((call.message.caption or "") + "\n\n❌ <b>DEPOSIT REJECTED</b>", cid, mid, parse_mode="HTML")

# --- Dynamic Product Processing Steps ---
def process_add_prod_name(m):
    if m.from_user.id != ADMIN_ID or not m.text: return
    p_name = m.text.strip()
    sent = bot.send_message(m.chat.id, f"🔑 <b>Product အတွက် ကုဒ်အကျဉ်း (lowercase သီးသန့်၊ Space မပါ) ရိုက်ထည့်ပါ:</b>\n(ဥပမာ- <code>netflix</code>)", parse_mode="HTML")
    bot.register_next_step_handler(sent, process_add_prod_key, p_name)

def process_add_prod_key(m, p_name):
    if m.from_user.id != ADMIN_ID or not m.text: return
    p_key = m.text.strip().lower().replace(" ", "")
    sent = bot.send_message(m.chat.id, f"💰 <b>{p_name} အတွက် သတ်မှတ်မည့် ဈေးနှုန်း (ဂဏန်းသီးသန့်) ရိုက်ထည့်ပါ:</b>\n(ဥပမာ- <code>5000</code>)", parse_mode="HTML")
    bot.register_next_step_handler(sent, process_add_prod_price, p_name, p_key)

def process_add_prod_price(m, p_name, p_key):
    if m.from_user.id != ADMIN_ID or not m.text: return
    try: p_price = int(m.text.strip().replace(",", ""))
    except:
        sent = bot.send_message(m.chat.id, "⚠️ ဂဏန်းအမှန်ပဲ ရိုက်ထည့်ပေးပါဗျာ:")
        bot.register_next_step_handler(sent, process_add_prod_price, p_name, p_key)
        return
    sent = bot.send_message(m.chat.id, f"🍿 <b>Product အတွက် သုံးစွဲမည့် Emoji ကို ပို့ပေးပါ:</b>\n(ဥပမာ- <code>🍿</code>)", parse_mode="HTML")
    bot.register_next_step_handler(sent, process_add_prod_emoji, p_name, p_key, p_price)

def process_add_prod_emoji(m, p_name, p_key, p_price):
    if m.from_user.id != ADMIN_ID or not m.text: return
    p_emoji = m.text.strip()
    custom_db = load_db(CUSTOM_PRODS_FILE)
    custom_db[p_key] = {"name": p_name, "price": p_price, "emoji": p_emoji}
    save_db(CUSTOM_PRODS_FILE, custom_db)
    set_price(p_key, p_price)
    bot.send_message(m.chat.id, f"✅ <b>Product အသစ်ကို စနစ်ထဲသို့ ထည့်သွင်းပြီးပါပြီ။</b>\n\n✨ နာမည်: {p_name}\n💰 ဈေးနှုန်း: {p_price:,} MMK\n🍿 အိုင်ကွန်: {p_emoji}", parse_mode="HTML")

# --- Restock Notification System ---
def process_stock(m, p):
    db = load_db(STOCK_FILE)
    if p not in db: db[p] = []
    db[p].append({"data": m.text, "timestamp": time.time()})
    save_db(STOCK_FILE, db) 
    
    total_in_stock = len(db[p])
    custom_db = load_db(CUSTOM_PRODS_FILE)
    prod_name = custom_db[p]["name"] if p in custom_db else PROD_LABEL.get(p, p.upper())
    bot.reply_to(m, f"✅ Stock successfully added to <b>{p.upper()}</b>.", parse_mode="HTML")
    
    noti_text = f"🔔 <b>New Stock Available</b>\n━━━━━━━━━━━━━━━━━━\n—\n📦 <b>{prod_name}</b>\n➕ 1 just added · <b>{total_in_stock}</b> now in stock\n\nTap below to grab yours 👇"
    
    main_menu_key = p
    if p in ["chatgpt_go", "chatgpt_renew", "chatgpt_biz"]: main_menu_key = "chatgpt"
    elif p in ["spotify_2", "spotify_3"]: main_menu_key = "spotify"
    elif p in ["gemini_pro", "gemini_veo"]: main_menu_key = "gemini"
    elif p == "expressvpn_year": main_menu_key = "expressvpn"
        
    noti_kb = {"inline_keyboard": [[{"text": "🛒 View Product", "callback_data": f"prod_{main_menu_key}"}], [{"text": "❌ Dismiss", "callback_data": "dismiss_noti"}]]}
    
    users_db = load_db(USERS_FILE)
    for uid_str in users_db.keys():
        try:
            send_styled(int(uid_str), noti_text, noti_kb)
            time.sleep(0.03)
        except: pass

# --- Slip Auto-Delivered Handler (Text Logs Only) ---
@bot.message_handler(content_types=['photo'])
def handle_payment_slip(message):
    uid = message.from_user.id
    if uid != ADMIN_ID and is_banned(uid):
        bot.reply_to(message, "❌ <b>သင်သည် ဤ Bot ကို အသုံးပြုခွင့် ပိတ်ပင်ခံထားရပါသည် (Banned)။</b>", parse_mode="HTML")
        return

    if uid != ADMIN_ID and get_bot_status() == "off":
        bot.reply_to(message, "🔒 <b>ဆိုင်ပိတ်ပါပြီ မနက် ၉ ခွဲမှ ဖွင့်ပါမယ်ခင်မျာ</b>", parse_mode="HTML")
        return

    dep_db = load_db(DEPOSIT_FILE)
    if str(uid) in dep_db and dep_db[str(uid)].get("status") == "waiting_receipt":
        dep_info = dep_db[str(uid)]
        username = message.from_user.username or message.from_user.first_name
        admin_caption = f"🔔 <b>New Deposit Slip!</b>\n\n👤 User Id — <code>{uid}</code>\n👤 Username — @{username}\n💳 Method: {dep_info.get('method', '').upper()}\n\n⚠️ Reply with: <code>/dep_amt {uid} AMOUNT</code> to approve"
        adm_kb = {"inline_keyboard": [[{"text": "Approved", "callback_data": f"dep_approve_{uid}_0"}, {"text": "Rejected", "callback_data": f"dep_reject_{uid}"}]]}
        payload = {"chat_id": ADMIN_ID, "photo": message.photo[-1].file_id, "caption": admin_caption, "parse_mode": "HTML", "reply_markup": json.dumps(adm_kb)}
        requests.post(f"https://api.telegram.org/bot{API_TOKEN}/sendPhoto", data=payload)
        dep_db[str(uid)]["status"] = "pending_approval"
        save_db(DEPOSIT_FILE, dep_db)
        bot.reply_to(message, "⏳ <b>သင်၏ Receipt အား Admin မှ စစ်ဆေးနေပါသည်၊ ခဏစောင့်ပေးပါ။</b>", parse_mode="HTML")
        return
    
    pending = load_db(PENDING_FILE)
    user_orders = [oid for oid, val in pending.items() if val.get('uid'] == uid]
    if not user_orders: return 
        
    order_id = user_orders[-1]
    for old_oid in user_orders[:-1]: del pending[old_oid]
    save_db(PENDING_FILE, pending)
    order = pending[order_id]
    prod_type = order.get('product', '')
    
    acc = pop_stock(prod_type)
    if not acc:
        bot.reply_to(message, "❌ <b>Out of Stock!</b>\nAdmin မှ လူကိုယ်တိုင် အမြန်ဆုံး လာရောက်ပို့ဆောင်ပေးပါလိမ့်မယ်။", parse_mode="HTML")
        return

    custom_db = load_db(CUSTOM_PRODS_FILE)
    if prod_type in custom_db:
        info = (custom_db[prod_type].get("emoji", "📦"), custom_db[prod_type]["name"], "Premium Account")
    else:
        info = PROD_INFO.get(prod_type, ("🛍️", prod_type.replace('_', ' ').title(), ""))
    prod_name = info[1]
    
    text = f"✅ <b>Order Auto-Confirmed!</b>\n\n{info[0]} <b>{info[1]} — {info[2]}</b>\n🆔 Order ID: #{order_id}\n\n<b>Your account:</b>\n{format_acc_details(acc['data'])}"
    
    markup = {"inline_keyboard": []}
    if prod_type == "alight":
        email_match = re.search(r'[\w\.-]+@[\w\.-]+', acc['data'])
        if email_match: markup["inline_keyboard"].append([{"text": "Mail Access 📥", "url": f"https://generator.email/{email_match.group(0)}"}])
    markup["inline_keyboard"].append([{"text": "Contact Admin", "url": "https://t.me/minkhant8792"}])
    
    bot.send_message(uid, text, reply_markup=json.dumps(markup), parse_mode="HTML")
    bot.send_message(uid, f"✅ <b>ငွေလွှဲခြင်း အောင်မြင်ပါသည်။ အကောင့်ထုတ်ပေးပြီးပါပြီ။</b>", parse_mode="HTML")
    
    tz = pytz.timezone('Asia/Yangon')
    now_dt = datetime.now(tz)
    mm_time = now_dt.strftime("%H:%M:%S")
    mm_date = now_dt.strftime("%Y-%m-%d")
    uname = f"@{message.from_user.username}" if message.from_user.username else message.from_user.first_name

    admin_log = (
        f"🤖 <b>[Auto-Delivered Log]</b>\n━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>User id:</b> <code>{uid}</code>\n👤 <b>Username:</b> {uname}\n"
        f"💰 <b>Amount:</b> {order['total']:,} MMK\n"
        f"📦 <b>Account Name:</b> {prod_name}\n"
        f"⏰ <b>Myanmar Time:</b> {mm_time}\n"
        f"📅 <b>Date:</b> {mm_date}\n━━━━━━━━━━━━━━━━━━\n"
        f"✅ စနစ်မှ အကောင့်အား အလိုအလျောက် ထုတ်ပေးပြီးပါပြီ။"
    )
    bot.send_message(ADMIN_ID, admin_log, parse_mode="HTML")
    
    add_order_history(uid, order_id, prod_name, "confirmed", mm_date)
    del pending[order_id]
    save_db(PENDING_FILE, pending)

if __name__ == "__main__":
    while True:
        try: bot.infinity_polling(timeout=20, long_polling_timeout=15)
        except: time.sleep(3)
