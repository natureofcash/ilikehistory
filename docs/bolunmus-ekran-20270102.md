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
- `flutter test`: **185/185** (önceki 178 → +7).
  - `test/karsilastirma_test.dart`: 29 test (önceki 22 → +7).
  - Bir eski test güncellendi: yıl çipleri testi artık 4 `ChoiceChip` bekliyor
    (2 mod + 2 yıl). Sayı değişikliği modüllerin eklenmesinden, davranış aynı.

## Mod tercihi kalıcı (ek)

Seçilen mod `shared_preferences`'a yazılıyor, kart açılışta okuyor.

- Anahtar: `karsilastirma_modu_v1` — tema anahtarından (`tema_modu_v1`) ayrı,
  biri bozulursa diğeri etkilenmesin.
- `KarsilastirmaModu.coz(String?)`: tanınmayan değerde `null`, sessizce
  varsayılana düşülür.
- `karsilastirmaModuYukle()` / `karsilastirmaModuKaydet()`: hata yutulur,
  tercih okunamazsa kart varsayılan modda açılır.
- Öncelik: **adres parametresi > kayıtlı tercih > varsayılan**. `NoktaDetay.
  baslangicKarsilastirma` ve `KarsilastirmaKarti.baslangicModu` artık `null`
  alabiliyor; `null` ise kayıt okunur, açıkça bir mod verilmişse kayıt okunmaz.
  Böylece `?karsilastirma=bolunmus` ekran görüntüsü bağlantısı kayıttan
  etkilenmiyor.
- Test: `SharedPreferences.setMockInitialValues` ile 7 yeni test (kaydet/yükle,
  kayıtlı mod açılışta uygulanır, adres parametresi kaydı ezer).

## Bilerek yapılmayanlar

- Bölünmüş modda sürükleme yok: iki yarı sabit oranda. Kullanıcı oran
  ayarlamak isterse kaydırmalı moda geçer.
- Mod seçimi artık hatırlanıyor (`karsilastirma_modu_v1`); yukarıdaki ek
  bölüme bakın.
- Dikey bölünme (üst/alt) eklenmedi: belge yan yana demiyor, ama tek eksen
  yeterli görüldü.
