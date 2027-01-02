"""Küratörlü içeriği veritabanına yazar.

Ne yapar:
- `db/icerik_kaynaklar.py` içindeki her slug için `icerik` satırını
  özet + açıklama ile günceller, `yayin_durumu = 'dogrulama'` yapar.
- Aynı kayıt için `kaynak` satırlarını yazar (tekrar yazmaz).

Ne yapmaz:
- `yayinda` yapmaz. Yayına alma editör onayı ister
  (docs/anlatim-uretim-plani.md).
- **Yayındaki satırı geri almaz.** Bir nokta zaten `yayinda` ise metni
  güncellenir ama durumu korunur; aksi hâlde betiği her çalıştırmak
  onaylanmış içeriği doğrulamaya düşürürdü.
- Var olan bir kaynağı silmez.

Çalıştırma:
    cd C:/Users/Kıvanç/PycharmProjects/ilikehistory
    server/.venv/Scripts/python.exe db/icerik_uygula.py
"""

from __future__ import annotations

import os
import sys

import psycopg
from psycopg.rows import dict_row

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from icerik_kaynaklar import KURATOR  # noqa: E402

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)


def main() -> int:
    yazilan_icerik = 0
    yazilan_kaynak = 0
    bulunamayan: list[str] = []

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            for slug, veri in KURATOR.items():
                cur.execute(
                    "SELECT id::text AS id FROM nokta WHERE slug = %s", (slug,)
                )
                nokta = cur.fetchone()
                if nokta is None:
                    bulunamayan.append(slug)
                    continue

                # icerik: varsa güncelle, yoksa oluştur
                cur.execute(
                    """
                    INSERT INTO icerik (nokta_id, dil, baslik, ozet, aciklama,
                                        yayin_durumu)
                    VALUES (%s::uuid, 'tr', %s, %s, %s, 'dogrulama')
                    ON CONFLICT (nokta_id, dil) DO UPDATE
                    SET ozet = EXCLUDED.ozet,
                        aciklama = CASE
                            WHEN icerik.bolumler IS NOT NULL
                                 AND jsonb_array_length(icerik.bolumler) > 0
                            THEN icerik.aciklama
                            ELSE EXCLUDED.aciklama
                        END,
                        yayin_durumu = CASE
                            WHEN icerik.yayin_durumu = 'yayinda' THEN 'yayinda'
                            ELSE 'dogrulama'
                        END
                    RETURNING id::text AS id
                    """,
                    (nokta["id"], slug, veri["ozet"], veri["aciklama"]),
                )
                icerik = cur.fetchone()
                yazilan_icerik += 1

                for tur, kurum, baslik, yil, url in veri.get("kaynaklar", []):
                    # Aynı içerik + kurum + başlık varsa tekrar yazma
                    cur.execute(
                        """
                        SELECT 1 FROM kaynak
                        WHERE icerik_id = %s::uuid AND kurum = %s AND baslik = %s
                        """,
                        (icerik["id"], kurum, baslik),
                    )
                    if cur.fetchone():
                        continue
                    cur.execute(
                        """
                        INSERT INTO kaynak (icerik_id, tur, kurum, baslik, yil, url)
                        VALUES (%s::uuid, %s, %s, %s, %s, %s)
                        """,
                        (icerik["id"], tur, kurum, baslik, yil, url),
                    )
                    yazilan_kaynak += 1
        bag.commit()

    print(f"icerik yazildi : {yazilan_icerik}")
    print(f"kaynak eklendi : {yazilan_kaynak}")
    if bulunamayan:
        print(f"bulunamayan slug ({len(bulunamayan)}): {', '.join(bulunamayan)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
