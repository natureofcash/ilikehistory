"""Küratörlü içeriği uygulamanın gömülü veri setine yazar.

`db/icerik_kaynaklar.py` içindeki metinleri `app/assets/data/noktalar.json`
dosyasına aktarır. Sunucu olmadan da uygulama içeriği göstersin diye.

Kural:
- `dogrulama` alanı `onay_bekliyor` olur; `dogrulanmis` YAPILMAZ. Yayına alma
  editör onayı ister (docs/anlatim-uretim-plani.md).
- `surum` bir artırılır; uygulama önbelleği sürüm anahtarıyla yenilenir.

Çalıştırma:
    server/.venv/Scripts/python.exe db/icerik_json.py
"""

from __future__ import annotations

import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from icerik_kaynaklar import KURATOR  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_YOLU = os.path.join(KOK, "app", "assets", "data", "noktalar.json")


def main() -> int:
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
        nokta["aciklama"] = icerik["aciklama"]
        nokta["dogrulama"] = "onay_bekliyor"
        # Model yayin durumunu `yayin_durumu` alanından okur; ikisi birlikte yazılır.
        nokta["yayin_durumu"] = "dogrulama"
        yazilan += 1

    veri["surum"] = eski_surum + 1
    veri["_not"] = (
        "Gömülü prototip veri seti. Anlatımı yazılmış noktalarda "
        "dogrulama='onay_bekliyor'; editör onayı olmadan yayına alınmaz."
    )

    with io.open(JSON_YOLU, "w", encoding="utf-8", newline="\n") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"surum {eski_surum} -> {veri['surum']}")
    print(f"icerik yazildi : {yazilan}")
    if bulunamayan:
        print(f"bulunamayan slug ({len(bulunamayan)}): {', '.join(bulunamayan)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
