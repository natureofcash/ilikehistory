# I Like History — Tasarım Kimliği (Alternatif 2)

Tarih: 27.12.2026 · Kaynak: `I_Like_History_Alternatif_2 ve 3_Tasarim_Rehberi.docx`
Karar: **Alternatif 2** yönü ve paleti esas alındı; rehberin ölçümle
doğrulanamayan üç noktası düzeltildi.

## 1. Neden Alternatif 2, neden düzeltmeyle

Rehberin kendi metni "modern keşif dergisi" diyor: büyük görsel, kısa başlık,
ferah boşluk, kaynak künyesi görünür. Bu, uygulamanın bugünkü yapısına
(fotoğraf şeridi, sesli anlatım, kaynak kartı) Alternatif 1'in müze kataloğu
dilinden daha yakın.

Ama rehberin vurgu renkleri **açık zeminde metin olarak okunmuyor**. Ölçüm
WCAG AA'ya göre yapıldı (normal metin 4,5:1, büyük metin ve arayüz öğesi 3:1):

| Renk | Zemin | Kontrast | Sonuç |
|---|---|---|---|
| Kehribar `#E7A64B` | Fildişi `#FAF7EF` | 1,97:1 | kaldı |
| Kiremit `#C76D4D` | Fildişi `#FAF7EF` | 3,43:1 | küçük metinde kaldı |
| Sis mavisi `#7596A0` | Fildişi `#FAF7EF` | 2,96:1 | kaldı |
| Grafit `#343B38` | Fildişi `#FAF7EF` | 10,73:1 | geçti |

Bu yüzden palet korundu, **rolleri** düzeltildi: vurgu renkleri dolgu, ikon ve
işaretçi olarak kalır; metin vurgusu için koyu varyantlar kullanılır.

## 2. Palet (uygulanan)

| Rol | Hex | Kullanım | Kontrast |
|---|---|---|---|
| `mvOrman` | `#1B3A34` | üst çubuk, birincil düğme, başlık | kâğıt üstünde 11,06:1 |
| `mvKagit` | `#F7F2E8` | sayfa zemini | — |
| `mvYuzey` | `#FFFDF8` | kart yüzeyi | — |
| `mvMurekkep` | `#2B3330` | ana metin | kâğıt üstünde 11,63:1 |
| `mvMetinSoluk` | `#55635C` | ikincil metin | kâğıt üstünde 5,66:1 |
| `mvKehribar` | `#E3A23B` | tek ana vurgu: rozet zemini, seçili çip, işaret | üstünde mürekkep 5,87:1 |
| `mvYosun` | `#2F6B5A` | bağlantı, ikon, metin vurgusu | kâğıt üstünde 5,58:1 |
| `mvKiremit` | `#A5522F` | dönem etiketi, "kaynak doğrulanmalı" | kâğıt üstünde 4,89:1 |
| `mvSis` | `#7596A0` | yalnız harita suyu / dekoratif | metin olarak kullanılmaz |
| `mvCizgi` | `#E0D8C8` | ayırıcı, kenarlık | — |
| `mvKagitSoluk` | `#CFC9BA` | koyu zemin üstünde ikincil metin | orman üstünde 7,47:1 |

Dağılım: yaklaşık %65 kâğıt, %20 orman, %8 kehribar, %7 diğerleri.

**Kural:** kehribar ve sis mavisi metin rengi olarak kullanılmaz. Kehribar
yalnız dolgu; üstüne yazı gerekiyorsa `mvMurekkep` (5,87:1).

## 3. Tipografi

| Rol | Aile | Dosya | Not |
|---|---|---|---|
| Başlık | Lora | `assets/fonts/Lora.ttf` | hikâye ve ekran başlıkları |
| Gövde / arayüz | Inter | `assets/fonts/Inter.ttf` | 12–16 px, buton, filtre, künye |
| Logo | Cormorant Garamond | `assets/fonts/CormorantGaramond.ttf` | yalnız 22 px ve üstü |

Üçü de OFL lisanslı, Google Fonts deposundan alındı. Türkçe harf kapsamı
`İ ı Ğ ğ Ş ş Ç ç Ö ö Ü ü` için `fontTools` ile doğrulandı: **eksik yok**.
Cormorant ince çizgili olduğu için küçük boyutta kullanılmıyor.

## 4. Ekran düzeni (uygulanan)

Ana ekran sırası — rehberin 7. bölümü:

1. Üst alan: orman yeşili, Cormorant logo + "Geçtiğin her yerin bir hikâyesi var"
2. Arama: fildişi yüzey, orman odak kenarlığı
3. Öne çıkan keşif: geniş fotoğraf, kehribar rozet, Lora başlık, özet, mesafe, fotoğraf künyesi
4. Konum kartı
5. Listeleme yarıçapı kaydırıcısı
6. Kategori çipleri
7. Haritada keşfet çağrısı
8. Yakındaki noktalar listesi
9. Alt menü: **Keşfet · Harita · Hikâyeler · Profil**

