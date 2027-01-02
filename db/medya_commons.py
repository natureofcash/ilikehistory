"""Fotoğrafı olmayan noktalar için Commons'ta ada ve konuma göre görsel arar.

`db/medya_ara.py` yalnız Vikipedi sayfasının ana görseline bakar; sayfası
olmayan ya da ana görseli olmayan noktada boş döner. Bu betik iki yol dener:

1. **Ada göre**: Commons dosya ad alanında (`srnamespace=6`) nokta adını arar.
   Dosya adı, nokta adının anlamlı sözcüklerini taşımak zorunda.
2. **Konuma göre**: 200 m yarıçapta `list=geosearch` ile dosya arar. Bu yolda
   ad eşleşmesi aranmaz ama dosya adı "genel" sözcüklerden oluşamaz
   (`Rahmi Koç Museum.jpg` gibi) — aksi hâlde komşu yapının fotoğrafı yazılır.

Ne yapmaz:
- Dosya indirmez.
- Lisansı kapalı kümeye eşlenmeyen görseli yazmaz.
- Zaten fotoğrafı olan noktaya dokunmaz.

Çalıştırma:
    server/.venv/Scripts/python.exe db/medya_commons.py --kuru
    server/.venv/Scripts/python.exe db/medya_commons.py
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

from medya_topla import _lisans, _temiz, sayfa_gorselleri  # noqa: E402

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)
UA = "ILikeHistory/0.1 (https://github.com/natureofcash/ilikehistory)"
COMMONS = "https://commons.wikimedia.org/w/api.php"

# Ad eşleşmesinde yok sayılan sözcükler: tek başına ayırt edici değil.
_YOKSAY = {
    "aniti", "anıtı", "muzesi", "müzesi", "ve", "camii", "cami", "kulesi",
    "tarihi", "eski", "the", "house", "muze", "müze",
}

# Konum yolunda dosya adında geçmesi yasak genel sözcükler.
_GENEL = {
    "museum", "muze", "müze", "ankara", "road", "crossing", "apartman",
    "street", "sokak", "view", "genel", "panorama",
}


def _get(url: str) -> dict:
    istek = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(istek, timeout=25) as y:
        return json.loads(y.read().decode("utf-8"))


# Ada göre arama yanlış eşleşme üretebilir; bu noktalar elle atlanır.
# Her satırın gerekçesi yanında: bulunan dosya başka bir yapıya ait.
RED = {
    "ankara-zafer-aniti": "Ankara Atatürk Anıtı — Zafer Anıtı olduğu doğrulanamadı",
    "ali-bey-is-hani": "Ankara Ulus Hali içi — iş hanı değil",
    "hamamonu-tarihi-ankara-evleri": "Hamamarkası Sebil — evler değil",
    "akkopru": "Akköprü Metro İstasyonu — köprü değil",
    "yoruk-dede-turbesi": "Cenabi Ahmet Paşa Türbesi — başka türbe",
    "ataturk-evi": "Kırklareli Atatürk Evi — başka şehir",
    "haci-bayram-veli-evi": "Augustus Tapınağı çevresi — ev değil",
    "ataturk-kultur-merkezi": "İstanbul AKM (Paşabahçe mağazası) — Ankara değil",
    "yalincak": "ODTÜ Yalıncak koşu yolu — höyük değil",
    "yuksel-caddesi": "Commons'ta caddeyi gösteren dosya yok; 250 m içindeki "
                      "dosyalar GAMA İş Merkezi, Emek İş Hanı ve Güvenlik Anıtı",
}

# Elle seçilmiş dosyalar: otomatik arama yanlış adayı seçtiği ya da hiç
# seçemediği noktalarda, künyesi okunmuş ve içeriği gözle doğrulanmış dosya.
# Otomatik adaylardan önce denenir.
ELLE = {
    "kizilay-meydani": "File:KIZILAY Öcal'dan - panoramio.jpg",
    "guvenpark": "File:Güven Anıtı, Güvenpark 07.jpg",
    "adnan-otuken-il-halk-kutuphanesi": (
        "File:Adnan Ötüken İl Halk Kütüphanesi, 2021 03.jpg"
    ),
    "hitit-gunes-kursu-aniti": (
        "File:Abdi İpekçi Parkı ve Hitit Güneş Kursu Anıtı 01.jpg"
    ),
    "kocatepe-camii": "File:Kocatepe Mosque, Ankara 01.jpg",
    "tunali-hilmi-caddesi": "File:Tunalı Hilmi Caddesi.jpg",
}


def _anlamli(ad: str) -> set[str]:
    return {
        s
        for s in re.split(r"[\s,'’\-()]+", ad.lower())
        if len(s) > 2 and s not in _YOKSAY
    }


def ada_gore(ad: str) -> list[str]:
    """Commons dosya ad alanında ada göre eşleşen dosyalar."""
    adres = (
        COMMONS
        + "?action=query&format=json&list=search&srnamespace=6&srlimit=8&srsearch="
        + urllib.parse.quote(ad)
    )
    try:
        d = _get(adres)
    except Exception:
        return []
    dur = _anlamli(ad)
    if not dur:
        return []
    uyan = []
    for s in (d.get("query") or {}).get("search", []):
        baslik = s.get("title") or ""
        if not baslik.lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            continue
        gecen = sum(1 for k in dur if k in baslik.lower())
        if gecen >= max(1, len(dur) - 1):
            uyan.append(baslik)
    return uyan


def konuma_gore(enlem: float, boylam: float, ad: str) -> list[str]:
    """200 m içindeki dosyalar; dosya adı genel sözcüklerden oluşamaz."""
    adres = (
        COMMONS
        + "?action=query&format=json&list=geosearch"
        + f"&gscoord={enlem}%7C{boylam}&gsradius=200&gslimit=20&gsnamespace=6"
    )
    try:
        d = _get(adres)
    except Exception:
        return []
    dur = _anlamli(ad)
    uyan = []
    for g in (d.get("query") or {}).get("geosearch", []):
        baslik = g.get("title") or ""
        if not baslik.lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            continue
        dusuk = baslik.lower()
        # Dosya adı yalnız genel sözcüklerden oluşuyorsa komşu yapı olabilir.
        kelimeler = {k for k in re.split(r"[\s,'’\-()_.]+", dusuk) if len(k) > 2}
        if kelimeler and kelimeler <= _GENEL:
            continue
        if dur and any(k in dusuk for k in dur):
            uyan.append(baslik)
    return uyan


def sayfadan(ad: str) -> list[str]:
    """Vikipedi sayfasının görsel listesinden ada uyan dosyalar.

    Ana görsel (`pageimages`) daha önce `db/medya_ara.py` ile denendi; burada
    sayfanın gövdesindeki diğer fotoğraflar taranır.
    """
    from medya_ara import sayfa_bul

    baslik = sayfa_bul(ad)
    if not baslik:
        return []
    try:
        dosyalar = sayfa_gorselleri(baslik)
    except Exception:
        return []
    dur = _anlamli(ad)
    if not dur:
        return []
    uyan = []
    for d in dosyalar:
        dusuk = d.lower()
        if not dusuk.endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            continue
        if any(s in dusuk for s in ("logo", "icon", "map", "harita", "flag")):
            continue
        if any(k in dusuk for k in dur):
            uyan.append(d.replace("Dosya:", "File:").replace("Özel:", "File:"))
    return uyan


def kunye_oku(dosya: str) -> dict | None:
    adres = (
        COMMONS
        + "?action=query&format=json&prop=imageinfo&iiprop=url|extmetadata&titles="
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
        url = (ii.get("url") or "").split("?")[0]
        if not url:
            return None
        return {
            "dosya_yolu": url,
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
    # --slug <slug>[,<slug>] verilirse yalnız o noktalar denenir.
    suzgec: list[str] = []
    for i, a in enumerate(sys.argv):
        if a == "--slug" and i + 1 < len(sys.argv):
            suzgec = [s.strip() for s in sys.argv[i + 1].split(",") if s.strip()]
        elif a.startswith("--slug="):
            suzgec = [s.strip() for s in a.split("=", 1)[1].split(",") if s.strip()]
    yazilan = 0
    denenen = 0
    bulunan = 0

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.id::text AS id, n.slug, n.ad,
                       ST_Y(n.konum::geometry) AS enlem,
                       ST_X(n.konum::geometry) AS boylam
                FROM nokta n
                WHERE NOT EXISTS (
                    SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'foto'
                )
                  AND (%s::text[] IS NULL OR n.slug = ANY(%s::text[]))
                ORDER BY n.kategori, n.ad
                """,
                (suzgec or None, suzgec or None),
            )
            noktalar = cur.fetchall()

        for n in noktalar:
            if n["slug"] in RED:
                continue
            denenen += 1
            adaylar = (
                ([ELLE[n["slug"]]] if n["slug"] in ELLE else [])
                + ada_gore(n["ad"])
                + konuma_gore(n["enlem"], n["boylam"], n["ad"])
                + sayfadan(n["ad"])
            )
            kunye = None
            for d in dict.fromkeys(adaylar):
                kunye = kunye_oku(d)
                if kunye:
                    kunye["dosya"] = d
                    break
                time.sleep(0.2)
            if not kunye:
                continue
            bulunan += 1
            if kuru:
                print(f"  + {n['slug']:<40} {kunye['lisans']:<10} {kunye['dosya'][:52]}")
                time.sleep(0.2)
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
                        kunye["dosya_yolu"],
                        kunye["lisans"],
                        kunye["lisans_surum"],
                        kunye["lisans_metni"],
                        kunye["lisans_url"],
                        kunye["sayfa"],
                        kunye["sanatci"] or None,
                    ),
                )
            yazilan += 1
            time.sleep(0.2)
        bag.commit()

    print(f"denenen nokta  : {denenen}")
    print(f"kunye bulunan  : {bulunan}")
    print(f"medya yazildi  : {yazilan}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
