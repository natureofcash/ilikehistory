# Bölümlü anlatım — 1 Ocak 2027

Anlatımın tek uzun metin yerine başlıklı dört bölüme ayrılması, her bölümün
kendi ses dosyasıyla üretilmesi ve uygulamada bölüm bölüm çalınması.

Bu belge yapılanı ve ölçüleni yazar; karar gerekçeleri `docs/anlatim-uretim-plani.md`
ve proje karar notlarındadır.

## 1. Neden bölümlü

Tek parça ses 26–49 saniyeydi (ortalama 34 sn) ve 2–3 dakikalık anlatım hedefinin
altında kalıyordu. Uzun metni tek dosyaya sıkıştırmak yerine metin dört başlığa
bölündü: ziyaretçi hem nerede olduğunu görür hem de bir bölümü atlayabilir.

Kural korunur: **tek kaynak metin**. `icerik.aciklama` tam metindir,
`icerik.bolumler` onun dilimlerini taşır; ikisinin birleşimi birebir eşittir
(`db/icerik_uzun.py` bunu yazarken doğrular).

## 2. Şema

`db/goc_bolumler.sql` (+ geri alma `db/goc_bolumler_geri.sql`):

| Nesne | Tanım |
|---|---|
| `icerik.bolumler` | `jsonb`, `[{"baslik","metin"}, …]` |
| `medya.bolum_sira` | `integer`, 0 tabanlı |
| `medya.bolum_baslik` | `text` |
| `medya.sure_sn` | `integer`, 1–3600 |

Kısıtlar: `icerik_bolumler_bicim` (IMMUTABLE `icerik_bolumler_gecerli(jsonb)`
fonksiyonu), `medya_bolum_sira_aralik`, `medya_bolum_baslik_zorunlu`,
`medya_sure_sn_aralik`; tekil indeks
`medya_ses_bolum_tekil (nokta_id, bolum_sira) WHERE tur='ses' AND bolum_sira IS NOT NULL`.

`CHECK` içinde alt sorgu kullanılamadığı için (`ERROR: cannot use subquery in
check constraint`) doğrulama fonksiyona taşındı. Göç iki kez `ON_ERROR_STOP=1`
ile uygulandı, **8/8 kısıt canlı sınandı** (4 ret, 1 geçerli, 2 ret,
1 `duplicate key value violates unique constraint "medya_ses_bolum_tekil"`).

## 3. Metin

`db/icerik_uzun_veri.py` (15 nokta) + `db/icerik_uzun_veri2.py` (15 nokta),
`db/icerik_uzun.py` ile uygulanır. Her nokta dört bölüm:
`giriş / tarih / bugün / gezme notu` deseni.

- 170–284 kelime, 1298–2120 karakter
- tahmini 128,5–209,9 sn, ortalama 153,0 sn (hedef 120–180 sn)
- `yayin_durumu` değişmedi: `yayinda 30 / dogrulama 10 / taslak 110`

## 4. Ses üretimi

`db/ses_uret.py --bolumlu`, `edge-tts` (`tr-TR-EmelNeural`), dosya adı
`ses-{slug}-b{sira+1}-{uuid8}.mp3`, çıktı `server/yuklemeler/`.

Üretim üç turda tamamlandı; ikinci ve üçüncü tur yalnız eksik bölümü yazdı
(`--yenile` verilmedikçe var olan bölüm sırası atlanır):

| Tur | Sonuç |
|---|---|
| 1 | 22/30 nokta, 89 bölüm, 48:06 |
| 2 | 7/7 nokta, 28 bölüm, 13:49 |
| 3 | 1/1 nokta, 3 bölüm, 1:33 |

`speech.platform.bing.com` DNS'i arasıra düştü (`getaddrinfo failed`); kalan
noktalar sonraki turda üretildi. Son durum:

- **120 bölüm sesi, 30 nokta**, toplam **3808 sn (63:28)**
- bölüm süresi **25–45 sn**
- `anlatim_suresi_sn` = bölüm süreleri toplamı; **30/30 uyuşuyor**, fark yok
- eski tek parça 30 ses satırı **1 Ocak 2027'de silindi** (kullanıcı kararı);
  döküm `session-home/tek-parca-ses-yedek.json`, geri alma
  `session-home/tek-parca-ses-geri.sql`

## 5. Onay kapısı

