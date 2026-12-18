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

TYPE_NAMES = {
    'hackathons': 'هاكاثون',
    'challenges': 'تحدي',
    'bootcamps': 'معسكر'
}

MODE_NAMES = {
    'online': 'أونلاين',
    'inperson': 'حضوري'
}

def filter_opportunities(rows, mode=None, opp_type=None, scope=None, only_open=True):
    results = []
    for item in rows:
        data = item.get('data', {})
        
        if mode and data.get('mode') != mode:
            continue
        if opp_type and data.get('type') != opp_type:
            continue
        if scope and data.get('scope') != scope:
            continue
        if only_open and data.get('closedNow', False):
            continue
            
        clean_item = {
            'title': data.get('title', 'غير محدد'),
            'start': data.get('start', 'غير محدد'),
            'end': data.get('end', 'غير محدد'),
            'type': TYPE_NAMES.get(data.get('type'), data.get('type')),
            'mode': MODE_NAMES.get(data.get('mode'), data.get('mode')),
            'url': data.get('src', 'لا يوجد رابط')
        }
        results.append(clean_item)
    return results

filtered = filter_opportunities(
    raw_data.get('rows', []), 
    mode='online',
    opp_type="",
    scope='local',
    only_open=True
)

# حفظ في ملف JSON عشان المهمة اليومية تقراه
out = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "source": "hack-build.com",
    "filter": "mode=online & scope=local",
    "count": len(filtered),
    "items": filtered
}

with open("hackathons.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"تم العثور على {len(filtered)} فرصة مطابقة.")
for opp in filtered:
    print(f"العنوان: {opp['title']}")
    print(f"يبدأ في: {opp['start']} | ينتهي في: {opp['end']}")
    print(f"النوع: {opp['type']} | الحضور: {opp['mode']}")
    print(f"الرابط: {opp['url']}")
    print("-" * 50)
