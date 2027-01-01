"""youtube_ref tablosunu doldurur: oembed ile doğrulanmış 12 video.

Kural: baslik ve kanal oembed'den gelir, elle yazılmaz. Video kimliği
11 karakter kapalı küme kısıtına (`youtube_ref_video_id_check`) uyar.
`dogrulandi = true` yalnız oembed 200 döndüğünde yazılır.

Çalıştırma:
  server/.venv/Scripts/python.exe db/youtube_doldur.py --dry-run
  server/.venv/Scripts/python.exe db/youtube_doldur.py
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

from app.veritabani import calistir, sorgula_tek  # noqa: E402

ADAYLAR = [
    # (slug, video_id, donem)
    ("ankara-kalesi", "PUZTemh-2yk", "Belgesel"),
    ("ankara-kalesi", "7hOTuCWw2Qs", "Restorasyon belgeseli (2013)"),
    ("ankara-kalesi", "iN_rsfIfIgc", "Havadan 4K"),
    ("ankara-kalesi", "xWor3MDx4S0", "Gezi rehberi"),
    ("anadolu-medeniyetleri-muzesi", "meKQO4p2r9s", "TRT 2 — Müzelerin Yıldızları"),
    ("anadolu-medeniyetleri-muzesi", "NC_rLfNczCU", "Müze anlatımı"),
    ("anadolu-medeniyetleri-muzesi", "ctGaTvD6zGw", "Müze anlatımı"),
    ("augustus-tapinagi", "sVVZ3s0ADkM", "Tapınak anlatımı"),
    ("augustus-tapinagi", "ShRPqhMbxTg", "Tapınak anlatımı"),
    ("augustus-tapinagi", "dq3oXR6ssqU", "Tapınak anlatımı"),
    ("haci-bayram-camii", "caj2js5b_bM", "Cami ve türbe"),
    ("haci-bayram-camii", "wfUsfr18M_4", "Cami altındaki Roma kalıntısı"),
]


def oembed(video_id: str) -> dict | None:
    adres = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
        f"https://www.youtube.com/watch?v={video_id}", safe=""
    )
    istek = urllib.request.Request(adres, headers={"User-Agent": "ILikeHistory/0.1"})
    try:
        with urllib.request.urlopen(istek, timeout=25) as y:
            return json.load(y)
    except Exception as hata:  # noqa: BLE001
        print(f"  oembed yok: {video_id} — {hata}")
        return None


def main() -> int:
    ayar = argparse.ArgumentParser()
    ayar.add_argument("--dry-run", action="store_true")
    secim = ayar.parse_args()

    yazilan = 0
    atlanan = 0
    for slug, vid, donem in ADAYLAR:
        nokta = sorgula_tek(
            "SELECT id::text AS id FROM nokta WHERE slug = %(slug)s", {"slug": slug}
        )
        if nokta is None:
            print(f"nokta yok: {slug}")
            atlanan += 1
            continue

        d = oembed(vid)
        if d is None:
            atlanan += 1
            continue

        baslik = (d.get("title") or "").strip()
        kanal = (d.get("author_name") or "").strip() or None
        if not baslik:
            print(f"baslik bos: {vid}")
            atlanan += 1
            continue

        if secim.dry_run:
            print(f"[kuru] {slug:32} {vid}  {kanal}  |  {baslik[:55]}")
            yazilan += 1
            continue

        calistir(
            """
            INSERT INTO youtube_ref (nokta_id, video_id, baslik, kanal, donem, dogrulandi)
            VALUES (%(nokta_id)s::uuid, %(video_id)s, %(baslik)s, %(kanal)s,
                    %(donem)s, true)
            ON CONFLICT (nokta_id, video_id) DO UPDATE
               SET baslik = EXCLUDED.baslik,
                   kanal = EXCLUDED.kanal,
                   donem = EXCLUDED.donem,
                   dogrulandi = true
            """,
            {
                "nokta_id": nokta["id"],
                "video_id": vid,
                "baslik": baslik,
                "kanal": kanal,
                "donem": donem,
            },
        )
        yazilan += 1
        print(f"yazildi  {slug:32} {vid}  {kanal}  |  {baslik[:55]}")

    print(f"\nyazilan: {yazilan}, atlanan: {atlanan}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
