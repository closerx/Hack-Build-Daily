import requests, json
from datetime import datetime, timezone

headers = {
    'authority': 'www.hack-build.com',
    'accept': '*/*',
    'accept-language': 'ar-SA,ar;q=0.9,en-SA;q=0.8,en;q=0.7,en-US;q=0.6',
    'content-type': 'application/json',
    'referer': 'https://www.hack-build.com/',
    'user-agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36',
}

response = requests.get('https://www.hack-build.com/api/data', headers=headers, timeout=20)
raw_data = response.json()

TYPE_NAMES = {'hackathons': 'هاكاثون', 'challenges': 'تحدي', 'bootcamps': 'معسكر'}
MODE_NAMES = {'online': 'أونلاين', 'inperson': 'حضوري'}

def get_ar_en(arr):
    # t و og و ab كلها على شكل [عربي، انجليزي]
    if isinstance(arr, list) and len(arr) > 0:
        return arr[0] or "غير محدد"
    if isinstance(arr, str):
        return arr
    return "غير محدد"

filtered = []
for item in raw_data.get('rows', []):
    data = item.get('data', {})

    if data.get('mode') != 'online':
        continue
    if data.get('scope') != 'local':
        continue
    if data.get('closedNow', False):
        continue

    filtered.append({
        'title': get_ar_en(data.get('t')),
        'title_en': data.get('t', ["", ""])[1] if isinstance(data.get('t'), list) and len(data.get('t')) > 1 else "",
        'organizer': get_ar_en(data.get('og')),
        'type': TYPE_NAMES.get(data.get('type'), data.get('type')),
        'mode': MODE_NAMES.get(data.get('mode'), data.get('mode')),
        'city': data.get('city', 'غير محدد'),
        'start': data.get('start', 'غير محدد'),
        'end': data.get('end', 'غير محدد'),
        'regClose': data.get('regClose', 'غير محدد'),
        'fee': data.get('fee', 'غير محدد'),
        'desc': get_ar_en(data.get('ab')),
        'url': data.get('src', 'لا يوجد رابط')
    })

out = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "source": "hack-build.com",
    "filter": "mode=online & scope=local",
    "count": len(filtered),
    "items": filtered
}

with open("hackathons.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"تم العثور على {len(filtered)} فرصة")
for o in filtered:
    print(f"{o['title']} | {o['organizer']} | {o['start']} -> {o['end']} | التسجيل يقفل: {o['regClose']} | {o['fee']}")
