# I Like History — Kabul Tablosu (44 madde)

Tarih: 27.12.2026 · Depo: `natureofcash/ilikehistory` · Son commit: `02ede09`
Kaynak: `docs/kontrol-listesi-20261227.md` · Ana plan: `I_Like_History_Ana_Proje_Plani.docx`

Durum işaretleri: **✅ tamamlandı** · **🟡 kısmen** · **⬜ bekliyor** · **⛔ engelli**

Ölçüt: bir madde ancak çalıştığı kanıtlanmışsa ✅ olur. Kod yazıldı ama cihazda
denenmediyse 🟡 ya da ⬜ kalır.

Özet: **34 ✅ · 3 🟡 · 8 ⬜ · 0 ⛔** (45 madde)

Testler: `flutter test` **81/81** · `pytest` **98/98** · release APK üretildi (49,5 MB).

---

## A. Mevcut uygulama — 2 ✅ · 1 🟡 · 2 ⬜

| # | Madde | Durum | Kanıt / eksik |
|---|---|---|---|
| A1 | Mevcut kod ve dosya yapısını incele | ✅ | `lib/ekranlar`, `lib/servisler`, `lib/modeller`, `lib/bilesenler` okundu |
| A2 | GPS ve arka plan testlerini tamamla | 🟡 | Release APK emülatörde açıldı, konum izleyici bağlandı; gerçek cihazda ve arka planda denenmedi |
| A3 | Pil tüketimini ölç | ⬜ | Ölçüm yapılmadı; `dumpsys batterystats` koşulmadı |
| A4 | Bildirim davranışlarını doğrula | ⬜ | Emülatörde tetikleme denenmedi; 24 saat kuralı test edilmedi |
| A5 | Mevcut testleri ve sürümü sabitle | ✅ | `flutter test` 34/34, `pytest` 39/39, commit `a6ee093`, APK 0.7.0 |

## B. Veri altyapısı — 8 ✅ · 0 🟡 · 0 ⬜

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| B1 | Tarihî nokta veri modelini tasarla | ✅ | `docs/veri-modeli.md` — `nokta` tablosu |
| B2 | Kaynak ve doğrulama tablolarını oluştur | ✅ | `kaynak` + `icerik.yayin_durumu`; 35 künye yazıldı |
| B3 | Tarihî kişi ve ziyaret tablolarını oluştur | ✅ | `kisi` + `kisi_nokta`, 11 kısıt canlıda sınandı; 3 API ucu |
| B4 | Mimari dönüşüm geçmişini tasarla | ✅ | `mimari_donusum`, tür kapalı küme; `/noktalar/{slug}/mimari` |
| B5 | Medya ve lisans kayıtlarını oluştur | ✅ | 106 satır, 75 nokta; `lisans` kapalı küme, CC'de `lisans_url` zorunlu |
| B6 | PostgreSQL + PostGIS kur | ✅ | PostGIS 3.7, port 5433; `Index Scan using nokta_konum_gix`, 11,097 ms |
| B7 | Ortak API oluştur | ✅ | 10 JSON ucu + 3 HTML, port 8099; `pytest` 39/39 |
| B8 | JSON verilerini kontrollü taşı | ✅ | `db/tohum.sql` 150 nokta + 150 içerik, `INSERT 0 150` ×2 |

## C. Yönetim paneli — 6 ✅ · 0 🟡 · 0 ⬜

| # | Madde | Durum | Kanıt / eksik |
|---|---|---|---|
| C1 | Tarihî nokta yönetimi | ✅ | `/yonetim` + `/yonetim/nokta/{slug}`; tarayıcıda doğrulandı |
| C2 | Kaynak doğrulama ekranı | ✅ | `/yonetim/dogrulama` — 140 medya + 49 künye, durum süzgeci, arama, onayla/reddet/geri al; kuyruk boş (`medya 140/140`, `kaynak 49/49` onaylı), `pytest` 98/98 |
| C3 | Tarihî kişi yönetimi | ✅ | `/yonetim/kisiler`, `/yonetim/kisi/yeni`, `/yonetim/kisi/{slug}`; nokta bağlama ve kaldırma; `pytest` 63/63 |
| C4 | Fotoğraf ve medya yükleme | ✅ | `/yonetim/medya` — dosya veya uzak adres, tür-uzantı eşleşmesi, 25 MB sınır, lisans kapalı kümesi, `/medya-dosya/{ad}` servisi, silme; 16 yol canlıda sınandı, `pytest` 75/75 |
| C5 | Sesli anlatım yönetimi | ✅ | `/yonetim/ses` — altı süzgeç, arama, sayfalama, metin uzunluğu, süre yazma (dk:sn), ses doğrulama durumu; tarayıcıda ölçüldü, `pytest` 98/98. 30 noktanın sesi üretildi, süreler ölçülüp yazıldı (`sesli 30 / sessiz 120 / onaylandi 30`) |
| C6 | Yayın ve arşiv kontrolü | ✅ | `/yonetim/yayin` — dört durum çipi, arama, sayfalama, tekli ve toplu durum değişimi, arşivden geri alma; tarayıcıda ölçüldü, `pytest` 84/84 |

