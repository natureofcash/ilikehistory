# Madde 3 — AR karesi yakalama ve paylaşım (2 Ocak 2027)

Sosyal paylaşım backlog'unun 3. maddesi. Şemaya ve iskelete dokunmuyor,
hesap istemiyor; mevcut `camera`, `RepaintBoundary` ve `paylasBayt` yolları
yeniden kullanıldı.

## Ne yapıldı

`app/lib/bilesenler/ar_paylasim_karti.dart` — yeni dosya:

- `ArPaylasimKarti` — 1080×1080 px kart. Üst şeritte marka, ortada kare,
  altta yer adı / yıl geçişi / künye / uyarı.
- `ArPaylasimSayfasi` — kartı 320 px önizler, `Paylaş` düğmesiyle PNG üretir.
- Kart `RepaintBoundary` ile sarılı; `kartiPaylas` (E4'ten) yeniden kullanıldı.

`app/lib/ekranlar/ar_ekrani.dart` — değişti:

- `_cek()`: `CameraController.takePicture()` → `readAsBytes()` → paylaşım
  sayfası. Kamera yoksa veya kare alınamazsa akış kesilmez, sayfa arşivle
  açılır.
- `_AltPanel`'e `cekiliyor` + `onCek` eklendi; "Kareyi çek ve paylaş" düğmesi.
- `dart:typed_data` importu.

## Üç yol, hangisi seçildi

Backlog'da yazılı üç yol:

| Yol | Ne | Bu tur |
|---|---|---|
| **B — ekran yakalama** | `RepaintBoundary.toImage()` | **seçildi** |
| A — ham fotoğraf | `takePicture()` baytları doğrudan | **yedek olarak kullanıldı** |
| C — sunucuda birleştirme | ffmpeg ile sunucu tarafı | Faz 3 |

Uygulamada ikisi birlikte: `takePicture()` canlı kareyi verir, kart
`RepaintBoundary` ile 1080×1080 PNG üretir. Yani "A'nın girdisi + B'nin
çıktısı". C'ye gerek kalmadı.

## Doğruluk kuralları korundu

- Kartta **"karşılaştırma"** kelimesi yok. Alt şerit açıkça yazar:
  "Birebir hizalama değildir: iki fotoğraf aynı açıdan çekilmemiştir."
- Canlı kare **"Benim karem"**, arşiv **"Arşiv · 1893"** etiketiyle ayrılır.
  İki fotoğrafın hangisi olduğu karışmaz.
- Arşiv yoksa kart "Arşiv fotoğrafı yok" yazar; uydurma yıl basılmaz.
- Künye lisansın istediği atıfı taşır (`sanatçı · lisans`).

## EXIF yazılmaz

`RenderRepaintBoundary.toImage()` + `toByteData(png)` yalnız piksel üretir;
metaveri taşımaz. Kareye konum, cihaz modeli veya tarih **gömülmez** —
paylaşılan görselden nokta konumu sızmaz. Bu, `paylasim_karti.dart`'taki E4
davranışıyla aynı.

## Testler

`app/test/ar_paylasim_test.dart` — **10 test**:

- boyut 1080
- marka, yer adı ve uyarı çizilir
- arşiv etiketi yılla çıkar ("Arşiv · 1893", "1893 → bugün")
- canlı kare varsa "Benim karem" çıkar
- canlı kare yoksa "Benim karem" çıkmaz
- arşiv yoksa "Arşiv fotoğrafı yok" yazar
- koyu temada da çizilir
- opaklık 0–1 arasında kırpılır (−0.5, 1.7 dahil)
- paylaşım sayfası: düğme + "Kamera karesi alınamadı" notu
- canlı kare varsa EXIF notu çıkar

`toImage` test ortamında çalıştırılmadı: `RenderRepaintBoundary.toImage` +
`pumpAndSettle` testte takılıyor (600 s zaman aşımı, daha önce yaşandı).
Kartın çizimi ve metinleri sınandı; gerçek yakalama saha testinde görülecek.

`flutter test` → **195/195** (önceki 185 + 10).
`flutter analyze` → yeni uyarı yok (tek uyarı `youtube_listesi.dart:31`
`unused_local_variable`, bu turdan önce de vardı).

## Açık kalan

- **Gerçek cihazda denenmedi**: `takePicture()` emülatörde ve testte
  çalışmıyor. Saha testinde görülecek.
- **Android'de paylaşım yolu yok**: `paylasim_platform_yok.dart` devrede;
  `paylasilamaz` döner. Android için `share_plus` eklemek ayrı iş paketi
  (backlog madde 9 ile birlikte).
- **iOS derlenmedi**: macOS yok.

## Sırada

Backlog madde 9 — paylaşım ekranında tür seçimi (AR karesi / karşılaştırma /
tek fotoğraf). Bu madde 3'ün üstüne oturur.
