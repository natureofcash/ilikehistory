# Bölünmüş ekran modu — 2 Ocak 2027

E3 karşılaştırma kartına ikinci görünüm modu eklendi. Bugüne kadar yalnız
kaydırmalı mod vardı: iki fotoğraf üst üste, kaydırıcı aralarını açıyordu.

## Ne eklendi

`KarsilastirmaModu` — iki değer, `kaydirmali` ve `bolunmus`.

| Mod | Yerleşim | Kaydırıcı | Etiket konumu |
|---|---|---|---|
| Kaydırmalı | üst üste, arşiv soldan açılır | var | sol üst / sağ üst |
| Bölünmüş | yan yana, geçmiş solda bugün sağda | yok | her yarının kendi köşesi |

- Kart başlığının altında iki `ChoiceChip`: "Kaydırmalı" / "Bölünmüş".
- Varsayılan **kaydırmalı**: tek fotoğrafta ayrıntı daha iyi görünüyor,
  bölünmüş mod kullanıcının seçimi.
- Mod değişince alt yazı da değişir: `KarsilastirmaModu.aciklama`.
- Bölünmüş modda kaydırıcı çizilmez; iki fotoğraf da tam görünür.
- Ortada 2 px kehribar ayırıcı çizgi; iki yarı `Expanded` ile eşit.
- Kırpma yine `BoxFit.cover`'dan gelir: iki fotoğrafın en-boy oranı aynı
  olmadığı için hizalama bozulmasın.

## Değişmeyenler

- `Nokta.karsilastirilabilir` kapısı aynı: arşiv ya da güncel fotoğraf yoksa
  kart hiç çizilmez.
- Kamera açısı notu (`_AciNotu`) iki modda da aynı.
- Yıl çipleri (birden fazla arşivde) iki modda da duruyor.
- `_SoldanKirp` yalnız kaydırmalı modda kullanılıyor; silinmedi.
- Paylaşım kartı (E4) hâlâ karşılaştırma sunmuyor — bu karar değişmedi.

## Ölçüm

- `flutter analyze`: **0 hata** (yalnız önceden var olan `youtube_listesi.dart`
  uyarısı).
- `flutter test`: **178/178** (önceki 173 → +5).
  - `test/karsilastirma_test.dart`: 22 test (önceki 17 → +5).
  - Bir eski test güncellendi: yıl çipleri testi artık 4 `ChoiceChip` bekliyor
    (2 mod + 2 yıl). Sayı değişikliği modüllerin eklenmesinden, davranış aynı.

## Bilerek yapılmayanlar

- Bölünmüş modda sürükleme yok: iki yarı sabit oranda. Kullanıcı oran
  ayarlamak isterse kaydırmalı moda geçer.
- Mod seçimi hatırlanmıyor (`shared_preferences`'a yazılmadı): kart her
  açılışta kaydırmalı başlar. Kalıcı tercih istenirse tek anahtar eklenir.
- Dikey bölünme (üst/alt) eklenmedi: belge yan yana demiyor, ama tek eksen
  yeterli görüldü.
