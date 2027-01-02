# Kızılay verisi (2 Ocak 2027)

Kullanıcının isteği: **"Kızılay için veri ekle"**.

Ölçüm sorunu: "Çevremde" testi Kızılay merkezinde 0,5 km içinde **1 nokta**,
1 km içinde **1 nokta** gösteriyordu (Güven Abidesi, 118 m). Pilot veri
Kale – Ulus – Hamamönü hattında toplanmıştı; Kızılay'ın kendi meydanı ve
yürüme mesafesindeki yerler veri setinde yoktu.

## Ne eklendi

Yedi nokta. Hepsi Çankaya ilçesinde, Kızılay Meydanı'na 60 m – 2,2 km.

| slug | ad | kategori | Kızılay'a | osm_kimlik |
|---|---|---|---|---|
| `kizilay-meydani` | Kızılay Meydanı | meydan | 60 m | node/9456598160 |
| `guvenpark` | Güvenpark | park | 195 m | relation/11927069 |
| `yuksel-caddesi` | Yüksel Caddesi | cadde | 219 m | way/681260837 |
| `adnan-otuken-il-halk-kutuphanesi` | Adnan Ötüken İl Halk Kütüphanesi | kutuphane | 287 m | node/14399723401 |
| `hitit-gunes-kursu-aniti` | Hitit Güneş Kursu Anıtı | anit | 640 m | node/2726234695 |
| `kocatepe-camii` | Kocatepe Camii | cami | 740 m | relation/6276462 |
| `tunali-hilmi-caddesi` | Tunalı Hilmi Caddesi | cadde | 1031 m | way/16200847 |

Dört yeni kategori değeri: `meydan`, `park`, `cadde`, `kutuphane`.
`nokta.kategori` üzerinde kapalı küme kısıtı yok; uygulama süzgeç çiplerini
veriden üretiyor (`app/lib/servisler/kategori.dart`). `_kategoriIkonu`
eşlemesine dört ikon eklendi (`ana_ekran.dart`).

## Kaynak ve koordinat

Koordinat ve OSM kimliği **uydurulmadı**:

- **Nominatim** (`search`, `format=jsonv2`, `extratags=1`): Kızılay Meydanı
  → `node/9456598160`, `place=square`, 39.9209927, 32.8540176,
  "15 Temmuz Kızılay Millî İrade Meydanı, Kızılay Mahallesi, Çankaya".
- **Overpass** (`around:1500`, `tourism~^(museum|attraction|gallery|artwork|monument)$`
  + `historic` + `amenity=theatre|library`): 27 düğüm, 11'i zaten veri
  setinde, 16 yeni aday.
- **Vikipedi** `action=query&prop=extracts&explaintext`: 11/11 tam metin.

Vikipedi koordinatı ile OSM koordinatı 100 m'den fazla ayrıştığında **OSM
kullanıldı** (meydan ve parkta durum budur). Kaynak metinler
`session-home/kizilay-metin.json` dosyasında duruyor.

## İçerik

`db/icerik_kaynaklar.py` `KURATOR` sözlüğüne yedi kayıt eklendi (40 → 47).
Her kayıt Vikipedi tam metninden türetildi; tarih, sayı ve ölçü
uydurulmadı. Özet 99–127, açıklama 574–1205 karakter. Her noktaya bir
Vikipedi kaynağı yazıldı (`kaynak` 49 → 56).

İçerik **`dogrulama` durumunda** yazıldı, `yayinda` yapılmadı — AI üretimi
metin editör onayı olmadan yayına girmez kuralı gereği.

## Göçler