`db/ses_uret.py` satırı bilerek `bekliyor` yazar. Üretim bitince
`db/bolum_ses_onayla.sql` çalıştırıldı: `UPDATE 120`, hepsi
`dogrulama='onaylandi'`, `dogrulayan='kivanc'`. Geri alma:
`session-home/bolum-ses-geri-al.sql` (yalnız `dogrulayan='kivanc'` satırlarını
`bekliyor`a döndürür).

## 6. API

`server/app/sorgular.py`:

- `detay()` medya sorgusu `bolum_sira, bolum_baslik, sure_sn` taşır,
  `ORDER BY tur, bolum_sira NULLS FIRST, olusturma_at`
- `detay()` `nokta["bolumler"]` alanını `icerik.bolumler`den okur
- `toplu_noktalar()` aynı üç alanı ve bölüm listesini tek sorguda taşır

`server/app/semalar.py`: `BolumKaydi(baslik, metin)`, `NoktaDetay.bolumler`,
`MedyaKaydi.bolum_sira / bolum_baslik / sure_sn`.

Canlı ölçüm: `GET /noktalar/ankara-kalesi` → `bolumler` 4, `medya` içinde 5 ses
(4 bölüm + 1 tek parça), `anlatim_suresi_sn` 165.
`GET /veri-seti` → `surum 509`, 150 nokta, `ankara-kalesi` 4 bölüm / 4 bölüm sesi.

## 7. JSON veri seti

- `db/nokta_json.py` artık `bolumler` alanını da yazar; `aciklama` burada
  yazılmaz (`db/icerik_json.py`'nin işi) ve yer tutucu
  `[Anlatım henüz yazılmadı …]` değeri JSON'dan temizlenir
- `db/medya_json.py` `bolum_sira / bolum_baslik / sure_sn` alanlarını taşır
- `surum` 29 → **32** (medya satırı 283 → 253; tek parça ses silindi)

## 8. Uygulama

- `lib/modeller/nokta.dart`: `Bolum` sınıfı, `Nokta.bolumler`, `sesBolumleri`
  (onaylı + sıralı), `bolumluSes` (≥2 bölüm), `sesParcalari` (bölümler ya da tek
  ses), `Medya.bolumSira / bolumBaslik / sureSn`
- `lib/bilesenler/bolum_listesi.dart`: `BolumListesi` — numaralı satırlar,
  etkin satırda `graphic_eq`, süre `m:ss`, sesi olmayan bölümde "ses yok" ve
  dokunmaya kapalı; tek bölümde çizilmez
- `lib/bilesenler/ses_karti.dart`: tek `AudioPlayer`, parça listesi,
  `processingState == completed` olunca sonraki bölüme geçiş, bölüm seçimi,
  konum çubuğu, "Sesli anlatım · 4 bölüm" başlığı

`ConcatenatingAudioSource` yerine elle ilerletme seçildi: tek oynatıcı, tek
`setUrl`, test edilebilir akış.

## 9. Testler

- `app/test/bolum_test.dart` — **10 test**: başlık sırası, "ses yok", süre
  biçimi, dokunma geri çağrısı, kapalı satır, tek bölümde gizleme,
  `Nokta.sesParcalari` sırası, tek parça ses, onaysız bölümün listeye girmemesi
- `app/test/veri_seti_test.dart` — "bölümlü anlatım 30 noktada dört bölüm":
  120 bölüm, 120 bölüm sesi, süre toplamı `anlatim_suresi_sn`'ye eşit
- `server/tests/test_api.py` — **5 yeni test**: `test_detay_bolumler`,
  `test_detay_bolum_sesleri`, `test_detay_bolum_suresi_toplami`,
  `test_bolumsuz_nokta`, `test_veri_seti_bolumler`

Sonuç: `flutter test` **144/144**, `pytest` **127/127**, `flutter analyze` 0 hata.

Yan düzeltmeler:

- `test_ses_suzgecleri` sabit sayılara bağlıydı (120 bölüm sesi `bekliyor`
  olarak girince kırıldı); sayaçlar artık veritabanından okunuyor
- `_paylasim_medyasi` arşiv fotoğrafını `cekim_at`a göre en eski seçiyor;
  `olusturma_at` eşit olduğu için sıra belirsizdi (1893 yerine 1995 geliyordu)

## 10. Açık kalan

- 110 nokta hâlâ anlatımsız, dolayısıyla bölümsüz
- Bölüm sesleri `server/yuklemeler/` altında ve `.gitignore`'da; depoda yok
- Uygulamada bölüm listesi yalnız ≥2 bölümde çizilir; tek bölümlü nokta için
  ayrı görünüm yok
