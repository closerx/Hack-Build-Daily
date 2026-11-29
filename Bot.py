import telebot
from telebot import types
import requests
import json
import os
from datetime import datetime

# ================= 1. بيانات تيليجرام =================
# سنضعها في إعدادات الأمان في GitHub أو اكتبها هنا مؤقتاً للتجربة
BOT_TOKEN = os.environ.get("BOT_TOKEN", "ضع_التوكن_الخاص_بك_هنا")
CHAT_ID = os.environ.get("CHAT_ID", "ضع_الـ_CHAT_ID_الخاص_بك_هنا")
SENT_FILE = "sent_opportunities.json"

# ================= 2. إعدادات الفلترة الخاصة بك =================
FILTER_SAUDI_ONLY = True          # True = السعودية فقط | False = السعودية والعالم
FILTER_MODE = None                # 'online' أونلاين | 'inperson' حضوري | None للكل
FILTER_TYPE = 'hackathons'        # 'hackathons' هاكاثونات | 'challenges' تحديات | 'bootcamps' معسكرات | None للكل
FILTER_TRACKS = []                # اتركها فارغة [] للكل، أو حدد مثل: ['AI', 'Cybersecurity', 'Data']
# ================================================================

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

API_HEADERS = {
    'authority': '://hack-build.com',
    'accept': '*/*',
    'accept-language': 'ar-SA,ar;q=0.9,en-SA;q=0.8,en;q=0.7,en-US;q=0.6',
    'content-type': 'application/json',
    'referer': 'https://://hack-build.com/',
    'user-agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36',
}

TYPE_NAMES = {'hackathons': 'هاكاثون', 'challenges': 'تحدي', 'bootcamps': 'معسكر', 'courses': 'دورة'}
MODE_NAMES = {'online': 'أونلاين 🌐', 'inperson': 'حضوري 📍'}
SAUDI_CITIES = {'Riyadh', 'Jeddah', 'Dhahran', 'Madinah', 'Thuwal', 'Taif', 'Hail', 'Makkah', 'Khobar', 'Abha'}

def load_sent_ids():
    if os.path.exists(SENT_FILE):
        with open(SENT_FILE, 'r', encoding='utf-8') as f:
            return set(json.load(f))
    return set()

def save_sent_ids(sent_ids):
    with open(SENT_FILE, 'w', encoding='utf-8') as f:
        json.dump(list(sent_ids), f, ensure_ascii=False, indent=2)

def run_notifier():
    response = requests.get('https://://hack-build.com/api/data', headers=API_HEADERS)
    rows = response.json().get('rows', [])
    
    sent_ids = load_sent_ids()
    today = datetime.now().strftime('%Y-%m-%d')
    new_count = 0

    for item in rows:
        opp_id = item.get('id')
        data = item.get('data', {})

        # تخطي المرسل سابقاً أو غير المتاح
        if not opp_id or opp_id in sent_ids:
            continue
        if data.get('status') != 'published' or 'withdrawnAt' in data or data.get('closedNow', False):
            continue
        if (data.get('regClose') and data.get('regClose') < today) or (data.get('end') and data.get('end') < today):
            continue

        # تطبيق فلاترك المحددة
        if FILTER_SAUDI_ONLY:
            if not (data.get('scope') == 'local' or data.get('city') in SAUDI_CITIES):
                continue
        if FILTER_MODE and data.get('mode') != FILTER_MODE:
            continue
        if FILTER_TYPE and data.get('type') != FILTER_TYPE:
            continue
        if FILTER_TRACKS:
            opp_tracks = set(data.get('tracks', []))
            if not opp_tracks.intersection(set(FILTER_TRACKS)):
                continue

        # تجهيز البيانات للإرسال
        title = data.get('title', 'بدون عنوان')
        opp_type = TYPE_NAMES.get(data.get('type'), data.get('type', 'فرصة'))
        mode = MODE_NAMES.get(data.get('mode'), data.get('mode', 'غير محدد'))
        city = f" ({data.get('city')})" if data.get('city') else ""
        start = data.get('start') or data.get('regOpen') or 'غير محدد'
        end = data.get('end') or data.get('regClose') or 'غير محدد'
        url = data.get('src', 'https://://hack-build.com')

        msg = (
            f"🚨 <b>فرصة جديدة مطابقة لاختياراتك!</b>\n\n"
            f"📌 <b>{title}</b>\n"
            f"🏷 <b>النوع:</b> {opp_type}\n"
            f"📍 <b>الحضور:</b> {mode}{city}\n"
            f"📅 <b>يبدأ:</b> {start}\n"
            f"⏳ <b>ينتهي / إغلاق التسجيل:</b> {end}"
        )

        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔗 رابط التسجيل والتفاصيل", url=url))

        try:
            bot.send_message(CHAT_ID, msg, reply_markup=markup, disable_web_page_preview=True)
            sent_ids.add(opp_id)
            new_count += 1
        except Exception as e:
            print(f"فشل إرسال {title}: {e}")

    save_sent_ids(sent_ids)
    print(f"تم الفحص بنجاح. عدد الإشعارات الجديدة المرسلة: {new_count}")

if __name__ == "__main__":
    run_notifier()
