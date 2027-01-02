"""Yeni noktaları veritabanından `noktalar.json`'a ekler.

`db/nokta_json.py` yalnız var olan satırları tazeler; JSON'da olmayan bir
slug'ı atlar. Bu betik JSON'da bulunmayan noktaları veritabanından okuyup
ekler, sonra sürümü bir artırır.

Çalıştırma:
    server/.venv/Scripts/python.exe db/nokta_json_ekle.py --dry-run
    server/.venv/Scripts/python.exe db/nokta_json_ekle.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

DSN = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres@127.0.0.1:5433/ilikehistory",
)
JSON_YOLU = (
    Path(__file__).resolve().parent.parent
    / "app"
    / "assets"
    / "data"
    / "noktalar.json"
)


def main() -> int:
    ayar = argparse.ArgumentParser()
    ayar.add_argument("--dry-run", action="store_true", help="yazmadan göster")
    secim = ayar.parse_args()

    veri = json.loads(JSON_YOLU.read_text(encoding="utf-8"))
    var = {n["id"] for n in veri["noktalar"]}

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT slug, ad, kategori, donem, ilce, sehir, osm_kimlik,
                       round(ST_Y(konum::geometry)::numeric, 6)::float8 AS enlem,
                       round(ST_X(konum::geometry)::numeric, 6)::float8 AS boylam
                FROM nokta
                ORDER BY slug
                """
            )
            db = cur.fetchall()
            cur.execute(
                """
                SELECT n.slug, i.ozet, i.aciklama, i.yayin_durumu, i.bolumler
                FROM icerik i JOIN nokta n ON n.id = i.nokta_id
                WHERE i.dil = 'tr'
                """
            )
            icerik = {s["slug"]: s for s in cur.fetchall()}

    eklenen = []
    for s in db:
        if s["slug"] in var:
            continue
        i = icerik.get(s["slug"]) or {}
        durum = i.get("yayin_durumu") or "taslak"
        yeni = {
            "id": s["slug"],
            "ad": s["ad"],
            "enlem": s["enlem"],
            "boylam": s["boylam"],
            "kategori": s["kategori"],
            "donem": s["donem"],
            "sehir": s["sehir"],
            "ilce": s["ilce"],
            "dogrulama": (
                "dogrulanmis"
                if durum == "yayinda"
                else ("onay_bekliyor" if durum == "dogrulama" else "kaynak_dogrulanmali")
            ),
            "yayin_durumu": durum,
            "ozet": i.get("ozet"),
            "aciklama": i.get("aciklama"),
            "bolumler": i.get("bolumler") or [],
            "kaynaklar": [],
            "medya": [],
            "osm": s["osm_kimlik"],
        }
        eklenen.append(yeni)

    if not eklenen:
        print("eklenecek nokta yok")
        return 0

    for y in eklenen:
        print(f"  + {y['id']} ({y['kategori']}, {y['ilce']})")

    if not secim.dry_run:
        veri["noktalar"].extend(eklenen)
        veri["noktalar"].sort(key=lambda n: n["id"])
        veri["surum"] = veri.get("surum", 0) + 1
        JSON_YOLU.write_text(
            json.dumps(veri, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(f"eklenen nokta : {len(eklenen)}")
    print(f"json surum    : {veri['surum']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
