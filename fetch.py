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

updated = datetime.now(timezone.utc).isoformat()

# 1. حفظ JSON مثل قبل - للنسخة الاحتياطية
with open("hackathons.json", "w", encoding="utf-8") as f:
    json.dump({"updated_at": updated, "source": "hack-build.com", "filter": "mode=online & scope=local", "count": len(filtered), "items": filtered}, f, ensure_ascii=False, indent=2)

# 2. حفظ README.md - هذا اللي أنا أقدر أقراه من البحث
lines = []
lines.append("# Hack-Build-Daily - Online + Local")
lines.append("")
lines.append(f"Updated at: {updated}")
lines.append(f"Source: https://hack-build.com/#/explore?mode=online&scope=local")
lines.append(f"Filter: mode=online & scope=local - open only")
lines.append(f"Count: {len(filtered)}")
lines.append("")
lines.append("| Title | Organizer | Type | Start | End | RegClose | Fee | URL | Desc |")
lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for o in filtered:
    desc = o['desc'].replace("|", "-").replace("\n", " ")[:180]
    title = o['title'].replace("|", "-")
    org = o['organizer'].replace("|", "-")
    lines.append(f"| {title} | {org} | {o['type']} | {o['start']} | {o['end']} | {o['regClose']} | {o['fee']} | {o['url']} | {desc} |")
lines.append("")
lines.append("## Details")
lines.append("")
for o in filtered:
    lines.append(f"### {o['title']}")
    lines.append(f"- Organizer: {o['organizer']}")
    lines.append(f"- Type: {o['type']} | Mode: {o['mode']} | City: {o['city']}")
    lines.append(f"- Start: {o['start']} | End: {o['end']} | RegClose: {o['regClose']} | Fee: {o['fee']}")
    lines.append(f"- Desc: {o['desc']}")
    lines.append(f"- URL: {o['url']}")
    lines.append("")

with open("README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Saved {len(filtered)} to README.md + hackathons.json")
