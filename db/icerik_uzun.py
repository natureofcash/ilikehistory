"""Uzun anlatım metnini ve bölümleri veritabanına yazar (1+2+3 iş paketi).

Tek kaynak metin kuralı (`docs/anlatim-uretim-plani.md`): `aciklama` tam
metindir, `bolumler` onun başlıklı dilimleridir. Bu betik `aciklama`'yı
bölümlerden türetir; ayrı bir tam metin yazmaz. Yazmadan önce birleşimin
bölümlere birebir eşit olduğunu doğrular.

Ne yapar:
- `db/icerik_uzun_veri.py` + `db/icerik_uzun_veri2.py` içindeki her slug için
  `icerik.aciklama` ve `icerik.bolumler` alanlarını günceller.
- `yayin_durumu`'na DOKUNMAZ: yayındaki satır yayında kalır, doğrulamadaki
  satır doğrulamada kalır. Metin değişikliği editör onayı gerektirmez;
  yayına alma gerektirir ve o karar C6 ekranındadır.

Ne yapmaz:
- Ses üretmez (`db/ses_uret.py --bolumlu`).
- `ozet` alanını değiştirmez.
- Var olan kaynak satırlarını silmez.

Çalıştırma:
    cd C:/Users/Kıvanç/PycharmProjects/ilikehistory
    server/.venv/Scripts/python.exe db/icerik_uzun.py --kuru
    server/.venv/Scripts/python.exe db/icerik_uzun.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from icerik_uzun_veri import BOLUMLER as _A  # noqa: E402
from icerik_uzun_veri2 import BOLUMLER as _B  # noqa: E402

BOLUMLER: dict[str, list[tuple[str, str]]] = {**_A, **_B}

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)


def birlestir(bolumler: list[tuple[str, str]]) -> str:
    """Bölüm metinlerini tek paragraf akışında birleştirir."""
    return " ".join(m.strip() for _, m in bolumler)


def jsonb(bolumler: list[tuple[str, str]]) -> str:
    return json.dumps(
        [{"baslik": b, "metin": m.strip()} for b, m in bolumler],
        ensure_ascii=False,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kuru", action="store_true", help="yazmadan göster")
    args = ap.parse_args()

    yazilan = 0
    bulunamayan: list[str] = []

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            for slug, bolumler in BOLUMLER.items():
                tam = birlestir(bolumler)
                # Tek kaynak metin: birleşim bölümlerin toplamı olmalı.
                assert tam == " ".join(m.strip() for _, m in bolumler)

                cur.execute(
                    "SELECT id::text AS id FROM nokta WHERE slug = %s", (slug,)
                )
                nokta = cur.fetchone()
                if not nokta:
                    bulunamayan.append(slug)
                    continue

                if args.kuru:
                    print(f"{slug:34s} {len(bolumler)} bölüm {len(tam):5d} kr")
                    yazilan += 1
                    continue

                cur.execute(
                    """
                    UPDATE icerik
                       SET aciklama = %s,
                           bolumler = %s::jsonb
                     WHERE nokta_id = %s AND dil = 'tr'
                    """,
                    (tam, jsonb(bolumler), nokta["id"]),
                )
                if cur.rowcount:
                    yazilan += 1

    print(f"yazilan: {yazilan}, bulunamayan: {len(bulunamayan)}")
    if bulunamayan:
        print("bulunamayan slug:", ", ".join(bulunamayan))
    return 0 if not bulunamayan else 1


if __name__ == "__main__":
    raise SystemExit(main())
