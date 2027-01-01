"""Tüm I Like History içeriğini tek HTML sayfasına döker (tek seferlik)."""
import html
import io
import json
from collections import Counter

KAYNAK = "C:/Users/Kıvanç/.abacusai-bot/session-home/tum-icerik.json"
HEDEF = "C:/Users/Kıvanç/PycharmProjects/ilikehistory/onizleme/tum-icerik.html"

d = json.load(io.open(KAYNAK, encoding="utf-8"))
durum_ad = {"yayinda": "Yayında", "dogrulama": "Doğrulamada", "taslak": "Taslak"}
renk = {"yayinda": "#2F6B5A", "dogrulama": "#A5522F", "taslak": "#55635C"}

s = []
s.append("""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<title>I Like History — tüm içerik</title>
<style>
:root{--orman:#1B3A34;--kagit:#F7F2E8;--yuzey:#FFFDF8;--murekkep:#2B3330;
--soluk:#55635C;--kehribar:#E3A23B;--yosun:#2F6B5A;--kiremit:#A5522F;--cizgi:#E0D8C8}
*{box-sizing:border-box}
body{margin:0;background:var(--kagit);color:var(--murekkep);
font:15px/1.6 Inter,system-ui,-apple-system,"Segoe UI",sans-serif}
header{background:var(--orman);color:var(--kagit);padding:28px 24px}
header h1{margin:0 0 6px;font:600 26px/1.2 Lora,Georgia,serif}
header p{margin:0;opacity:.85;font-size:13px}
.wrap{max-width:1080px;margin:0 auto;padding:24px}
.sayilar{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 24px}
.sayi{background:var(--yuzey);border:1px solid var(--cizgi);border-radius:10px;
padding:10px 14px;min-width:110px}
.sayi b{display:block;font:600 20px/1.2 Lora,Georgia,serif;color:var(--yosun)}
.sayi span{font-size:11.5px;color:var(--soluk)}
h2{font:600 18px/1.3 Lora,Georgia,serif;margin:28px 0 10px;
padding-bottom:6px;border-bottom:2px solid var(--kehribar)}
table{width:100%;border-collapse:collapse;background:var(--yuzey);
border:1px solid var(--cizgi);border-radius:10px;overflow:hidden;font-size:13px}
th{background:#EFE9DC;text-align:left;padding:8px 10px;font-size:11.5px;
letter-spacing:.03em;text-transform:uppercase;color:var(--soluk)}
td{padding:8px 10px;border-top:1px solid var(--cizgi);vertical-align:top}
td.ad{font-weight:600}
.rozet{display:inline-block;padding:1px 8px;border-radius:20px;color:#fff;
font-size:10.5px;font-weight:700}
.eksik{color:var(--kiremit);font-weight:700}
.var{color:var(--yosun);font-weight:700}
.ozet{margin:4px 0 0;font-size:12px;color:var(--soluk);max-width:520px}
.slug{font-family:ui-monospace,Consolas,monospace;font-size:11px;color:var(--soluk)}
footer{margin:36px 0 12px;font-size:12px;color:var(--soluk)}
</style></head><body>""")

s.append("<header><h1>I Like History — tüm içerik</h1>")
s.append("<p>Ankara pilotu · Çankaya + Altındağ · yalnız Türkçe · "
         "28 Aralık 2026 veritabanı dökümü</p></header><div class='wrap'>")

say = Counter(x["yayin_durumu"] for x in d)
s.append("<div class='sayilar'>")
for etiket, deger in (
    ("Nokta", len(d)),
    ("Yayında", say.get("yayinda", 0)),
    ("Doğrulamada", say.get("dogrulama", 0)),
    ("Taslak", say.get("taslak", 0)),
    ("Fotoğraflı", sum(1 for x in d if x["foto"])),
    ("Sesli", sum(1 for x in d if x["ses"])),
    ("3B model", sum(1 for x in d if x["model"])),
    ("Kaynaklı", sum(1 for x in d if x["kaynak"])),
):
    s.append(f"<div class='sayi'><b>{deger}</b><span>{etiket}</span></div>")
s.append("</div>")

for ilce in ("Çankaya", "Altındağ"):
    grup = [x for x in d if x["ilce"] == ilce]
    s.append(f"<h2>{html.escape(ilce)} — {len(grup)} nokta</h2>")
    s.append("<table><thead><tr><th>Nokta</th><th>Kategori</th><th>Durum</th>"
             "<th>Foto</th><th>Ses</th><th>3B</th><th>Kaynak</th></tr></thead><tbody>")
    for x in grup:
        dur = x["yayin_durumu"] or "taslak"
        ozet = html.escape(x["ozet"] or "")
        ad = html.escape(x["ad"])
        satir = (f"<tr><td class='ad'>{ad}"
                 f"<div class='slug'>{html.escape(x['slug'])}</div>")
        if ozet:
            satir += f"<p class='ozet'>{ozet}</p>"
        satir += "</td>"
        satir += f"<td>{html.escape(x['kategori'] or '')}</td>"
        satir += (f"<td><span class='rozet' style='background:{renk[dur]}'>"
                  f"{durum_ad[dur]}</span></td>")
        for alan in ("foto", "ses", "model", "kaynak"):
            deger = x[alan] or 0
            sinif = "var" if deger else "eksik"
            satir += f"<td class='{sinif}'>{deger}</td>"
        satir += "</tr>"
        s.append(satir)
    s.append("</tbody></table>")

s.append("<footer>Kaynak: <code>nokta</code>, <code>icerik</code>, <code>medya</code>, "
         "<code>kaynak</code> tabloları · PostGIS 5433 · <code>ilikehistory</code>. "
         "Durum satırı <code>icerik.yayin_durumu</code>; içerik yoksa taslak sayılır.</footer>")
s.append("</div></body></html>")

io.open(HEDEF, "w", encoding="utf-8").write("\n".join(s))
print("yazildi:", HEDEF, len("\n".join(s)), "bayt")