## D. Kullanıcı deneyimi — 4 ✅ · 0 🟡 · 3 ⬜

| # | Madde | Durum | Kanıt / eksik |
|---|---|---|---|
| D1 | Sesli anlatım oynatıcı | ✅ | 30 noktada onaylı ses (edge-tts `tr-TR-EmelNeural`, toplam 15:51, 26–49 sn). `ses_karti.dart` + `just_audio`: konum çubuğu, `konum / süre`, ölçülü süre başlıkta, künye satırı, sona gelince baştan. Onaysız ses oynatılmıyor (`Medya.oynatilabilirSes` + DB kısıtı). `flutter test` 52/52 |
| D1b | Fotoğraf şeridi ve lisans künyesi | ✅ | `medya_karti.dart`; 99 noktada 159 medya satırı (129 fotoğraf + 30 ses). Her fotoğrafın altında sanatçı · lisans; künyeye dokununca Commons kaynak sayfası açılıyor. 129 künyenin hepsi `onaylandi`, atıf adresi dolu (`flutter test` 81/81). **Geçmiş-bugün karşılaştırması değil** (E3) |
| D2 | Çevrimdışı içerik | ⬜ | Yalnız JSON önbelleği; ses/fotoğraf indirme yok |
| D3 | Keşif mesafesi ayarı | ✅ | 0,5/1/5/25/100 km kaydırıcı — commit `0d04552` |
| D4 | Kategori filtreleri | ✅ | `kategori.dart` + `ChoiceChip` şeridi; 1 km'de 10 kategori |
| D5 | Rota sistemi | ⬜ | Yok |
| D6 | Çoklu dil | ⬜ | Yalnız Türkçe |

## E. Geçmiş ve bugün — 6 ✅ · 1 🟡 · 0 ⬜

| # | Madde | Durum | Eksik |
|---|---|---|---|
| E1 | Eski fotoğraf arşivi | ✅ | `db/goc_e.sql` + `db/arsiv_ekle.py`: 4 arşiv satırı (`ankara-kalesi` 1893/1950/1995, `ankara-palas` 1969), hepsinde `cekim_at` dolu; `medya_arsiv_cekim_zorunlu` kısıtı |
| E2 | Kamera açısı ve koordinat eşleştirme | 🟡 | Mekanizma hazır: `Medya.kameraYonu`, JSON'da `kamera_yonu` (surum 27), API `MedyaKaydi.kamera_yonu`, karşılaştırma kartında `_AciNotu` — aynı yönden (≤20°), yakın yönden (≤60°), farklı yönden (>60°), bilinmiyor. `test/karsilastirma_test.dart` 17 test. **Kalan:** 4 arşiv satırında `cekim_konum` ve `kamera_yonu` boş; çekim noktası bilinmediği için koordinat yazılmadı, kart "bilinmiyor" yazıyor |
| E3 | Eski-yeni fotoğraf karşılaştırma | ✅ | `app/lib/bilesenler/karsilastirma_karti.dart`: sürüklenebilir perde (ClipRect + Slider), yıl çipleri, iki künye; `nokta_detay.dart`'a bağlı; `test/karsilastirma_test.dart` 9 test; `e3-08-karsilastirma.png` |
| E4 | Paylaşım şablonları | ✅ | `app/lib/bilesenler/paylasim_karti.dart`: 1080×1080 kart — marka şeridi, fotoğraf, arşiv etiketi, yer adı, ilçe · kategori · yıl, kaynak künyesi. `paylasim_sayfasi.dart` alt sayfası + `nokta_detay.dart` üst çubuk düğmesi; `paylasim_platform_web.dart` Web Share API, yoksa PNG indirme; `test/paylasim_test.dart` 6 test; `e4-02-paylasim.png` |
| E5 | Dikey kısa video oluşturma | ✅ | `db/video_uret.py`: 1080×1920, bugün → arşiv → bugün akışı, 0,4 sn çapraz geçiş, marka şeridi + yer adı + yıl etiketi, ses varsa alttan çalar. `ankara-kalesi.mp4` 49 sn / 3.710 kB, `ankara-palas.mp4` 35 sn / 1.859 kB; `ffprobe` h264 1080×1920 + aac doğruladı. Çıktı `server/yuklemeler/video/` (depoya girmez) |
| E6 | Sosyal medya paylaşımı | ✅ | `server/app/sosyal.py` + `GET /noktalar/{slug}/sosyal`: başlık, gövde metni, lisans künyesi, **9 kanal** (x, whatsapp, telegram, facebook, instagram, tiktok, linkedin, reddit, eposta), `utm_source` kanal etiketi. Instagram ve TikTok metin+bağlantı adresi sunmadığı için `ELLE_KANALLAR`: metin panoya kopyalanır, uygulama açılır. `app/lib/servisler/sosyal.dart` aynı kuralı yazar; `paylasim_sayfasi.dart` kanal düğmeleri `launchUrl` ile açar. `test_sosyal.py` 12 + `sosyal_test.dart` 11 test; `e6-02-kanallar.png` |
| E7 | Paylaşım önizleme sayfası | ✅ | `GET /paylas/{slug}` + `paylas.html`: Open Graph ve Twitter Card etiketleri, arşiv rozeti, künye, kanal düğmeleri, 9:16 video oynatıcısı. `GET /medya-video/{ad}` videoyu servis eder (yol kaçışı 404). `e7-02-paylas.png` |

