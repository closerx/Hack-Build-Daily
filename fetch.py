import requests, json
from datetime import datetime, timezone

BASE = "https://hack-build.com"
HEADERS = {
    "accept": "application/json",
    "user-agent": "Mozilla/5.0",
    "referer": "https://hack-build.com/#/explore?mode=online&scope=global",
}

# جرب أكثر من endpoint لأن endpoint الـ explore مو مؤكد 100%
ENDPOINTS = [
    "/api/data?mode=online&scope=global",
    "/api/explore?mode=online&scope=global",
    "/api/hackathons?mode=online&scope=global",
    "/api/data?me=0",
]

items = []
used = ""

for ep in ENDPOINTS:
    try:
        r = requests.get(BASE + ep, headers=HEADERS, timeout=20)
        if r.status_code == 200:
            data = r.json()
            # حاول تلقى القائمة داخل الـ JSON مهما كان اسمها
            if isinstance(data, list):
                items = data
            elif isinstance(data, dict):
                items = data.get("items") or data.get("data") or data.get("hackathons") or data.get("results") or []
            if items:
                used = ep
                break
    except Exception as e:
        print(f"failed {ep}: {e}")

# فلترة: عن بُعد وعالمي فقط
filtered = []
for it in items:
    if not isinstance(it, dict):
        continue
    mode = str(it.get("mode", "")).lower()
    scope = str(it.get("scope", "")).lower()
    # إذا الموقع ما يرسل mode/scope في كل عنصر، نقبل الكل ونفلتر بعدين
    if mode and mode not in ["online", "remote", "virtual"]:
        continue
    if scope and scope not in ["global", "worldwide", "international"]:
        continue
    filtered.append(it)

out = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "source": "hack-build.com",
    "endpoint_used": used,
    "count": len(filtered),
    "items": filtered
}

with open("hackathons.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Saved {len(filtered)} items from {used}")
