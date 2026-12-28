"""Fotoğrafsız noktalar belgesini üretir (tek seferlik)."""
import io
import json
from collections import Counter

KAYNAK = "C:/Users/Kıvanç/.abacusai-bot/session-home/fotosuz.json"
HEDEF = "docs/fotografsiz-noktalar-20261228.md"

d = json.load(io.open(KAYNAK, encoding="utf-8"))
s = []
s.append("# Fotoğrafsız noktalar — 56 nokta (28 Aralık 2026)\n")
s.append("**Durum:** Ada göre, konuma göre ve sayfa görselleri yolları tükendi. Kalan 56")
s.append("nokta için otomatik arama sonuç vermiyor; karar gerekiyor.\n")
s.append("Kaynak: `nokta` tablosunda `tur='foto'` medyası olmayan satırlar. Toplam **56**;")
s.append("bunun **9**'u `db/medya_commons.py` içindeki `RED` listesinde (yanlış eşleşme riski")
s.append("yüksek olduğu için arama dışı bırakıldı).\n")

s.append("## Dağılım\n")
s.append("| İlçe | Nokta |")
s.append("|---|---|")
for a, b in Counter(x["ilce"] for x in d).most_common():
    s.append(f"| {a} | {b} |")
s.append("")
s.append("| Kategori | Nokta |")
s.append("|---|---|")
for a, b in Counter(x["kategori"] for x in d).most_common():
    s.append(f"| {a} | {b} |")
s.append("")

s.append("## Noktalar\n")
s.append("| # | Nokta | Slug | İlçe | Kategori | RED |")
s.append("|---|---|---|---|---|---|")
for i, x in enumerate(sorted(d, key=lambda y: (y["ilce"], y["kategori"], y["ad"])), 1):
    red = "⚠️" if x["red"] else ""
    s.append(f"| {i} | {x['ad']} | `{x['slug']}` | {x['ilce']} | {x['kategori']} | {red} |")

s.append("")
s.append("## Seçenekler\n")
s.append("1. **Fotoğrafsız bırak:** uygulama zaten fotoğrafsız noktayı fotoğrafsız gösteriyor;")
s.append("   yanlış fotoğraf yazmaktan iyidir (plan kuralı).")
s.append("2. **Elle seç:** her nokta için Commons sayfası elden açılıp doğru dosya seçilir;")
s.append("   56 nokta için tahmini 3-4 saat, kredi harcamaz.")
s.append("3. **Kurum izni:** Vakıflar Genel Müdürlüğü / Kültür ve Turizm Bakanlığı envanterinden")
s.append("   izinli görsel istemek; yazışma gerektirir, pilot için uzun.")

io.open(HEDEF, "w", encoding="utf-8").write("\n".join(s) + "\n")
print("yazildi:", HEDEF, len(s), "satir")