"Hikâyeler" sekmesi yeni: sesli anlatımı onaylı noktaları süresiyle listeler.
"Profil" sekmesi eski "Hakkında"nın yerini alır; veri kaynağını ve gizliliği yazar.

## 5. Bileşen kuralları

- **Kart:** `mvYuzey` zemin, `mvCizgi` 1 px kenarlık, 14 px köşe, gölge yok.
- **Birincil düğme:** orman zemin, kâğıt yazı. **İkincil:** yüzey zemin, orman metin.
- **Seçili çip:** kehribar dolgu, mürekkep yazı. Seçili olmayan: yüzey + çizgi.
- **Durum rengi tek başına anlam taşımaz:** "kaynak doğrulanmalı" hem kiremit
  renkte hem yazıyla; doğrulama kutusu hem ikon hem metinle.
- **Dokunma hedefi** en az 44×44 px; gövde metni 12 px'in altına inmez.

## 6. Görsel dil

- Gerçek mekân fotoğrafı; yapay zekâ üretimi tarihî görsel gerçek gibi sunulmaz.
- Kartlarda Wikimedia tam boy görseli **indirilmez**: `Medya.kucukAdres`
  `/thumb/.../500px-<ad>` adresini kurar. Ölçüm: tam boy 6,1 MB, 500 px 58,6 kB.
- Commons küçük boy yalnız belirli genişlikleri kabul ediyor: 250/330/500
  çalışıyor, 512 ve üstü **400** dönüyor. Bu yüzden 500 seçildi.
- Lisans ve fotoğrafçı künyesi her kartta görünür; künyeye dokununca Commons
  sayfası açılır.

## 7. Gece modu

Açık tema varsayılan; koyu tema Profil → Görünüm anahtarıyla açılır ve
`shared_preferences` içinde `tema_modu_v1` anahtarıyla saklanır. Web'de
`?tema=koyu` adres parametresi kaydı ezer (ekran görüntüsü ve paylaşılan
bağlantı için).

Renkler sabit değil: `MvRenkler` bir `ThemeExtension`, bileşenler `context.r`
ile okur. Tema değişince `MaterialApp` yeniden kurulur, ekranlar ayrı bir kod
yolu açmadan döner.

| Rol | Açık | Koyu | Koyu zeminde kontrast |
|---|---|---|---|
| Zemin (`kagit`) | `#F7F2E8` | `#142E29` | — |
| Yüzey (`yuzey`) | `#FFFDF8` | `#20403A` | — |
| Ana metin (`murekkep`) | `#2B3330` | `#F1EDE2` | 12,36:1 |
| İkincil metin (`soluk`) | `#55635C` | `#B9B3A4` | 6,92:1 (yüzeyde 5,41:1) |
| Başlık (`baslik`) | `#1B3A34` | `#F1EDE2` | 12,36:1 |
| Vurgu (`kehribar`) | `#E3A23B` | `#E3A23B` | 6,54:1 |
| Bağlantı (`yosun`) | `#2F6B5A` | `#7FBFA8` | 6,83:1 |
| Uyarı (`kiremit`) | `#A5522F` | `#E08A63` | 5,50:1 |
| Ayırıcı (`cizgi`) | `#E0D8C8` | `#2F4F48` | — |
| Üst çubuk (`orman`) | `#1B3A34` | `#0E211D` | yazı `#F7F2E8` 11,06:1 |

Kehribar dolgunun üstüne koyu temada `kehribarUstu = #1B3A34` gelir: 6,54:1.
Üst çubuk iki temada da koyu orman olduğu için yazısı iki temada da açık
kâğıt renginde sabitlendi.

`test/tema_test.dart` bu oranları ölçer: koyu zeminde ana metin >7:1, ikincil
metin yüzeyde de >4,5:1, yosun ve kiremit >4,5:1, kehribar üstü yazı >4,5:1.
Palet sessizce bozulursa test düşer.

## 8. Geçmiş–bugün kaydırıcısı (E3)

Detay ekranında, fotoğraf şeridinin üstünde `KarsilastirmaKarti` durur.
Yalnız `Nokta.karsilastirilabilir` doğruysa çizilir: en az bir arşiv fotoğrafı
VE en az bir güncel fotoğraf olmalı.

- **Perde**: altta güncel fotoğraf, üstte arşiv. Üstteki katman `ClipRect` +
  `_SoldanKirp` ile soldan `oran` kadar gösterilir; alttaki `Slider` 0.0–1.0
  arasını sürer. Ayırıcı çizgi kehribar (`r.kehribar`), 2 px.
