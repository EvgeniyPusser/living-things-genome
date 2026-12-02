"""
fetch_passport.py — скачать паспорт Living House H-01 с портала и сохранить копию.

Паспорт публичный: читается без входа, тем же ключом, что и страница портала.
Запускать вручную, когда паспорт на портале изменился:  python fetch_passport.py
Геном строится по сохранённой копии passport_h01.json, а не по сети.
"""

from __future__ import annotations

import json
import urllib.request

PORTAL = "https://ojrkjqzgusanpmxnjuxa.supabase.co/rest/v1/lt_passports"
PUBLIC_KEY = "sb_publishable_49T1pFfTmlCXRwZIi5cyKw_tk12WK6k"  # публичный ключ портала (есть в supabase-backend.js)
PASSPORT_ID = "1b9cae28-9df7-45bd-b57a-645e5a733876"
PASSPORT_URL = "https://portal.living-things.org/#/passport/" + PASSPORT_ID


def fetch() -> dict:
    url = f"{PORTAL}?id=eq.{PASSPORT_ID}&select=id,version,updated,status,visibility,data"
    request = urllib.request.Request(url, headers={"apikey": PUBLIC_KEY})
    with urllib.request.urlopen(request, timeout=30) as response:
        rows = json.load(response)
    if not rows:
        raise RuntimeError("паспорт не найден или снят с публикации")
    row = rows[0]
    row["url"] = PASSPORT_URL
    return row


def main() -> None:
    row = fetch()
    with open("passport_h01.json", "w", encoding="utf-8") as f:
        json.dump(row, f, ensure_ascii=False, indent=1)
    print("passport_h01.json: version", row["version"], "updated", row["updated"])


if __name__ == "__main__":
    main()
