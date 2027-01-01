"""Dış içeriği ve YouTube videolarını uygulamanın gömülü veri setine yazar.

`dis_icerik` ve `youtube_ref` tablolarını `app/assets/data/noktalar.json`
içine aktarır. Sunucu olmadan da uygulama haber/video şeridini gösterebilsin
diye.

Kural:
- Yalnız `dogrulama = 'onaylandi'` dış içerik yazılır; onaysız satır JSON'a
  hiç girmez (API ucuyla aynı kapı).
- Yalnız `dogrulandi = true` video yazılır.
- `surum` bir artırılır; uygulama önbelleği sürüm anahtarıyla yenilenir.
- Zaten alanı olan noktada liste baştan yazılır (tekrar üretmez).

Çalıştırma:
    server/.venv/Scripts/python.exe db/dis_icerik_json.py
    server/.venv/Scripts/python.exe db/dis_icerik_json.py --dry-run
"""

from __future__ import annotations

import argparse
import io
import json
import os

import psycopg
from psycopg.rows import dict_row

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_YOLU = os.path.join(KOK, "app", "assets", "data", "noktalar.json")

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)


def main() -> int:
    ayar = argparse.ArgumentParser()
    ayar.add_argument("--dry-run", action="store_true")
    secim = ayar.parse_args()

    with io.open(JSON_YOLU, encoding="utf-8") as f:
        veri = json.load(f)
    eski_surum = veri.get("surum", 0)

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.slug, d.tur, d.baslik, d.kaynak_ad, d.url,
                       d.yayin_at, d.dil
                FROM dis_icerik d
                JOIN nokta n ON n.id = d.nokta_id
                WHERE d.dogrulama = 'onaylandi'
                ORDER BY n.slug, d.yayin_at DESC NULLS LAST, d.baslik
                """
            )
            dis_satirlar = cur.fetchall()

            cur.execute(
                """
                SELECT n.slug, y.video_id, y.baslik, y.kanal, y.yil, y.donem
                FROM youtube_ref y
                JOIN nokta n ON n.id = y.nokta_id
                WHERE y.dogrulandi
                ORDER BY n.slug, y.yil DESC NULLS LAST, y.baslik
                """
            )
            video_satirlar = cur.fetchall()

    dis_gruplu: dict[str, list[dict]] = {}
    for s in dis_satirlar:
        dis_gruplu.setdefault(s["slug"], []).append(
            {
                "tur": s["tur"],
                "baslik": s["baslik"],
                "kaynak_ad": s["kaynak_ad"],
                "url": s["url"],
                "yayin_at": s["yayin_at"].isoformat() if s["yayin_at"] else None,
                "dil": s["dil"],
            }
        )

    video_gruplu: dict[str, list[dict]] = {}
    for s in video_satirlar:
        video_gruplu.setdefault(s["slug"], []).append(
            {
                "video_id": s["video_id"],
                "baslik": s["baslik"],
                "kanal": s["kanal"],
                "yil": s["yil"],
                "donem": s["donem"],
            }
        )

    dis_nokta = 0
    dis_toplam = 0
    video_nokta = 0
    video_toplam = 0

    for nokta in veri["noktalar"]:
        slug = nokta["id"]

        dis = dis_gruplu.get(slug)
        if dis:
            nokta["dis_icerik"] = dis
            dis_nokta += 1
            dis_toplam += len(dis)
        else:
            nokta.pop("dis_icerik", None)

        videolar = video_gruplu.get(slug)
        if videolar:
            nokta["youtube"] = videolar
            # `youtube_ref` geriye dönük uyumluluk: ilk video.
            nokta["youtube_ref"] = videolar[0]
            video_nokta += 1
            video_toplam += len(videolar)
        else:
            nokta.pop("youtube", None)
            nokta.pop("youtube_ref", None)

    if secim.dry_run:
        print(f"[kuru] surum {eski_surum} -> {eski_surum + 1}")
        print(f"[kuru] dis_icerik: {dis_nokta} nokta, {dis_toplam} satir")
        print(f"[kuru] youtube   : {video_nokta} nokta, {video_toplam} satir")
        return 0

    veri["surum"] = eski_surum + 1

    with io.open(JSON_YOLU, "w", encoding="utf-8", newline="\n") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"surum {eski_surum} -> {veri['surum']}")
    print(f"dis_icerik nokta : {dis_nokta}")
    print(f"dis_icerik satir : {dis_toplam}")
    print(f"youtube nokta    : {video_nokta}")
    print(f"youtube satir    : {video_toplam}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
