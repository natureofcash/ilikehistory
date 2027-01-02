"""Küratörlü içeriği uygulamanın gömülü veri setine yazar.

`db/icerik_kaynaklar.py` içindeki metinleri `app/assets/data/noktalar.json`
dosyasına aktarır. Sunucu olmadan da uygulama içeriği göstersin diye.

Kural:
- Varsayılan: `dogrulama` alanı `onay_bekliyor`, `yayin_durumu` `dogrulama`.
  Yayına alma editör onayı ister (docs/anlatim-uretim-plani.md).
- `--yayina-al` verilirse: `dogrulanmis` + `yayinda`. Yalnız kullanıcı
  açıkça onay verdiğinde kullanılır.
- `--koru-yayinda` verilirse: hâlihazırda `yayinda` olan noktaya dokunulmaz;
  yalnız yeni eklenen içerik `dogrulama` durumuna yazılır.
- `--dbden-durum` verilirse: yayın durumu JSON'daki eski değerden değil,
  veritabanındaki `icerik.yayin_durumu` alanından okunur. JSON bozulduğunda
  (ör. yayındaki nokta yanlışlıkla `dogrulama`ya düştüğünde) durumu geri
  getirmek için kullanılır.
- `surum` bir artırılır; uygulama önbelleği sürüm anahtarıyla yenilenir.

Çalıştırma:
    server/.venv/Scripts/python.exe db/icerik_json.py
    server/.venv/Scripts/python.exe db/icerik_json.py --yayina-al
    server/.venv/Scripts/python.exe db/icerik_json.py --koru-yayinda
    server/.venv/Scripts/python.exe db/icerik_json.py --dbden-durum
"""

from __future__ import annotations

import io
import json
import os
import sys

import psycopg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from icerik_kaynaklar import KURATOR  # noqa: E402

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_YOLU = os.path.join(KOK, "app", "assets", "data", "noktalar.json")


def main() -> int:
    yayina = "--yayina-al" in sys.argv
    koru = "--koru-yayinda" in sys.argv
    dbden = "--dbden-durum" in sys.argv

    db_durum: dict[str, str] = {}
    if dbden:
        with psycopg.connect(DSN) as bag, bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.slug, i.yayin_durumu
                FROM icerik i JOIN nokta n ON n.id = i.nokta_id
                WHERE i.dil = 'tr'
                """
            )
            db_durum = {slug: durum for slug, durum in cur.fetchall()}

    with io.open(JSON_YOLU, encoding="utf-8") as f:
        veri = json.load(f)

    eski_surum = veri.get("surum", 0)
    yazilan = 0
    bulunamayan: list[str] = []

    indeks = {n["id"]: n for n in veri["noktalar"]}
    for slug, icerik in KURATOR.items():
        nokta = indeks.get(slug)
        if nokta is None:
            bulunamayan.append(slug)
            continue
        nokta["ozet"] = icerik["ozet"]
        # Bölümlü anlatımı olan noktada `aciklama` bölümlerin birleşimidir;
        # KURATOR'deki kısa metin onu ezmemeli (db/bolum_aciklama_duzelt.sql).
        bolumler = nokta.get("bolumler") or []
        if bolumler:
            nokta["aciklama"] = " ".join(
                (b.get("metin") or "").strip()
                for b in sorted(bolumler, key=lambda b: b.get("sira") or 0)
            ).strip()
        else:
            nokta["aciklama"] = icerik["aciklama"]
        nokta["kaynaklar"] = [
            {
                "tur": tur,
                "kurum": kurum,
                "baslik": baslik,
                "yil": yil,
                "url": url,
            }
            for tur, kurum, baslik, yil, url in icerik.get("kaynaklar", [])
        ]
        if dbden:
            durum = db_durum.get(slug, "dogrulama")
            nokta["yayin_durumu"] = durum
            nokta["dogrulama"] = (
                "dogrulanmis" if durum == "yayinda" else "onay_bekliyor"
            )
        elif yayina:
            nokta["dogrulama"] = "dogrulanmis"
            nokta["yayin_durumu"] = "yayinda"
        elif koru and nokta.get("yayin_durumu") == "yayinda":
            # Yayındaki içerik korunur; yalnız yeni eklenenler doğrulamaya düşer.
            yazilan += 1
            continue
        else:
            nokta["dogrulama"] = "onay_bekliyor"
            # Model yayin durumunu `yayin_durumu` alanından okur; ikisi birlikte yazılır.
            nokta["yayin_durumu"] = "dogrulama"
        yazilan += 1

    veri["surum"] = eski_surum + 1
    if yayina:
        veri["_not"] = (
            "Gömülü prototip veri seti. Anlatımı yazılmış noktalarda "
            "dogrulama='dogrulanmis', yayin_durumu='yayinda'; kullanıcı onayı "
            "27.12.2026."
        )
    elif dbden:
        veri["_not"] = (
            "Gömülü prototip veri seti. Yayın durumu veritabanındaki "
            "icerik.yayin_durumu alanından okunmuştur."
        )
    elif koru:
        veri["_not"] = (
            "Gömülü prototip veri seti. Önceden onaylanmış noktalar "
            "yayin_durumu='yayinda' olarak korunur; sonradan eklenen içerik "
            "dogrulama='onay_bekliyor' durumundadır."
        )
    else:
        veri["_not"] = (
            "Gömülü prototip veri seti. Anlatımı yazılmış noktalarda "
            "dogrulama='onay_bekliyor'; editör onayı olmadan yayına alınmaz."
        )

    with io.open(JSON_YOLU, "w", encoding="utf-8", newline="\n") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"surum {eski_surum} -> {veri['surum']}")
    print(f"icerik yazildi : {yazilan}")
    print(
        "durum          : "
        + ("dbden" if dbden else ("yayinda" if yayina else ("korumali" if koru else "dogrulama")))
    )
    if bulunamayan:
        print(f"bulunamayan slug ({len(bulunamayan)}): {', '.join(bulunamayan)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
