"""E1 — Geçmiş fotoğraf arşivini `medya` tablosuna yazar.

Bir noktanın "bugün" fotoğrafı zaten var; bu betik aynı noktaya **çekim
tarihi bilinen** arşiv fotoğrafı ekler. Karşılaştırma ekranı (E3) iki satırı
yan yana koyabilsin diye arşiv satırı `arsiv_turu='arsiv'` ve dolu `cekim_at`
taşır (bkz. db/goc_e.sql kısıtları).

Künye Commons API'sinden okunur: lisans, lisans adresi, sanatçı, çekim tarihi
ve dosya adresi. Lisansı kapalı kümeye çevrilemeyen dosya **yazılmaz**.

Çalıştırma:
    server/.venv/Scripts/python.exe db/arsiv_ekle.py
    server/.venv/Scripts/python.exe db/arsiv_ekle.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import psycopg

DSN = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres@127.0.0.1:5433/ilikehistory",
)
UA = "ILikeHistory/0.1 (https://github.com/natureofcash/ilikehistory)"

# (nokta slug, Commons dosya adı, çekim yılı, kısa not)
# Çekim yılı `cekim_at` olarak 1 Ocak UTC yazılır: gün bilinmiyor, uydurulmaz.
ARSIV: list[tuple[str, str, int, str]] = [
    (
        "ankara-kalesi",
        "File:Serveti funun-1893-07-20-1 Ankara.jpg",
        1893,
        "Servet-i Fünun dergisinde Ankara",
    ),
    (
        "ankara-kalesi",
        "File:Ankara Castle, early 1950s (16851315102) (Colourised).jpg",
        1950,
        "Ankara Kalesi, 1950'lerin başı (sonradan renklendirilmiş)",
    ),
    (
        "ankara-kalesi",
        "File:Ankara in 1995, castle VB.jpg",
        1995,
        "Kale, 1995",
    ),
    (
        "ankara-palas",
        "File:DE20002 Ankara.jpg",
        1969,
        "Ankara Palas, 1969",
    ),
]

# Commons lisans kısa adı -> (lisans, lisans_surum, lisans_metni)
LISANS_ESLEME = {
    "public domain": ("kamu_mali", None, "Kamu malı (Public domain)"),
    "pd": ("kamu_mali", None, "Kamu malı (Public domain)"),
    "cc by 4.0": ("cc_by", "4.0", "CC BY 4.0"),
    "cc by 3.0": ("cc_by", "3.0", "CC BY 3.0"),
    "cc by-sa 4.0": ("cc_by_sa", "4.0", "CC BY-SA 4.0"),
    "cc by-sa 3.0": ("cc_by_sa", "3.0", "CC BY-SA 3.0"),
    "cc by-sa 2.5": ("cc_by_sa", "2.5", "CC BY-SA 2.5"),
    "cc0": ("cc0", "1.0", "CC0 1.0"),
}


def _duz(metin: str) -> str:
    """HTML etiketlerini atar, boşlukları toparlar."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", metin or "")).strip()


