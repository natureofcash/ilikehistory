# Veri katmanı inceleme raporu

**Tarih:** 27 Aralık 2026
**Kapsam:** `app/assets/data/noktalar.json` (gömülü veri seti) · `db/sema.sql` +
`db/goc_b3_b4_b5.sql` + `db/goc_c2.sql` (PostGIS şeması) · `server/app/sorgular.py`
ve `semalar.py` (okuma API'si) · `app/lib/modeller/nokta.dart` (istemci modeli)
**Yöntem:** Üç katman canlı olarak karşılaştırıldı. JSON alan envanteri betikle
çıkarıldı, veritabanı sütunları `information_schema`'dan okundu, API yanıtları
gerçek istekle alındı, 150 nokta satır satır JSON ↔ DB karşılaştırıldı.

Bu rapor iş planının 3. maddesidir (`docs/is-plani-sirasi-20261227.md`): eksik
alan listesi ve JSON → SQL geçiş adımları.

---

## 1. Özet

| Katman | Durum |
|---|---|
| PostGIS şeması | 10 tablo, 11 kısıt canlıda sınandı, GIST indeksi `EXPLAIN` ile kanıtlı (11,097 ms) |
| Gömülü JSON | 150 nokta, sürüm 13, 147.562 bayt, 40 noktada içerik, 106 fotoğraf künyesi |
| Okuma API'si | 10 JSON ucu, `pytest` 92/92, sıcak yanıt 8–24 ms |
| İstemci modeli | `Nokta.fromJson` 16 alan okuyor; 7 alan JSON'da hiç yok |

**Ana bulgu:** Üç katman birbirini tam tutmuyor. JSON ile DB arasında **6 alan
farkı**, JSON ile API arasında **7 alan eksiği**, istemcide **1 ölü kod yolu**
(`etkilesim_yari_capi_m`) var. Hiçbiri veri kaybı değil; hepsi geçişte karar
gerektiren tutarsızlık.

---

## 2. Katman katman envanter

### 2.1 Gömülü JSON — `noktalar.json` sürüm 13

Nokta düzeyinde 16 anahtar, 150 noktada da var:

```
id · ad · enlem · boylam · kategori · donem · sehir · ozet · aciklama · dogrulama
```

Kısmen dolu:

| Alan | Dolu | Boş | Not |
|---|---|---|---|
| `ilce` | 135 | 15 | 15 elle eklenen noktada yok |
| `osm` | 135 | 15 | aynı 15 nokta |
| `yayin_durumu` | 40 | 110 | içeriksiz noktada anahtar hiç yazılmıyor |
| `kaynaklar` | 40 | 110 | 49 künye satırı |
| `medya` | 75 | 75 | 106 fotoğraf satırı |

`medya` satırı 9 alan taşıyor: `tur, dosya_yolu, kaynak_url, lisans,
lisans_metni, lisans_surum, lisans_url, sanatci, dogrulama`.
`kaynaklar` satırı 5 alan: `tur, kurum, baslik, yil, url`.

### 2.2 Veritabanı — 10 tablo

| Tablo | Satır | Not |
|---|---|---|
| `nokta` | 150 | `konum` (geography) dolu, `slug` dolu, `aktif=false` yok |
| `icerik` | 150 | 40'ı yazılı: 30 `yayinda`, 10 `dogrulama` |
| `kaynak` | 49 | 35 eski + 14 yeni |
| `medya` | 106 | tümü `foto`, tümü `bekliyor` |
| `kisi` | 1 | `seyyid-battal-gazi`, `taslak` |
| `kisi_nokta` | 0 | — |
| `olay` | 0 | şema hazır |
| `mimari_donusum` | 0 | şema hazır |
| `youtube_ref` | 0 | şema hazır |
| `spatial_ref_sys` | — | PostGIS |

`nokta` sütunları: `id, slug, ad, konum, etkilesim_yari_capi_m,
arac_yari_capi_m, kategori, donem, sehir, ilce, ulke, osm_kimlik, aktif,
olusturma_at, guncelleme_at`.

### 2.3 Okuma API'si — 10 uç

Ölçülen gecikme (3 tur, sıcak):

| Uç | Süre | Boyut |
|---|---|---|
| `/noktalar?limit=500` | 9–13 ms | 47.478 b |
| `/yakin?…&yaricap_m=1000` | 8–24 ms | 17.415 b |
| `/noktalar/ankara-kalesi` | 27 ms (ilk) | 2.825 b |

Soğuk ilk istek 0,9–1,5 sn: bağlantı havuzunun açılışı. Sonraki turlar 10 ms
altına iniyor.

---

## 3. Eksik alan listesi

### 3.1 JSON'da var, API şemasında yok

| Alan | Nerede kullanılıyor | Etki |
|---|---|---|
| `osm` | `nokta_detay.dart` ham OSM kimliğini gösteriyor | API `osm_kimlik` adıyla dönüyor; istemci API'ye geçince alan sessizce `null` olur |

### 3.2 API'de var, JSON nokta düzeyinde yok

| Alan | Kaynağı | Geçişte ne olacak |
|---|---|---|
| `slug` | `nokta.slug` | JSON'a eklenmeli; istemci kimlik olarak `id` (uuid) kullanıyor, API `slug` kullanıyor |
| `mesafe_m` | `yakin()` hesabı | Yalnız `/yakin` yanıtında; JSON'da karşılığı yok, sorun değil |
| `icerik_baslik` | `icerik.baslik` | JSON'da hiç yok |
| `onemli_olaylar` | `icerik.onemli_olaylar` | JSON'da hiç yok; `olay` tablosu da boş |
| `anlatim_suresi_sn` | `icerik.anlatim_suresi_sn` | JSON'da hiç yok |
| `osm_kimlik` | `nokta.osm_kimlik` | JSON'da `osm` adıyla var — ad farkı |
| `youtube_ref` | `youtube_ref` tablosu | JSON'da hiç yok, tablo boş |

### 3.3 DB'de var, hiçbir yerde kullanılmıyor

| Alan | Neden duruyor |
|---|---|
| `nokta.ulke` | Hep `TR`; çok ülke gelene kadar gereksiz |
| `nokta.aktif` | 150/150 `true`; arşiv `icerik.yayin_durumu` ile yapılıyor |
| `nokta.etkilesim_yari_capi_m` / `arac_yari_capi_m` | İstemcide **ölü kod yolu** (bkz. §4.1) |
| `kisi.kaynak_id` | `kaynak.icerik_id` zorunlu olduğu için kişiye künye bağlanamıyor (bkz. §4.2) |

### 3.4 Şemada olup veri olmayan alanlar

`medya.cekim_at`, `medya.cekim_konum`, `medya.kamera_yonu` — E2 (kamera açısı
eşleştirme) için hazır, 106 satırın hepsinde `NULL`.
`icerik.anlatim_suresi_sn` — C5 ekranı yazabiliyor, 40 satırın hiçbirinde dolu değil.

---

## 4. Bulunan tutarsızlıklar

### 4.1 İstemcide ölü kod yolu — `etkilesim_yari_capi_m`

`nokta.dart` bu alanı okuyor ve varsayılan 150/500 m veriyor:

```dart
yuruyusYariCapiM: (j['etkilesim_yari_capi_m'] as num?)?.toInt() ?? 150,
aracYariCapiM:    (j['arac_yari_capi_m'] as num?)?.toInt() ?? 500,
```

Ama `noktalar.json`'da bu anahtar **hiçbir noktada yok** (150/150 eksik).
Yani değer her zaman varsayılan. `NoktaOzet` şeması da bu iki alanı döndürmüyor.
Sonuç: nokta bazında yarıçap ayarı diye bir şey yok, sabit 150/500 m çalışıyor.

**Karar:** Ya JSON'a 150 nokta için yarıçap yazılır, ya da modelden kaldırılıp
sabit kabul edilir. Şimdilik ikinci yol öneriliyor: veri yokken alan taşımak
yanlış güven veriyor.

### 4.2 `kisi.kaynak_id` çıkmaz sokak

`kisi.kaynak_id → kaynak.id` yabancı anahtarı var, ama `kaynak.icerik_id`
`NOT NULL`. Bir kişiye künye bağlamak için önce bir `icerik` satırı açmak
gerekiyor; o da noktaya bağlı. Yani "Seyyid Battal Gazi'nin biyografisinin
kaynağı" bugün modellenemiyor.

**Karar:** `kaynak.icerik_id` `NULL` kabul etmeli + `CHECK (icerik_id IS NOT
NULL OR kisi_id IS NOT NULL)` gibi bir kural, ya da ayrı `kisi_kaynak` tablosu.
C3 ekranı biyografi yazıyor ama künye bağlayamıyor — kabul tablosunda G3 🟡
kalmasının sebeplerinden biri.

### 4.3 `kaynak.dogrulama` şemada var, `sema.sql`'de yok

`kaynak` tablosunun canlı sütunları `dogrulama, dogrulayan, dogrulama_at,
red_gerekcesi` içeriyor; bunlar `db/goc_c2.sql` ile eklendi. `db/sema.sql`
hâlâ eski hâli taşıyor. Sıfırdan kurulum yapan biri `sema.sql` + `goc_c2.sql`
çalıştırmazsa C2 ekranı patlar.

**Karar:** `goc_c2.sql` içeriği `sema.sql`'e katlanmalı ya da `sema.sql`
başına "sonra göçleri sırayla uygula" notu ve bir `db/kur.sh` eklenmeli.

### 4.4 JSON ↔ DB arasında 6 alan farkı

150 satır karşılaştırıldı:

| Nokta | Alan | JSON | DB |
|---|---|---|---|
| Anadolu Medeniyetleri Müzesi | `ilce` | `Altındağ` | `NULL` |
| Anadolu Medeniyetleri Müzesi | `osm` | `way/363095473` | `NULL` |
| Anadolu Medeniyetleri Müzesi | `donem` | `NULL` | `Çok dönemli` |
| Ankara Kalesi | `ilce` | `NULL` | `Altındağ` |
| Ankara Kalesi | `donem` | `Selçuklu/Osmanlı` | `''` |
| 15 Temmuz Anıtı | `ilce` | `Altındağ` | `Çankaya` |

Toplam 6 fark. İkisi gerçek çelişki (`15 Temmuz Anıtı` ilçesi, `Ankara Kalesi`
ilçesi); dördü boş/dolu farkı. `15 Temmuz Anıtı` test fixture'ı olduğu için
C1 testleri ilçeyi null'a düşürmüştü; geri kondu ama JSON ile DB hâlâ ayrı
söylüyor.

**Karar:** Tek doğruluk kaynağı DB olmalı; JSON ondan üretilmeli. Bugün
`icerik_json.py` ve `medya_json.py` yalnız içerik ve medyayı yazıyor, nokta
kimlik alanlarını (`ilce`, `osm`, `donem`) yazmıyor.

### 4.5 `sanatci` alanı iki yerde, şemada yok

`noktalar.json` medya satırında `sanatci` var (106/106), `medya` tablosunda
yok — orada `yukleyen` sütunu var ve `medya_json.py` `"sanatci":
s["yukleyen"]` diye eşliyor. Ad farkı geçişte karışıklık çıkarır.

**Karar:** JSON'da `sanatci` kalsın (istemci okuyor), eşleme belgede yazılsın:
`sanatci ↔ medya.yukleyen`.

### 4.6 `kisi` sayacı 1, `kisi_nokta` 0

Tek kişi (`seyyid-battal-gazi`) hiçbir noktaya bağlı değil, `taslak` durumda.
`/kisiler` ucu 1 kayıt döndürüyor ama `/noktalar/{slug}/kisiler` her noktada
boş liste veriyor. C3 ekranı çalışıyor, veri yok.

---

## 5. JSON → SQL geçiş adımları

Geçiş "uygulamayı API'ye çevir" işidir (iş planı 7. madde). Sıra:

1. **Şemayı kapat.** `goc_c2.sql` içeriğini `sema.sql`'e katla; `kaynak.icerik_id`
   nullability kararını (§4.2) uygula. Sıfırdan kurulum tek dosyayla çalışsın.
2. **Nokta kimlik alanlarını JSON'a DB'den yaz.** `db/nokta_json.py` yaz:
   `ilce, osm_kimlik→osm, donem, slug` alanlarını `nokta` tablosundan okuyup
   `noktalar.json`'a yazsın. §4.4'teki 6 fark böylece kapanır.
3. **`slug` alanını JSON'a ekle.** İstemci bugün `id` (uuid) ile çalışıyor;
   API `slug` döndürüyor. İkisi de taşınsın, geçiş sırasında eşleme gerekmesin.
4. **`NoktaDeposu.yukle()` gövdesini değiştir.** `rootBundle` yerine
   `http.get('$taban/noktalar?limit=500')`. Önbellek anahtarı (`noktalar_v1`,
   `noktalar_surum_v1`) korunur; sürüm yerine `ETag` ya da yanıtın `surum`
   alanı kullanılır. `http` paketi `pubspec.yaml`'a eklenmeli (bugün yok).
5. **Çevrimdışı yolu koru.** Ağ yoksa gömülü JSON'a düş. Bugünkü davranış bu;
   API eklendiğinde de kalmalı, yoksa uçakta uygulama boş açılır.
6. **`osm` → `osm_kimlik` adını hizala.** İstemcide tek alan okunsun; iki ad
   taşımak §3.1'deki sessiz `null` hatasını doğurur.
7. **`etkilesim_yari_capi_m` kararını uygula** (§4.1): ya veri yaz, ya alanı
   modelden kaldır.
8. **Testleri API'ye çevir.** `veri_seti_test.dart` gömülü JSON'u okuyor;
   `nokta_deposu_test.dart` eklenip `yukle()` sahte HTTP yanıtıyla sınanmalı.
9. **Ölç.** Geçiş sonrası `/yakin` soğuk 1,5 sn'yi geçmemeli; sıcak 25 ms
   altında kalmalı (bugünkü ölçüm: 8–24 ms).

---

## 6. Yapılmayanlar

- Gerçek cihazda ölçüm yok; bütün sayılar bu makinede, emülatör kapalıyken
  alındı.
- `kisi`, `olay`, `mimari_donusum`, `youtube_ref` tabloları boş olduğu için
  bu dört tablonun okuma yolu yalnız birim testiyle sınanmış durumda.
- KVMGM envanteri (`kvmgm.ktb.gov.tr`) zaman aşımına düştüğü için dış kaynak
  künyelerinin kurum tarafı doğrulanamadı.
