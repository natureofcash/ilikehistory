"""Medya künyelerini uygulamanın gömülü veri setine yazar.

`medya` tablosundaki fotoğraf künyelerini `app/assets/data/noktalar.json`
içine aktarır. Sunucu olmadan da uygulama fotoğraf şeridini gösterebilsin diye.

Kural:
- Dosya indirilmez; `dosya_yolu` uzak adres olarak yazılır.
- Lisansı okunamayan satır yazılmaz (tabloda zaten yok).
- `surum` bir artırılır; uygulama önbelleği sürüm anahtarıyla yenilenir.
- Zaten medyası olan noktada medya listesi baştan yazılır (tekrar üretmez).

Çalıştırma:
    server/.venv/Scripts/python.exe db/medya_json.py
"""

from __future__ import annotations

import io
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_YOLU = os.path.join(KOK, "app", "assets", "data", "noktalar.json")

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)


def main() -> int:
    with io.open(JSON_YOLU, encoding="utf-8") as f:
        veri = json.load(f)
    eski_surum = veri.get("surum", 0)

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.slug, m.tur, m.dosya_yolu, m.lisans, m.lisans_surum,
                       m.lisans_metni, m.lisans_url, m.kaynak_url, m.yukleyen,
                       m.dogrulama
                FROM medya m
                JOIN nokta n ON n.id = m.nokta_id
                ORDER BY n.slug, m.tur, m.id
                """
            )
            satirlar = cur.fetchall()

    gruplu: dict[str, list[dict]] = {}
    for s in satirlar:
        gruplu.setdefault(s["slug"], []).append(
            {
                "tur": s["tur"],
                "dosya_yolu": s["dosya_yolu"],
                "lisans": s["lisans"],
                "dogrulama": s["dogrulama"],
                "lisans_surum": s["lisans_surum"],
                "lisans_metni": s["lisans_metni"],
                "lisans_url": s["lisans_url"],
                "kaynak_url": s["kaynak_url"],
                "sanatci": s["yukleyen"],
            }
        )

    yazilan_nokta = 0
    yazilan_satir = 0
    for nokta in veri["noktalar"]:
        medya = gruplu.get(nokta["id"])
        if medya:
            nokta["medya"] = medya
            yazilan_nokta += 1
            yazilan_satir += len(medya)
        else:
            nokta.pop("medya", None)

    veri["surum"] = eski_surum + 1

    with io.open(JSON_YOLU, "w", encoding="utf-8", newline="\n") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"surum {eski_surum} -> {veri['surum']}")
    print(f"medyali nokta  : {yazilan_nokta}")
    print(f"medya satiri   : {yazilan_satir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
