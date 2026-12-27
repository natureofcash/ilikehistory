#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
noktalar.json -> db/tohum.sql

150 noktayi PostGIS semasina aktarilabilir SQL'e cevirir.
Nokta kayitlarinin yaninda her nokta icin bir Turkce `icerik` satiri yazar.
Cikti tek islemde calisir; tekrar calistirilirsa once temizler (TRUNCATE).

Kullanim:
    python db/tohum_uret.py
    psql -v ON_ERROR_STOP=1 -d ilikehistory -f db/tohum.sql
"""
import json
import os
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAYNAK = os.path.join(KOK, "app", "assets", "data", "noktalar.json")
CIKTI = os.path.join(KOK, "db", "tohum.sql")


def kac(metin):
    """SQL tek tirnak kacisi. None -> NULL."""
    if metin is None:
        return "NULL"
    return "'" + str(metin).replace("'", "''") + "'"


def main():
    if not os.path.exists(KAYNAK):
        sys.exit("Kaynak yok: %s" % KAYNAK)
    with open(KAYNAK, encoding="utf-8") as f:
        veri = json.load(f)
    noktalar = veri.get("noktalar", [])

    satirlar = []
    for n in noktalar:
        satirlar.append(
            "  ({slug}, {ad}, ST_SetSRID(ST_MakePoint({boylam}, {enlem}), 4326)::geography, "
            "{yuruyus}, {arac}, {kategori}, {donem}, {sehir}, {ilce}, {osm})".format(
                slug=kac(n["id"]),
                ad=kac(n["ad"]),
                boylam=n["boylam"],
                enlem=n["enlem"],
                yuruyus=int(n.get("etkilesim_yari_capi_m") or 150),
                arac=int(n.get("arac_yari_capi_m") or 500),
                kategori=kac(n.get("kategori") or "diger"),
                donem=kac(n.get("donem")),
                sehir=kac(n.get("sehir") or "Ankara"),
                ilce=kac(n.get("ilce")),
                osm=kac(n.get("osm")),
            )
        )

    # ── Icerik satirlari ──────────────────────────────────────────
    # ozet/aciklama JSON'da henuz yazilmadi (hepsi null). Bos metin yerine
    # durust bir yer tutucu yazilir ve kayit 'taslak' kalir: yayina cikmaz,
    # API'de de dogrulama='kaynak_dogrulanmali' olarak gorunur.
    icerik_satirlari = []
    yer_tutucu = "[Anlatım henüz yazılmadı — kaynak doğrulanmalı]"
    for n in noktalar:
        ozet = n.get("ozet")
        aciklama = n.get("aciklama") or yer_tutucu
        icerik_satirlari.append(
            "  ((SELECT id FROM nokta WHERE slug = {slug}), 'tr', {baslik}, "
            "{ozet}, {aciklama}, 'taslak', NULL, NULL)".format(
                slug=kac(n["id"]),
                baslik=kac(n["ad"]),
                ozet=kac(ozet),
                aciklama=kac(aciklama),
            )
        )

    with open(CIKTI, "w", encoding="utf-8", newline="\n") as f:
        f.write("-- I Like History — tohum verisi\n")
        f.write("-- Kaynak: app/assets/data/noktalar.json (surum %s)\n" % veri.get("surum"))
        f.write("-- Uretim: db/tohum_uret.py — elle duzenlemeyin, yeniden uretin.\n")
        f.write("-- Nokta sayisi: %d\n\n" % len(noktalar))
        f.write("BEGIN;\n\n")
        f.write("TRUNCATE nokta CASCADE;\n\n")
        f.write(
            "INSERT INTO nokta (slug, ad, konum, etkilesim_yari_capi_m, "
            "arac_yari_capi_m, kategori, donem, sehir, ilce, osm_kimlik) VALUES\n"
        )
        f.write(",\n".join(satirlar))
        f.write("\nON CONFLICT (slug) DO NOTHING;\n\n")
        f.write(
            "INSERT INTO icerik (nokta_id, dil, baslik, ozet, aciklama, "
            "yayin_durumu, dogrulayan, dogrulama_at) VALUES\n"
        )
        f.write(",\n".join(icerik_satirlari))
        f.write("\nON CONFLICT (nokta_id, dil) DO NOTHING;\n\n")
        f.write("COMMIT;\n")

    print("nokta  : %d" % len(noktalar))
    print("icerik : %d" % len(icerik_satirlari))
    print("cikti  : %s" % CIKTI)


if __name__ == "__main__":
    main()