def kunye(dosya: str) -> dict | None:
    """Commons'tan tek dosyanın künyesini okur. Okunamazsa None."""
    sorgu = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|size",
            "iiurlwidth": "500",
            "titles": dosya,
        }
    )
    istek = urllib.request.Request(
        f"https://commons.wikimedia.org/w/api.php?{sorgu}", headers={"User-Agent": UA}
    )
    try:
        with urllib.request.urlopen(istek, timeout=40) as yanit:
            veri = json.load(yanit)
    except Exception as hata:  # noqa: BLE001 — ağ hatası satırı atlar
        print(f"  ! {dosya}: istek düştü ({hata})")
        return None

    sayfalar = veri.get("query", {}).get("pages", {})
    for sayfa in sayfalar.values():
        bilgi = (sayfa.get("imageinfo") or [{}])[0]
        if not bilgi:
            print(f"  ! {dosya}: imageinfo boş")
            return None
        em = bilgi.get("extmetadata", {})
        kisa = _duz(em.get("LicenseShortName", {}).get("value", ""))
        anahtar = kisa.lower()
        if anahtar not in LISANS_ESLEME:
            print(f"  ! {dosya}: lisans kapalı kümede yok ({kisa!r})")
            return None
        lisans, surum, metin = LISANS_ESLEME[anahtar]
        # Kamu malı dosyalarında Commons `LicenseUrl` boş bırakıyor, ama
        # `medya_lisans_url_zorunlu` kısıtı yalnız telifli/bilinmiyor'u muaf
        # tutuyor. Depodaki öteki kamu malı satırlarıyla aynı adres yazılır.
        lisans_url = _duz(em.get("LicenseUrl", {}).get("value", "")) or None
        if lisans == "kamu_mali" and not lisans_url:
            lisans_url = "https://creativecommons.org/publicdomain/mark/1.0/"
        return {
            "dosya_yolu": bilgi.get("url"),
            "kaynak_url": bilgi.get("descriptionurl"),
            "lisans": lisans,
            "lisans_surum": surum,
            "lisans_metni": metin,
            "lisans_url": lisans_url,
            "sanatci": _duz(em.get("Artist", {}).get("value", "")) or None,
            "genislik": bilgi.get("width"),
            "yukseklik": bilgi.get("height"),
        }
    return None


def main() -> int:
    ayar = argparse.ArgumentParser()
    ayar.add_argument("--dry-run", action="store_true", help="yazmadan göster")
    secim = ayar.parse_args()

    yazilan = 0
    atlanan = 0
    with psycopg.connect(DSN) as bag:
        with bag.cursor() as cur:
            for slug, dosya, yil, not_metni in ARSIV:
                cur.execute(
                    "SELECT id::text FROM nokta WHERE slug = %s", (slug,)
                )
                satir = cur.fetchone()
                if satir is None:
                    print(f"  ! {slug}: nokta yok, atlandı")
                    atlanan += 1
                    continue
                nokta_id = satir[0]

                bilgi = kunye(dosya)
                if bilgi is None:
                    atlanan += 1
                    continue

                cur.execute(
                    "SELECT 1 FROM medya WHERE nokta_id = %s AND dosya_yolu = %s",
                    (nokta_id, bilgi["dosya_yolu"]),
                )
                if cur.fetchone() is not None:
                    print(f"  = {slug}: {dosya} zaten var")
                    atlanan += 1
                    continue

                cekim = datetime(yil, 1, 1, tzinfo=timezone.utc)
                print(
                    f"  + {slug}: {yil} · {bilgi['lisans_metni']} · "
                    f"{bilgi['sanatci']} · {not_metni}"
                )
                if secim.dry_run:
                    yazilan += 1
                    continue

                cur.execute(
                    """
                    INSERT INTO medya (
                        nokta_id, tur, dosya_yolu, cekim_at, lisans,
                        lisans_surum, lisans_metni, lisans_url, kaynak_url,
                        yukleyen, dogrulama, dogrulayan, dogrulama_at, arsiv_turu
                    ) VALUES (
                        %s, 'foto', %s, %s, %s, %s, %s, %s, %s, %s,
                        'onaylandi', 'kivanc', now(), 'arsiv'
                    )
                    """,
                    (
                        nokta_id,
                        bilgi["dosya_yolu"],
                        cekim,
                        bilgi["lisans"],
                        bilgi["lisans_surum"],
                        bilgi["lisans_metni"],
                        bilgi["lisans_url"],
                        bilgi["kaynak_url"],
                        bilgi["sanatci"],
                    ),
                )
                yazilan += 1
        if not secim.dry_run:
            bag.commit()

    print(f"arsiv yazildi : {yazilan}")
    print(f"atlanan       : {atlanan}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
