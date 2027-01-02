# Madde 9 — Paylaşım ekranı tür seçimi (2 Ocak 2027)

Sosyal paylaşım backlog'unun 9. maddesi. Şemaya ve iskelete dokunmuyor,
hesap istemiyor.

## Ne yapıldı

`app/lib/bilesenler/paylasim_turu.dart` — yeni dosya:

- `enum PaylasimTuru { fotograf, kesif, ar }` + `etiket` + `aciklama`
- `uygun(Nokta)` — bu noktada tür kullanılabilir mi
- `uygunlar(Nokta)` — sıralı liste
- `varsayilan(Nokta)` — fotoğraf varsa fotoğraf, yoksa keşif kartı

`app/lib/bilesenler/paylasim_sayfasi.dart` — değişti:

- `baslangicTuru` ve `arKaresi` parametreleri (`PaylasimSayfasi.ac` de alır)
- Tür çipleri (`ChoiceChip`) + seçili türün tek satır açıklaması
- `_kart(medya)` — türe göre `PaylasimKarti` veya `ArPaylasimKarti`
- `dart:typed_data` importu

`app/lib/ekranlar/ar_ekrani.dart` — değişti:

- `_cek()` artık `ArPaylasimSayfasi.ac` yerine
  `PaylasimSayfasi.ac(baslangicTuru: PaylasimTuru.ar, arKaresi: bayt)` çağırıyor
- Kullanılmayan `ArPaylasimSayfasi` importu kaldırıldı

## Yedi türden üçü

Backlog'da yedi tür yazılı. Bu turda **üçü** yapıldı:

| Tür | Hesap | Durum | Neden |
|---|---|---|---|
| Fotoğraf | hayır | ✅ | mevcut `PaylasimKarti` |
| Keşif kartı | hayır | ✅ | fotoğrafsız şablon zaten vardı |
| AR karesi | hayır | ✅ | madde 3'ün kartı |
| Video | hayır | ⬜ | sunucuda 2 MP4 var, uygulamada oynatıcı yok |
| Sesli anı | **evet** | ⬜ | kullanıcı yüklemesi gerekir |
| Kişisel hikâye | **evet** | ⬜ | kullanıcı içeriği tablosu yok |
| Gezi rotası | **evet** | ⬜ | `rota` tablosu boş, uç yok |

Hesap gerektiren üçü `kullanici` tablosu boş olduğu için bu turda yapılamaz.
Video, oynatıcı işiyle birlikte ayrı paket.

## Karar korundu

Paylaşım kartı **"karşılaştırma" sunmaz** (E4 kararı). Arşiv + güncel yan yana
koyulmaz; karşılaştırma yalnız uygulama içinde `KarsilastirmaKarti` ile
yapılır. `PaylasimTuru` içine `karsilastirma` türü **eklenmedi**.

## Davranış

- Fotoğraflı noktada üç çip: Fotoğraf · Keşif kartı · AR karesi
- Fotoğrafsız noktada iki çip: Keşif kartı · AR karesi
- `baslangicTuru` uygun değilse (fotoğrafsız noktada `fotograf` gibi) yok
  sayılır, varsayılana düşer — çökme yok
- AR türünde kare gelmediyse kart yalnız arşivle hazırlanır ve bunu yazar
- E6 sosyal kanal düğmeleri ve "Kartı paylaş" düğmesi yerinde duruyor

## Testler

`app/test/paylasim_turu_test.dart` — **15 test**:

- üç tür var, etiket ve açıklamaları dolu
- fotoğraflı noktada üç tür de uygun
- fotoğrafsız noktada fotoğraf türü düşer
- varsayılan: fotoğraf varsa fotoğraf / yoksa keşif kartı
- uygunlar sırası sabit
- üç çip çıkar, fotoğraf seçili açılır
- fotoğrafsız noktada fotoğraf çipi yok
- başlangıç türü verilirse o seçili açılır
- uygun olmayan başlangıç türü yok sayılır
- keşif kartı seçilince açıklama değişir
- AR türü seçilince "Benim karem" etiketi çıkar
- AR türünde kare yoksa etiket çıkmaz
- "Kartı paylaş" düğmesi duruyor
- sosyal kanal düğmeleri duruyor

`app/test/paylasim_test.dart` — iki test **güncellendi**, çünkü çip sayısı
değişti:

- "yıl çipleri ve paylaş düğmesi görünür": 3 → **6** (3 tür + 3 yıl)
- "fotoğrafsız noktada çip çıkmaz" → **"fotoğrafsız noktada yıl çipi çıkmaz"**:
  `findsNothing` → **2** (keşif + AR)

Bu bir gerileme değil, madde 9'un bilinçli sonucu: sayfada artık tür çipleri
de var.

`flutter test` → **210/210** (195 + 15).
`flutter analyze` → yeni uyarı yok (tek uyarı `youtube_listesi.dart:31`,
bu turdan önce de vardı).

## Açık kalan

- **Android'de paylaşım yolu yok**: `paylasim_platform_yok.dart` devrede,
  `paylasilamaz` döner. `share_plus` eklemek ayrı paket.
- **Gerçek cihazda denenmedi**: `takePicture()` emülatörde çalışmıyor.
- **Ekran görüntüsü alınmadı**: web derlemesi 3–5 dakika sürüyor; sıradaki
  turda `bg` ile alınabilir.

## Sırada

Backlog'da şemasız kalan madde yok. Sıradaki işler: `0.17.0-gps.apk` saha
kurulumu ve ölçümü, sonra data işi (56 fotoğrafsız nokta, 110 noktaya anlatım).
