# "Çevremde" şeridi — mesafe + doğrulama + içerik skoru (2 Ocak 2027)

Keşfet sekmesine yatay şerit. Şemaya ve iskelete dokunmuyor, hesap
istemiyor.

## Neden üç ölçüt

Yalnız mesafeye göre sıralamak, yanı başındaki fotoğrafsız ve anlatımsız bir
noktayı en üste koyar. Kullanıcı oraya gittiğinde eli boş döner. Doğrulama ve
içerik zenginliği bu yüzden skora girer.

## "Güncellik" yerine içerik zenginliği

Önceki iş listesinde "mesafe + güncellik + doğrulama tek skorda" yazıyordu.
**Güncellik yapılamadı**: `Nokta` modelinde `guncelleme_at` alanı yok, sunucu
da taşımıyor. Uydurma bir tarih üretmek yerine yerine **içerik zenginliği**
konuldu. Gerçek "son güncellenme" için `nokta`/`icerik` tablosuna sütun
gerekir — şema değişikliği, kullanıcı kararı bekliyor.

## Skor

`app/lib/servisler/cevremde.dart` — yeni dosya:

| Bileşen | Ağırlık | Nasıl |
|---|---|---|
| Mesafe | 0,50 | menzilin içinde lineer: merkez 1,0 → menzil 0 |
| Doğrulama | 0,30 | doğrulanmış 1,0 · inceleniyor 0,5 · doğrulanmamış 0,15 |
| İçerik | 0,20 | beş sinyal × 0,2 |

İçerik sinyalleri: anlatım süresi, bölümlü ses, fotoğraf, dış içerik,
YouTube. Beşi birden varsa 1,0.

`skor = (m·0,50 + d·0,30 + i·0,20) / 1,0`

**Doğrulanmamış 0,15, sıfır değil.** Tamamen dışlamak, "rivayet" olarak
işaretlenmiş gerçek noktaları keşiften silmek olurdu; plan belgesi de
bunların silinmesini değil rivayet olarak sunulmasını söylüyor.

## Sıra

`cevremdeSirala`: skor (büyük önce) → mesafe (yakın önce) → ad (alfabetik).
Son iki kıyas skoru eşit olanlarda kararlı sıra verir; aynı girdi her zaman
aynı çıktıyı üretir (test edildi).

## Arayüz

`app/lib/ekranlar/ana_ekran.dart` — `_CevremdeSeridi` + `_CevremdeKarti`:

- Keşfet sekmesinde mesafe kartının hemen altında, yatay kaydırılır
- 208 px genişlik, 196 px yükseklik
- Her kartta: fotoğraf (yoksa yer tutucu), nokta adı, mesafe, doğrulama
  etiketi, içerik işaretleri ("Sesli anlatım · 4 bölüm · Dış içerik")
- **Skor sayısı gösterilmez**: "0,72" bir şey anlatmaz, "sesli anlatım ·
  4 bölüm" anlatır
- Arama veya kategori süzgeci açıkken şerit gizlenir (süzgeçle çelişmesin)
- Yarıçap kaydırıcısı değişince şerit de yeniden sıralanır: tek kaynak
  `_kademeler`

## Testler

`app/test/cevremde_test.dart` — **25 test**:

- `mesafePuani`: merkez 1, menzil 0, yarıda 0,5, menzil dışı 0, menzil 0/negatif → 0
- `dogrulamaPuani`: doğrulanmış 1,0, `editor` 1,0, inceleniyor 0,5, doğrulanmamış 0,15 ve **sıfırdan büyük**
- `icerikPuani`: hiçbiri 0, tek sinyal 0,2, beşi birlikte 1,0, 1,0 üstüne çıkmaz
- `cevremdeSkor`: skor 0–1 arası, yakın > uzak, zengin uzak boş yakını geçebilir, mesafe etiketi "350 m" / "1,2 km", ağırlık toplamı 0 iken çökmez
- `cevremdeSirala`: menzil dışı girmez, limit uygulanır, limit 0 sınırsız, skor eşitse yakın önce, skor+mesafe eşitse ad alfabetik, boş liste boş, kararlı sıra

`flutter test` → **235/235** (210 + 25).
`flutter analyze` → yeni uyarı yok (tek uyarı `youtube_listesi.dart:31`,
bu turdan önce de vardı).

İlk denemede bir test kırıldı: `bolumluSes` gerçek ses satırları istiyor
(`bolum_sira` dolu, onaylı, en az iki kayıt). Test verisine ses satırları
eklendi, geçti.

## Açık kalan

- **Gerçek veriyle ölçülmedi**: 150 nokta ile skor dağılımı görülmedi.
  Sıradaki turda `cevremdeSirala` gerçek JSON üzerinde çalıştırılabilir.
- **Ekran görüntüsü**: web derlemesi ayrı turda.
- **`guncelleme_at`**: şema kararı bekliyor.