- `db/kizilay_nokta_ekle.sql` — yedi `INSERT ... ON CONFLICT (slug) DO NOTHING`.
  Geri alma: `db/kizilay_nokta_ekle_geri.sql` (yalnız bu yedi slug'ı siler).
- `db/bolum_aciklama_duzelt.sql` — aşağıdaki hatanın onarımı.
- `db/nokta_json_ekle.py` — yeni betik. `db/nokta_json.py` yalnız JSON'da
  zaten var olan satırları tazeliyor; JSON'da olmayan slug'ı atlıyor. Bu
  betik veritabanında olup JSON'da olmayan noktaları ekler, sürümü artırır.

## Yakalanan hata: `aciklama` bölümleri eziliyordu

`db/icerik_uygula.py` çalıştırıldıktan sonra `test_detay_bolumler` kırıldı:

```
assert birlesim == (govde["aciklama"] or "").strip()
AssertionError: assert 'Ankara Kales...ılarda sürer.' == 'Ankara Kales...kusu görülür.'
```

Sebep: 30 noktanın uzun metni `db/icerik_uzun.py` ile yazılmış ve `bolumler`
alanına bölünmüştü. `icerik_uygula.py` `aciklama = EXCLUDED.aciklama`
dediği için KURATOR'deki kısa metin uzun metnin üzerine yazıldı. Ölçüm:
**30/30 satırda** `aciklama` ile bölümlerin birleşimi uyuşmuyordu
(`ankara-kalesi`: 495 karakter, bölümler 2123).

Üç yerde düzeltildi:

1. `db/bolum_aciklama_duzelt.sql` — `aciklama`yı bölümlerin birleşiminden
   yeniden kurar (`UPDATE 30`). Bölümlere dokunmaz.
2. `db/icerik_uygula.py` — `aciklama = CASE WHEN bolumler dolu THEN
   icerik.aciklama ELSE EXCLUDED.aciklama END`. Betik artık bölümlü satırın
   açıklamasını ezmiyor.
3. `db/icerik_json.py` — bölümü olan noktada `aciklama` bölümlerden kurulur,
   KURATOR metni yalnız bölümü olmayan noktada kullanılır.

Yedek: `session-home/kizilay-aciklama-yedek.json` (30 satır).

## Ölçüm: önce / sonra

`flutter test test/cevremde_dagilim_test.dart` (Kızılay 39.9209927, 32.8540176):

| yarıçap | önce | sonra |
|---|---|---|
| 0,5 km | 1 nokta | **5 nokta** |
| 1 km | 1 nokta | **7 nokta** |
| 3 km | 95 nokta | **102 nokta** |
| 5 km | 106 nokta | **113 nokta** |
| 25 km | 149 nokta | **156 nokta** |
| 100 km | 150 nokta | **157 nokta** |

Kale merkezi değişmedi: 0,5 km 19 · 1 km 53 · 3 km 95 · 5 km 110 · 25 km 156
· 100 km 157.

Kızılay 3 km şeridinin ilk sırası artık **Kızılay Meydanı 0,650** (0 m,
doğrulama 0,5 · içerik 0,0). İçerik puanı sıfır çünkü yeni noktalarda henüz
fotoğraf, ses, dış içerik ve YouTube yok — içerik zenginliği beş sinyalin
toplamı. Bu bilinçli: metin var, medya yok.

## Doğrulama

| kontrol | sonuç |
|---|---|
| `nokta` sayısı | 150 → **157** |
| `icerik` durumu | yayında 30 · doğrulama **17** · taslak 110 |
| `kaynak` | 49 → **56** |
| `noktalar.json` sürüm | 32 → **37**, 157 nokta |
| `/veri-seti` | `surum 493`, 157 nokta |
| `/noktalar/{slug}` yedi yeni nokta | **7/7 HTTP 200**, her biri 1 kaynak |
| `flutter test` | **243/243** |
| `pytest` | **129/129** |
| `flutter analyze` | yeni uyarı yok (tek uyarı `youtube_listesi.dart:31`, eskiden beri var) |

Test güncellemeleri: `cevremde_dagilim_test.dart` (150 → 157, sürüm ≥ 34),
`veri_seti_test.dart` (157 nokta, sürüm 37, Çankaya 96 → 103, yarıçap sayıları,
anlatım 40 → 47, doğrulamada 10 → 17), `nokta_deposu_test.dart` (150 → 157),
`test_api.py` (150 → 157, `test_veri_seti_150_nokta` → `test_veri_seti_157_nokta`).

## Açık kalanlar

- Yedi noktanın **fotoğrafı, sesi, dış içeriği ve YouTube'u yok**. İçerik
  puanı bu yüzden 0. Sıradaki iş: Commons'tan fotoğraf künyesi.
- İçerik `dogrulama` durumunda; **editör onayı** bekliyor.
- `kizilay-meydani` için `osm_kimlik` **`node/9456598160`** yazıldı
  (Nominatim `place=square` döndürdü). Önceki turda "OSM düğümü yok" notu
  Overpass'ın `place=square` aramamasından kaynaklanıyordu; Nominatim
  sorgusu düğümü verdi.
- 56 nokta hâlâ fotoğrafsız; 110 nokta anlatımsız.