- **Etiketler**: sol üstte yıl (kehribar dolgu, `kehribarUstu` yazı), sağ üstte
  "Bugün" (orman dolgu, `mvAcik.kagit` yazı). İkisi de iki temada okunur.
- **Kırpma**: iki fotoğrafın en-boy oranı aynı değil; `BoxFit.cover` kullanılır,
  hizalama bozulmasın diye. Oran 4:3 sabit.
- **Birden fazla arşiv**: yıl çipleri (`ChoiceChip`) çıkar, seçilen yıl perdeye
  gelir. Sıralama eskiden yeniye (`Nokta.arsivFotograflari`).
- **Künye**: iki fotoğrafın künyesi ayrı satırda yazılır — lisansın istediği
  atıf perdenin altında da görünür.
- **Veri**: `medya.cekim_at` + `medya.arsiv_turu='arsiv'`; DB kısıtı
  `medya_arsiv_cekim_zorunlu` tarihi zorunlu kılar, yıl uydurulmaz.
- **Test**: `app/test/karsilastirma_test.dart` 9 test (model alanları, sıralama,
  koşullar, çizim, koyu tema).

## 9. Paylaşım şablonu (E4)

Detay ekranının üst çubuğundaki paylaş simgesi `PaylasimSayfasi` alt sayfasını
açar. Kart 1080×1080 px üretilir; ekranda `FittedBox` ile küçültülür, yakalanan
görüntü tam çözünürlükte kalır.

- **Şerit**: üstte orman zeminde Cormorant Garamond ile marka, yanında slogan.
- **Fotoğraf**: 4:3 kutu, `BoxFit.cover`. Arşiv fotoğrafıysa sol üstte kehribar
  "Arşiv · 1893" etiketi.
- **Alt blok**: yer adı (Lora 52 px), "ilçe · kategori · yıl" satırı (yosun),
  kaynak künyesi (soluk).
- **Doğruluk kuralı**: plan belgesi satır 187 — aynı açıdan çekilmemiş iki
  fotoğraf gerçek zaman karşılaştırması gibi sunulmaz. Kartta tek fotoğraf ve
  **kendi** çekim yılı yazar; "karşılaştırma" ifadesi geçmez.
- **Dışa aktarma**: `dart:ui` `toImage` → PNG; web'de Web Share API dosya
  paylaşımını destekliyorsa sistem sayfası, desteklemiyorsa indirme. Android ve
  iOS için `share_plus` gerekir; o paket eklenmedi, sonuç `paylasilamaz` döner
  ve sayfa bunu yazar.
- **Test**: `app/test/paylasim_test.dart` 6 test.

## 10. Sosyal medya paylaşımı (E6) ve önizleme sayfası (E7)

Paylaşım sayfası artık iki iş yapar: kartı PNG olarak dışa aktarır ve noktayı
sosyal kanallarda paylaşır.

- **Kanal düğmeleri**: X, WhatsApp, Telegram, Facebook, Instagram, TikTok,
  LinkedIn, E-posta. Her biri `server/app/sosyal.py` ile aynı kuralı yazan
  `app/lib/servisler/sosyal.dart` üzerinden adres üretir; `utm_source` kanal
  adını taşır, böylece hangi kanaldan geldiği ayrılır.
- **Instagram ve TikTok elle**: bu iki servis metin+bağlantı paylaşım adresi
  sunmuyor; gönderi yalnız uygulamadan yükleniyor. Düğme metni ve bağlantıyı
  panoya kopyalar,   uygulamayı açar; kullanıcı gönderiye yapıştırır. Görsel olarak 1080×1080
  kart ya da 9:16 video kullanılır.
- **Önizleme sayfası** `GET /paylas/{slug}`: Open Graph ve Twitter Card
  etiketleri (`og:title`, `og:description`, `og:image`, `twitter:card`),
  arşiv rozeti, künye, kanal düğmeleri ve 9:16 video oynatıcısı. Sayfa
  "karşılaştırma" sunmadığını alt satırda açıkça yazar.
- **Video servisi** `GET /medya-video/{ad}`: yalnız `.mp4`, yol kaçışı 404.
- **Doğruluk kuralı korunur**: başlık ve metin arşivde "1893 yılında çekilmiş
  bir fotoğraf" der; "o gün ile bugün karşılaştırması" demez.
- **Test**: `server/tests/test_sosyal.py` 12, `app/test/sosyal_test.dart` 11.

## 11. Bilinen eksik

- **Kamera açısı eşleştirmesi** yok (E2 🟡): `cekim_konum` ve `kamera_yonu`
  alanları tabloda duruyor, 4 arşiv satırında da boş. Çekim noktası
  bilinmediği için koordinat yazılmadı.
- Ekran görüntüsünde öne çıkan fotoğraf bazı başsız tarayıcı turlarında
  yüklenmedi (ağ zamanlaması); `tema-07-kesfet.png` yüklenmiş hâli gösterir.
