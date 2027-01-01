"""Bölümlü anlatım önizlemesi: `onizleme/bolumler.html`.

Veritabanından üretir; harici CSS/JS yok. Her nokta için bölüm başlıkları,
bölüm süreleri, ses dosyası durumu ve toplam süre gösterilir.

Çalıştırma:
    server/.venv/Scripts/python.exe db/bolum_onizleme.py
"""

from __future__ import annotations

import html
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)
HEDEF = Path(__file__).resolve().parent.parent / "onizleme" / "bolumler.html"

CSS = """
:root{--orman:#1B3A34;--kagit:#F7F2E8;--yuzey:#FFFDF8;--murekkep:#2B3330;
--soluk:#55635C;--yosun:#2F6B5A;--kiremit:#A5522F;--kehribar:#E3A23B;
--cizgi:#E0D8C8}
*{box-sizing:border-box}
body{margin:0;background:var(--kagit);color:var(--murekkep);
font:15px/1.6 "Inter","Segoe UI",sans-serif}
header{background:var(--orman);color:var(--kagit);padding:26px 22px}
header h1{margin:0 0 6px;font:600 24px/1.25 Georgia,serif}
header p{margin:0;color:#CFC9BA;font-size:13px}
main{max-width:1080px;margin:0 auto;padding:22px}
.ozet{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 20px}
.kutu{background:var(--yuzey);border:1px solid var(--cizgi);border-radius:10px;
padding:12px 16px;min-width:120px}
.kutu b{display:block;font-size:22px;color:var(--orman)}
.kutu span{font-size:11px;letter-spacing:.04em;text-transform:uppercase;
color:var(--soluk)}
.nokta{background:var(--yuzey);border:1px solid var(--cizgi);border-radius:12px;
padding:16px 18px;margin:0 0 14px}
.nokta h2{margin:0 0 2px;font:600 17px/1.3 Georgia,serif;color:var(--orman)}
.alt{font-size:12px;color:var(--soluk);margin:0 0 10px}
.rozet{display:inline-block;font-size:11px;padding:1px 8px;border-radius:99px;
background:#EFE8D8;color:var(--soluk);margin-left:6px}
.rozet.tam{background:#DDEBE4;color:var(--yosun)}
.rozet.eksik{background:#F6E2D8;color:var(--kiremit)}
ol{margin:0;padding-left:20px}
li{margin:0 0 8px}
li b{color:var(--murekkep)}
li .sure{font-size:12px;color:var(--soluk);margin-left:6px}
li p{margin:2px 0 0;font-size:13px;color:var(--soluk)}
.yok{font-size:12px;color:var(--kiremit)}
footer{max-width:1080px;margin:0 auto;padding:10px 22px 30px;font-size:12px;
color:var(--soluk)}
"""


def sure(saniye: int | None) -> str:
    if not saniye:
        return "—"
    return f"{saniye // 60}:{saniye % 60:02d}"


def main() -> int:
    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.slug, n.ad, i.yayin_durumu, i.anlatim_suresi_sn,
                       i.bolumler
                FROM icerik i JOIN nokta n ON n.id = i.nokta_id
                WHERE i.dil = 'tr' AND i.bolumler IS NOT NULL
                ORDER BY n.ad
                """
            )
            noktalar = cur.fetchall()
            cur.execute(
                """
                SELECT nokta_id::text AS nokta_id, bolum_sira, bolum_baslik,
                       sure_sn, dogrulama
                FROM medya
                WHERE tur = 'ses' AND bolum_sira IS NOT NULL
                ORDER BY nokta_id, bolum_sira
                """
            )
            sesler: dict[str, dict[int, dict]] = {}
            for s in cur.fetchall():
                sesler.setdefault(s["nokta_id"], {})[s["bolum_sira"]] = s
            cur.execute(
                """
                SELECT n.id::text AS id FROM nokta n
                JOIN icerik i ON i.nokta_id = n.id
                WHERE i.dil = 'tr' AND i.bolumler IS NOT NULL
                """
            )
            kimlikler = [r["id"] for r in cur.fetchall()]

    # nokta_id ile slug eşlemesi için ikinci sorgu gerekmesin: slug anahtarı.
    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.id::text AS id, n.slug FROM nokta n
                JOIN icerik i ON i.nokta_id = n.id
                WHERE i.dil = 'tr' AND i.bolumler IS NOT NULL
                """
            )
            sluglar = {r["id"]: r["slug"] for r in cur.fetchall()}

    toplam_bolum = 0
    toplam_sesli = 0
    toplam_sure = 0
    parcalar: list[str] = []
    for n in noktalar:
        bolumler = n["bolumler"] or []
        toplam_bolum += len(bolumler)
        sesli = sesler.get(
            next((k for k, v in sluglar.items() if v == n["slug"]), ""), {}
        )
        var = sum(1 for i in range(len(bolumler)) if i in sesli)
        toplam_sesli += var
        toplam_sure += n["anlatim_suresi_sn"] or 0

        durum = "tam" if var == len(bolumler) else ("eksik" if var else "")
        rozet = (
            f'<span class="rozet {durum}">{var}/{len(bolumler)} ses</span>'
        )
        satirlar = []
        for i, b in enumerate(bolumler):
            s = sesli.get(i)
            sure_metni = sure(s["sure_sn"]) if s else "ses yok"
            satirlar.append(
                f"<li><b>{html.escape(b['baslik'])}</b>"
                f'<span class="sure">{sure_metni}</span>'
                f"<p>{html.escape(b['metin'][:150])}…</p></li>"
            )
        parcalar.append(
            f'<section class="nokta"><h2>{html.escape(n["ad"])}</h2>'
            f'<p class="alt">{html.escape(n["slug"])} · '
            f'{html.escape(n["yayin_durumu"])} · '
            f'{sure(n["anlatim_suresi_sn"])} toplam{rozet}</p>'
            f'<ol>{"".join(satirlar)}</ol></section>'
        )

    sayfa = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bölümlü anlatım — I Like History</title>
<style>{CSS}</style></head>
<body>
<header>
  <h1>Bölümlü anlatım</h1>
  <p>Her nokta dört bölüm: başlık, metin ve bölüm başına ses.
     Metin tek kaynaktan gelir; bölümlerin birleşimi açıklamaya eşittir.</p>
</header>
<main>
  <div class="ozet">
    <div class="kutu"><b>{len(noktalar)}</b><span>nokta</span></div>
    <div class="kutu"><b>{toplam_bolum}</b><span>bölüm</span></div>
    <div class="kutu"><b>{toplam_sesli}</b><span>sesli bölüm</span></div>
    <div class="kutu"><b>{sure(toplam_sure)}</b><span>toplam süre</span></div>
  </div>
  {"".join(parcalar)}
</main>
<footer>Veritabanından üretildi: db/bolum_onizleme.py ·
icerik.bolumler + medya.bolum_sira</footer>
</body></html>
"""
    HEDEF.parent.mkdir(parents=True, exist_ok=True)
    HEDEF.write_text(sayfa, encoding="utf-8")
    print(f"yazildi: {HEDEF} {HEDEF.stat().st_size} bayt")
    print(f"nokta {len(noktalar)} · bölüm {toplam_bolum} · sesli {toplam_sesli}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