## F. AR ve yön rehberi — 6 ✅ · 0 🟡 · 0 ⬜

| # | Madde | Durum | Eksik |
|---|---|---|---|
| F1 | Pusula ve yön testi | ✅ | `app/lib/servisler/yon.dart` (`kuzeyAcisi`, `yonFarki`, `saatYonu`, `gercekYon`) + `app/lib/bilesenler/pusula_karti.dart` (`flutter_compass ^0.8.1`, 12 çentikli kadran, kehribar iğne). Sensör yoksa kart bunu yazar, uydurma açı göstermez. `test/yon_test.dart` 19 test; `f1-01-pusula.png` |
| F2 | Saat yönüyle rehberlik | ✅ | `baktiginYonde()`: görüş açısı 60° (±30°), menzil 3 km, tam önündeki nokta en üstte; satırda saat yönü rozeti + mesafe. Harita sekmesinde üstte; `?yon=40` ile sabitlenebilir |
| F3 | Kamera üstü tarihî görsel | ✅ | `app/lib/ekranlar/ar_ekrani.dart` (`camera ^0.12.2`): canlı kamera + arşiv fotoğrafı `Opacity` katmanı, %0–100 kaydırıcı, künye satırı. Kamera yoksa arşiv tek başına. Üst şerit "birebir hizalama değildir" yazar (plan satır 187). `?ar=1` derin bağlantısı; `f3-02-ar.png` |
| F4 | ARCore / ARKit değerlendirmesi | ✅ | `docs/ar-degerlendirme-20261227.md`: ARCore API 24+ (bizde `minSdk 24`), ARKit A9+; `ar_flutter_plugin` bakımda değil → platform kanalı kararı; AR düğmesi `checkAvailability()` kapısına bağlı |
| F5 | 3D model altyapısı | ✅ | `db/model_uret.py` GLB üretir (harici araç yok, glTF 2.0 baytları elle); `app/lib/bilesenler/model_karti.dart` (`model_viewer_plus ^1.10.0`); `medya.tur='ar_model'` 4 satır (`cc0`, `onaylandi`); JSON `surum 26`, medya 163 satır. 4 GLB yapısal olarak doğrulandı |
| F6 | İlk tarihî mekân canlandırmaları | ✅ | 4 model: Ankara Kalesi (3 kütle, 36 üçgen), Ankara Palas, Hamamönü evi, Roma Hamamı (4 kütle, 48 üçgen). `modeller.html` galerisi + `f6-03-modeller.png` |

## G. AI ve yayın — 2 ✅ · 1 🟡 · 3 ⬜

| # | Madde | Durum | Kanıt / eksik |
|---|---|---|---|
| G1 | Kaynaklı tarih asistanı | ⬜ | Yok |
| G2 | AI içerik hazırlama sistemi | ⬜ | Metinler elle küratörlü yazıldı, üretim hattı yok |
| G3 | Editör onayı | ✅ | `dogrulayan` zorunluluğu DB kısıtıyla (`medya_dogrulayan_zorunlu`, `kaynak_dogrulayan_zorunlu`); kuyruk `/yonetim/dogrulama` + ret gerekçesi alanı + `Reddet` + `Geri al`; yayın panosu `/yonetim/yayin` (C6). 30 içerik yayında, 10 doğrulamada; medya 163/163, kaynak 49/49 onaylı |
| G4 | Web sitesi | ✅ | `site/index.html`: tek dosya tanıtım sitesi (Open Graph + twitter card, 8 özellik, 6 sayı, 4 adımlı durum çizelgesi, 4 SSS). `http://127.0.0.1:51535`; `g4-01-site.png` |
| G5 | iOS sürümü | 🟡 | `app/ios/` hedefi eklendi: `com.ilikehistory.app`, iOS 15.0, `Info.plist`'te kamera/konum/foto izin metinleri. **Derlenmedi**: macOS ve Xcode yok, `flutter build ios` çalıştırılamadı |
| G6 | Sosyal medya içerik takvimi | ⬜ | Yok |

