"""Nokta düzeyi alanları veritabanından `noktalar.json`'a tazeler.

Veri katmanı incelemesindeki 6. tutarsızlık: JSON `db/tohum_uret.py` ile
üretiliyor, ama tohum betiği veritabanını okumuyor. Bu yüzden canlıda
düzeltilen bir alan (ör. `ilce`) JSON'a geçmiyor ve uygulama eski değeri
göstermeye devam ediyor.

Bu betik yalnız **nokta düzeyi** alanları yazar; medya ve anlatım süresi
`db/medya_json.py`'nin işi. Sürüm artırmaz: sürümü medya betiği yönetir.

Çalıştırma:
    server/.venv/Scripts/python.exe db/nokta_json.py
    server/.venv/Scripts/python.exe db/nokta_json.py --dry-run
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
JSON_YOLU = Path(__file__).resolve().parent.parent / "app" / "assets" / "data" / "noktalar.json"

# JSON'a taşınan nokta düzeyi alanlar. `bolumler` anlatımın başlıklı
# dilimleridir (1+2+3); `aciklama` burada yazılmaz (db/icerik_json.py'nin işi).
ALANLAR = ("ad", "kategori", "donem", "ilce", "sehir", "enlem", "boylam",
          "ozet", "bolumler")

# Veritabanındaki yer tutucu açıklama JSON'a taşınmaz: uygulama "anlatım yok"
# durumunu alanın yokluğuyla anlar.
YER_TUTUCU = "[Anlatım henüz yazılmadı"


def main() -> int:
    ayar = argparse.ArgumentParser()
    ayar.add_argument("--dry-run", action="store_true", help="yazmadan göster")
    secim = ayar.parse_args()

    veri = json.loads(JSON_YOLU.read_text(encoding="utf-8"))
    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT slug,
                       ad, kategori, donem, ilce, sehir,
                       round(ST_Y(konum::geometry)::numeric, 6)::float8 AS enlem,
                       round(ST_X(konum::geometry)::numeric, 6)::float8 AS boylam
                FROM nokta
                """
            )
            db = {s["slug"]: s for s in cur.fetchall()}
            cur.execute(
                """
                SELECT n.slug, i.ozet, i.aciklama, i.bolumler
                FROM icerik i JOIN nokta n ON n.id = i.nokta_id
                WHERE i.dil = 'tr'
                """
            )
            icerikler = {s["slug"]: s for s in cur.fetchall()}

    degisen: list[tuple[str, str, object, object]] = []
    for nokta in veri["noktalar"]:
        slug = nokta["id"]
        kaynak = db.get(slug)
        if kaynak is None:
            print(f"  ! {slug}: veritabaninda yok, atlandi")
            continue
        for alan in ALANLAR:
            if alan in ("ozet", "bolumler"):
                yeni = (icerikler.get(slug) or {}).get(alan)
            else:
                yeni = kaynak[alan]
            if yeni is None:
                continue
            if nokta.get(alan) != yeni:
                degisen.append((slug, alan, nokta.get(alan), yeni))
                nokta[alan] = yeni

        # Yer tutucu açıklama JSON'da durmaz; varsa temizlenir.
        mevcut = nokta.get("aciklama")
        if isinstance(mevcut, str) and mevcut.startswith(YER_TUTUCU):
            degisen.append((slug, "aciklama", mevcut, None))
            nokta.pop("aciklama", None)

    for slug, alan, eski, yeni in degisen:
        print(f"  ~ {slug}.{alan}: {eski!r} -> {yeni!r}")

    if not secim.dry_run and degisen:
        JSON_YOLU.write_text(
            json.dumps(veri, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    print(f"degisen alan  : {len(degisen)}")
    print(f"json surum    : {veri['surum']} (degismedi)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
