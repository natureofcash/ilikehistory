"""Vikipedi/Wikimedia Commons'tan lisanslı fotoğraf künyesi toplar.

Ne yapar:
- Her nokta için Türkçe Vikipedi sayfasındaki görselleri listeler.
- Commons'tan her görselin lisansını, sanatçısını ve sayfa adresini okur.
- `medya` tablosuna `tur='foto'` satırı yazar; lisans kapalı kümesine eşler.

Ne yapmaz:
- Dosyayı indirmez. `dosya_yolu` uzak adrestir (kaynak_url), çünkü depolama
  ve lisans denetimi ayrı iş (docs/veri-modeli.md `medya`).
- Lisansı okunamayan görseli yazmaz.

Çalıştırma:
    server/.venv/Scripts/python.exe db/medya_topla.py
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

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)
UA = "ILikeHistory/0.1 (https://github.com/natureofcash/ilikehistory)"

# slug -> Türkçe Vikipedi sayfa adı
SAYFALAR: dict[str, str] = {
    "ankara-kalesi": "Ankara Kalesi",
    "akkale": "Ankara Kalesi",
    "kale-kapisi-ve-saat-kulesi": "Ankara Kalesi",
    "anadolu-medeniyetleri-muzesi": "Anadolu Medeniyetleri Müzesi",
    "anadolu-medeniyetleri": "Anadolu Medeniyetleri Müzesi",
    "augustus-tapinagi": "Augustus Tapınağı",
    "roma-hamami": "Ankara Roma Hamamı",
    "haci-bayram-camii": "Hacı Bayram Camii",
    "arslanhane-camii": "Arslanhane Camii",
    "ahi-elvan-camii": "Ahi Elvan Camii",
    "karacabey-hamami": "Karacabey Hamamı",
    "cengelhan": "Çengelhan",
    "cukur-han": "Çukur Han",
    "pirinc-han": "Pirinç Han",
    "birinci-tbmm": "Kurtuluş Savaşı Müzesi",
    "cumhuriyet-muzesi": "Cumhuriyet Müzesi",
    "ankara-roma-tiyatrosu": "Ankara Roma Tiyatrosu",
    "julianus-sutunu": "Julianus Sütunu",
    "aziz-klemens-kilisesi": "Aziz Klemens Kilisesi",
    "etnografya-muzesi": "Ankara Etnografya Müzesi",
    "ankara-resim-ve-heykel-muzesi": "Ankara Resim ve Heykel Müzesi",
    "ankara-palas": "Ankara Palas",
    "hamamonu-tarihli-ankara-evleri": "Hamamönü",
    "hamamonu-tarihi-ankara-evleri": "Hamamönü",
    "erimtan-arkeoloji-ve-sanat-muzesi": "Erimtan Arkeoloji ve Sanat Müzesi",
    "cermodern": "CerModern",
    "ptt-pul-muzesi": "PTT Pul Müzesi",
    "altinkoy-acik-hava-muzesi": "Altınköy Açık Hava Müzesi",
    "kursunlu-camii": "Kurşunlu Camii (Ankara)",
}

# Commons lisans adı -> (kapalı küme değeri, sürüm)
LISANS_ESLEME = [
    (r"^CC0", "cc0", None),
    (r"^CC BY-SA (\d\.\d)", "cc_by_sa", 1),
    (r"^CC BY (\d\.\d)", "cc_by", 1),
    (r"^CC BY-NC-SA (\d\.\d)", "cc_by_nc", 1),
    (r"^CC BY-NC (\d\.\d)", "cc_by_nc", 1),
    (r"^CC BY-ND (\d\.\d)", "cc_by_nd", 1),
    (r"^Public domain", "kamu_mali", None),
    (r"^PD", "kamu_mali", None),
]


def _get(url: str) -> dict:
    istek = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(istek, timeout=25) as y:
        return json.loads(y.read().decode("utf-8"))


def _lisans(ad: str) -> tuple[str, str | None] | None:
    for kalip, deger, surum_grup in LISANS_ESLEME:
        e = re.match(kalip, ad or "")
        if e:
            surum = e.group(surum_grup) if surum_grup else None
            return deger, surum
    return None


def _temiz(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html or "").strip()


def sayfa_gorselleri(baslik: str) -> list[str]:
    adres = (
        "https://tr.wikipedia.org/w/api.php?action=query&format=json"
        "&prop=images&imlimit=20&titles=" + urllib.parse.quote(baslik)
    )
    d = _get(adres)
    for p in (d.get("query") or {}).get("pages", {}).values():
        return [i["title"] for i in (p.get("images") or [])]
    return []


def gorsel_kunye(dosyalar: list[str]) -> list[dict]:
    if not dosyalar:
        return []
    # Commons API "Dosya:" değil "File:" öneki ister.
    adlar = [d.replace("Dosya:", "File:").replace("Özel:", "File:") for d in dosyalar]
    # Logo, ikon, harita ve SVG'ler fotoğraf değil; künyeye girmesin.
    adlar = [
        a
        for a in adlar
        if not a.lower().endswith((".svg", ".png", ".gif"))
        and not any(
            s in a.lower()
            for s in ("logo", "icon", "map", "harita", "coat of arms", "flag")
        )
    ]
    if not adlar:
        return []
    adres = (
        "https://commons.wikimedia.org/w/api.php?action=query&format=json"
        "&prop=imageinfo&iiprop=url|extmetadata&titles="
        + urllib.parse.quote("|".join(adlar))
    )
    d = _get(adres)
    cikti: list[dict] = []
    for p in (d.get("query") or {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata") or {}
        lisans_adi = _temiz(em.get("LicenseShortName", {}).get("value", ""))
        eslesme = _lisans(lisans_adi)
        if eslesme is None or not ii.get("url"):
            continue
        tur, surum = eslesme
        # Kısıt `medya_lisans_url_zorunlu`: telifli/bilinmiyor dışında adres ister.
        lisans_url = em.get("LicenseUrl", {}).get("value")
        if not lisans_url:
            lisans_url = {
                "cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
                "kamu_mali": "https://creativecommons.org/publicdomain/mark/1.0/",
            }.get(tur, ii.get("descriptionurl"))
        cikti.append(
            {
                "baslik": p.get("title", ""),
                "url": ii["url"],
                "sayfa": ii.get("descriptionurl"),
                "lisans": tur,
                "lisans_surum": surum,
                "lisans_metni": lisans_adi,
                "lisans_url": lisans_url,
                "sanatci": _temiz(em.get("Artist", {}).get("value", ""))[:120],
            }
        )
    return cikti


def main() -> int:
    yazilan = 0
    atlanan = 0
    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            for slug, sayfa in SAYFALAR.items():
                cur.execute(
                    "SELECT id::text AS id FROM nokta WHERE slug = %s", (slug,)
                )
                nokta = cur.fetchone()
                if nokta is None:
                    atlanan += 1
                    continue

                try:
                    dosyalar = sayfa_gorselleri(sayfa)
                    kunyeler = gorsel_kunye(dosyalar[:6])
                except Exception as hata:  # ağ hatası: noktayı atla, durma
                    print(f"  ! {slug}: {hata}")
                    atlanan += 1
                    continue

                for k in kunyeler[:3]:
                    cur.execute(
                        """
                        SELECT 1 FROM medya
                        WHERE nokta_id = %s::uuid AND kaynak_url = %s
                        """,
                        (nokta["id"], k["url"]),
                    )
                    if cur.fetchone():
                        continue
                    cur.execute(
                        """
                        INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans,
                                           lisans_surum, lisans_metni,
                                           lisans_url, kaynak_url, yukleyen)
                        VALUES (%s::uuid, 'foto', %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            nokta["id"],
                            k["url"],
                            k["lisans"],
                            k["lisans_surum"],
                            k["lisans_metni"],
                            k["lisans_url"],
                            k["sayfa"],
                            k["sanatci"] or None,
                        ),
                    )
                    yazilan += 1
                time.sleep(0.4)
        bag.commit()

    print(f"medya yazildi : {yazilan}")
    print(f"atlanan nokta : {atlanan}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