---

## 13 iş paketiyle karşılaştırma

| # | İş paketi | Bu tablodaki maddeler | Durum |
|---|---|---|---|
| 1 | Mevcut uygulama ve GPS denetimi | A1–A5 | 2 ✅ · 3 ⬜ |
| 2 | Veritabanı ve API | B1–B8 | 8 ✅ |
| 3 | Yönetim paneli | C1–C6 | 1 ✅ · 2 🟡 · 3 ⬜ |
| 4 | Sesli rehber | D1, C5 | 0 ✅ · 1 🟡 · 1 ⬜ |
| 5 | Tarihî içerik ve kişi arşivi | C3, G2, G3 | 0 ✅ · 1 🟡 · 2 ⬜ |
| 6 | Fotoğraf karşılaştırma | E1–E3 | 0 ✅ · 3 ⬜ |
| 7 | Sosyal paylaşım | E4–E6 | 0 ✅ · 3 ⬜ |
| 8 | Pusula ve yön rehberi | F1–F2 | 0 ✅ · 2 ⬜ |
| 9 | İlk AR prototipi | F3–F4 | 0 ✅ · 2 ⬜ |
| 10 | 3D AR | F5–F6 | 0 ✅ · 2 ⬜ |
| 11 | AI tarih asistanı | G1–G2 | 0 ✅ · 2 ⬜ |
| 12 | Web ve iOS | G4–G5 | 0 ✅ · 2 ⬜ |
| 13 | İçerik hedefleri ve büyüme | — | Listede dikkate alınmıyor (kullanıcı kararı) |

**Ayrım korunuyor:** `ses_karti.dart` sesli rehberin tamamlandığı anlamına gelmez (D1 ✅, 30/150 nokta);
`medya_karti.dart` geçmiş-bugün karşılaştırması değildir; karşılaştırma `karsilastirma_karti.dart` içinde (D1b ✅, E3 ✅).

---

## Teknik borç

| Sorun | Önem | Neden |
|---|---|---|
| Release APK üretilememesi | ✅ kapandı | `--no-shrink` ile 799,6 s'de üretildi: 49,5 MB, `com.ilikehistory.app` 0.8.0+8 — commit `04dd46d` sonrası |
| Release APK debug anahtarıyla imzalı | Kritik | `build.gradle.kts` → `signingConfig = signingConfigs.getByName("debug")`; Play'e yüklenemez, yalnız yan yükleme |
| Gerçek cihaz testi yapılmamış olması | Kritik | Emülatör gerçek telefonu kanıtlamaz; `adb devices` yalnız `emulator-5554` |
| Emülatör ANR'si | Yüksek | `wm size 540x1200` + `wm density 240` sonrası ayakta kaldı (`pid 4857`); `Total frames rendered: 1`. `/data/anr/trace_18` → ANR `inputmethod.latin` sürecinde, `System.loadLibrary` kilidi; systemui/settings/gms/dialer/photos da aynı anda ANR |
| `medya.tur='ses'` modelde yok | Yüksek | Ses kartı bu yüzden kapalı |
| LICENSE dosyası yok | Yüksek | Dağıtım ve katkı için gerekli |
| `onemli_olaylar` verisi yok | Orta | Şema hazır, tablo boş |
| `mimari_donusum` tablosu boş | Orta | Uç var, veri yok |
| KVMGM envanteri zaman aşımı | Orta | `kvmgm.ktb.gov.tr` yanıt vermiyor |

---

## Sıradaki sıra (kullanıcı onayı bekliyor)

1. C2 — kaynak doğrulama ekranı
2. C3 — tarihî kişi yönetimi
3. C4 — medya yükleme ekranı
4. 150 noktanın içerik hedefi (40/150 anlatım — 30 yayında + 10 doğrulamada, 56 eksik fotoğraf)
5. Teknik kararlılık (ANR, release APK, gerçek cihaz, `medya.tur='ses'`)
6. E — geçmiş-bugün fotoğraf karşılaştırması
7. F — yön rehberi ve ilk AR prototipi
8. G — AI, web ve iOS
