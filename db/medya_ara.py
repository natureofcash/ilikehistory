"""Fotoğrafı olmayan noktalar için Vikipedi ana görselini arar.

Yol:
1. Nokta adıyla Türkçe Vikipedi'de sayfa arar (opensearch).
2. Bulunan sayfanın ana görselini (pageimages/original) alır.
3. Commons'tan lisans, sanatçı ve sayfa adresini okur.
4. Lisans kapalı kümeye eşlenirse `medya` tablosuna yazar.

Ne yapmaz:
- Dosya indirmez.
- Lisansı okunamayan görseli yazmaz.
- Zaten medyası olan noktaya dokunmaz.

Çalıştırma:
    server/.venv/Scripts/python.exe db/medya_ara.py
    server/.venv/Scripts/python.exe db/medya_ara.py --kuru   (yazmadan dener)
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

import psycopg
from psycopg.rows import dict_row

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from medya_topla import _lisans, _temiz  # noqa: E402

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)
UA = "ILikeHistory/0.1 (https://github.com/natureofcash/ilikehistory)"

# Ada göre arama yanlış eşleşme üretebilir; bu noktalar elle atlanır.
ATLA = {
    "15-temmuz",
    "sağduyu-meydani",
    "1-inci-derece-nirengi-pilyesi",
    "muze",
    "radyo-ve-iletisim-muzesi",
    "ataturk-evi",
    "turk-tarihi-muzesi",
    "milli-mucadele-ataturk-konutu",
}

# Eşleşme süzgecinde yok sayılan sözcükler.
_YOKSAY = {"aniti", "anıtı", "muzesi", "müzesi", "ve", "camii", "kulesi"}


def _get(url: str) -> dict:
    istek = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(istek, timeout=25) as y:
        return json.loads(y.read().decode("utf-8"))


def sayfa_bul(ad: str) -> str | None:
    """Ada en yakın Vikipedi sayfa başlığı; ad eşleşmesi sıkı süzülür."""
    adres = (
        "https://tr.wikipedia.org/w/api.php?action=query&format=json"
        "&list=search&srlimit=3&srsearch=" + urllib.parse.quote(ad)
    )
    try:
        d = _get(adres)
    except Exception:
        return None

    # Aranan adın anlamlı sözcükleri başlıkta geçmiyorsa eşleşme sayılmaz.
    # "Atatürk Evi" -> "Silifke Atatürk Evi", "Radyo Müzesi" -> "Milton Berle"
    # gibi kaymaları bu süzgeç keser.
    dur = {
        s
        for s in re.split(r"[\s,'’\-]+", ad.lower())
        if len(s) > 2 and s not in _YOKSAY
    }
    for s in (d.get("query") or {}).get("search", []):
        baslik = (s.get("title") or "").lower()
        if not dur:
            return s.get("title")
        gecen = sum(1 for k in dur if k in baslik)
        if gecen >= max(1, len(dur) - 1):
            return s.get("title")
    return None


def ana_gorsel(baslik: str) -> dict | None:
    """Sayfanın ana görseli: dosya adı, adres, sayfa adresi."""
    adres = (
        "https://tr.wikipedia.org/w/api.php?action=query&format=json"
        "&prop=pageimages&piprop=name|original&titles="
        + urllib.parse.quote(baslik)
    )
    try:
        d = _get(adres)
    except Exception:
        return None
    for p in (d.get("query") or {}).get("pages", {}).values():
        ad = p.get("pageimage")
        kaynak = (p.get("original") or {}).get("source")
        if not ad or not kaynak:
            return None
        # Boyut parametrelerini at; künyede yalın adres dursun.
        kaynak = kaynak.split("?")[0]
        return {"dosya": "File:" + ad, "url": kaynak}
    return None


def lisans_oku(dosya: str) -> dict | None:
    adres = (
        "https://commons.wikimedia.org/w/api.php?action=query&format=json"
        "&prop=imageinfo&iiprop=url|extmetadata&titles="
        + urllib.parse.quote(dosya)
    )
    try:
        d = _get(adres)
    except Exception:
        return None
    for p in (d.get("query") or {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata") or {}
        lisans_adi = _temiz(em.get("LicenseShortName", {}).get("value", ""))
        eslesme = _lisans(lisans_adi)
        if eslesme is None:
            return None
        tur, surum = eslesme
        lisans_url = em.get("LicenseUrl", {}).get("value")
        if not lisans_url:
            lisans_url = {
                "cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
                "kamu_mali": "https://creativecommons.org/publicdomain/mark/1.0/",
            }.get(tur, ii.get("descriptionurl"))
        return {
            "lisans": tur,
            "lisans_surum": surum,
            "lisans_metni": lisans_adi,
            "lisans_url": lisans_url,
            "sayfa": ii.get("descriptionurl"),
            "sanatci": _temiz(em.get("Artist", {}).get("value", ""))[:120],
        }
    return None


def main() -> int:
    kuru = "--kuru" in sys.argv
    yazilan = 0
    bulunan = 0
    denenen = 0

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.id::text AS id, n.slug, n.ad
                FROM nokta n
                WHERE NOT EXISTS (
                    SELECT 1 FROM medya m WHERE m.nokta_id = n.id
                )
                ORDER BY n.kategori, n.ad
                """
            )
            noktalar = cur.fetchall()

        for n in noktalar:
            if n["slug"] in ATLA:
                continue
            denenen += 1
            baslik = sayfa_bul(n["ad"])
            if not baslik:
                continue
            gorsel = ana_gorsel(baslik)
            if not gorsel:
                continue
            kunye = lisans_oku(gorsel["dosya"])
            if not kunye:
                continue
            bulunan += 1
            if kuru:
                print(f"  + {n['slug']:<38} {kunye['lisans']:<10} {baslik}")
                time.sleep(0.3)
                continue
            with bag.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans,
                                       lisans_surum, lisans_metni, lisans_url,
                                       kaynak_url, yukleyen)
                    VALUES (%s::uuid, 'foto', %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        n["id"],
                        gorsel["url"],
                        kunye["lisans"],
                        kunye["lisans_surum"],
                        kunye["lisans_metni"],
                        kunye["lisans_url"],
                        kunye["sayfa"],
                        kunye["sanatci"] or None,
                    ),
                )
            yazilan += 1
            time.sleep(0.3)
        bag.commit()

    print(f"denenen nokta  : {denenen}")
    print(f"kunye bulunan  : {bulunan}")
    print(f"medya yazildi  : {yazilan}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
