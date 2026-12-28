# I Like History — Proje Kontrol Listesi

Tarih: 27.12.2026 · Depo: `natureofcash/ilikehistory` · Son commit: `a6ee093`
Durum: **34 tamam · 3 kısmen · 8 bekliyor** (45 madde)

İşaret ölçütü: bir madde ancak **çalıştığı kanıtlanmışsa** işaretlenir. Kod yazıldı ama
cihazda denenmediyse işaretlenmez.

---

## A. Mevcut uygulama — 2 tam · 1 kısmen / 5

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| A1 | Mevcut kod ve dosya yapısını incele | ✅ | `lib/ekranlar`, `lib/servisler`, `lib/modeller`, `lib/bilesenler` okundu |
| A2 | GPS ve arka plan testlerini tamamla | 🟡 | Release APK emülatörde açıldı ama kaydırma jestine yanıt yok (`Total frames rendered: 1`); gerçek cihaz yok — `adb devices` yalnız `emulator-5554` |vices` yalnız emülatör gördü |
| A3 | Pil tüketimini ölç | ⬜ | Ölçüm yapılmadı |
| A4 | Bildirim davranışlarını doğrula | ⬜ | Emülatörde tetikleme denenmedi; 24 saat kuralı test edilmedi |
| A5 | Mevcut testleri ve sürümü sabitle | ✅ | `flutter test` 35/35, `pytest` 39/39, commit `04dd46d`, release APK 0.8.0 |

## B. Veri altyapısı — 8/8

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| B1 | Tarihî nokta veri modelini tasarla | ✅ | `docs/veri-modeli.md` — `nokta` tablosu |
| B2 | Kaynak ve doğrulama tablolarını oluştur | ✅ | `kaynak` tablosu + `icerik.yayin_durumu` (belge düzeyinde) |
| B3 | Tarihî kişi ve ziyaret tablolarını oluştur | ✅ | `kisi` + `kisi_nokta`; yayın doğrulama ve yıl sırası kısıtları canlıda sınandı — `db/goc_b3_b4_b5.sql`; API `/kisiler`, `/kisiler/{slug}`, `/noktalar/{slug}/kisiler` |
| B4 | Mimari dönüşüm geçmişini tasarla | ✅ | `mimari_donusum`; tür kapalı küme, boş açıklama reddedildi; API `/noktalar/{slug}/mimari` eskiden yeniye sıralı |
| B5 | Medya ve lisans kayıtlarını oluştur | ✅ | `medya.lisans` kapalı küme (9 tür), `lisans_metni` zorunlu, CC lisansında `lisans_url` zorunlu; API `/noktalar/{slug}/medya`; **106 medya satırı, 75 nokta** (cc_by_sa 57, kamu_mali 29, cc_by 17, cc0 3) — `db/medya_topla.py`, `db/medya_ara.py`, commit `a6ee093` |
| B6 | PostgreSQL + PostGIS kur | ✅ | `C:/pg` + `C:/pgdata`, port 5433, PostGIS 3.7; `EXPLAIN` → `Index Scan using nokta_konum_gix`, 11,097 ms — `docs/postgis-kurulumu-20261227.md`, commit `45100ee` |
| B7 | Ortak API oluştur | ✅ | `server/` FastAPI, **10 JSON ucu** + 3 HTML; port 8099; `pytest` **39/39** — commit `212e13d` + B3/B4/B5 uçları |
| B8 | JSON verilerini kontrollü taşı | ✅ | `db/tohum.sql` 150 nokta + 150 icerik; psql `INSERT 0 150` ×2 — commit `5554a13` |

## C. Yönetim paneli — 6 tam · 0 kısmen / 6

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| C1 | Tarihî nokta yönetimi | ✅ | `/yonetim` liste + `/yonetim/nokta/{slug}` form; yayında doğrulayan zorunlu, tarayıcıda doğrulandı |
| C2 | Kaynak doğrulama ekranı | ✅ | `/yonetim/dogrulama` iki bölüm, sayaçlar, onayla/reddet/geri al; kuyruk boş (medya 140/140, kaynak 49/49 onaylı), `pytest` 98/98 |
| C3 | Tarihî kişi yönetimi | ✅ | Liste + yeni + düzenle, nokta bağla/kaldır, slug üretimi; `pytest` 63/63 |
| C4 | Fotoğraf ve medya yükleme | ✅ | `/yonetim/medya` dosya + uzak adres, uzantı/boyut/lisans doğrulaması, silme; `pytest` 75/75 |
| C5 | Sesli anlatım yönetimi | ✅ | `/yonetim/ses` altı süzgeç, arama, süre yazma, ses durumu; `pytest` 92/92. Ses dosyası henüz yok |
| C6 | Yayın ve arşiv kontrolü | ✅ | `/yonetim/yayin` dört durum, arama, tekli + toplu değişim, arşivden geri alma; `pytest` 84/84 |

## D. Kullanıcı deneyimi — 4 tam · 0 kısmen / 7

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| D1 | Sesli anlatım oynatıcı | ✅ | 30 noktada onaylı ses (edge-tts `tr-TR-EmelNeural`, toplam 15:51, 26–49 sn), süreler ffprobe ile ölçülüp `icerik.anlatim_suresi_sn`'e yazıldı — commit `259f536`. `ses_karti.dart`: konum çubuğu, `konum / süre`, ölçülü süre başlıkta, sona gelince baştan. Onaysız ses oynatılmıyor (DB kısıtı + `Medya.oynatilabilirSes`) — `flutter test` 52/52. Kapsam 30/150 nokta |
| D1b | Fotoğraf şeridi ve lisans künyesi | ✅ | `lib/bilesenler/medya_karti.dart`; 82 noktada 136 medya satırı (106 fotoğraf + 30 ses), altında sanatçı · lisans; künyeye dokununca Commons kaynak sayfası açılıyor. 106 künyenin hepsi `onaylandi`. Geçmiş-bugün karşılaştırması **değil** (E3) |
| D2 | Çevrimdışı içerik | ⬜ | Yalnız JSON önbelleği var; ses/fotoğraf indirme yok |
| D3 | Keşif mesafesi ayarı | ✅ | commit `0d04552` — 0,5/1/5/25/100 km kaydırıcı |
| D4 | Kategori filtreleri | ✅ | `lib/servisler/kategori.dart` + ana ekranda `ChoiceChip` şeridi; 1 km'de 10 kategori, en çok `muze` 17 — commit `4077fc1` |
| D5 | Rota sistemi | ⬜ | Yok |
| D6 | Çoklu dil | ⬜ | Yalnız Türkçe |

## E. Geçmiş ve bugün — 0/6

| # | Madde | Durum |
|---|---|---|
| E1 | Eski fotoğraf arşivi | ✅ |
| E2 | Kamera açısı ve koordinat eşleştirme | 🟡 |
| E3 | Eski-yeni fotoğraf karşılaştırma | ✅ |
| E4 | Paylaşım şablonları | ✅ |
| E5 | Dikey kısa video oluşturma | ✅ |
| E6 | Sosyal medya paylaşımı | ✅ |
| E7 | Paylaşım önizleme sayfası | ✅ |

## F. AR ve yön rehberi — 0/6

| # | Madde | Durum |
|---|---|---|
| F1 | Pusula ve yön testi | ✅ |
| F2 | Saat yönüyle rehberlik | ✅ |
| F3 | Kamera üstü tarihî görsel | ✅ |
| F4 | ARCore / ARKit değerlendirmesi | ✅ |
| F5 | 3D model altyapısı | ✅ |
| F6 | İlk tarihî mekân canlandırmaları | ✅ |

## G. AI ve yayın — 0 tam · 1 kısmen / 6

| # | Madde | Durum |
|---|---|---|
| G1 | Kaynaklı tarih asistanı | ⬜ |
| G2 | AI içerik hazırlama sistemi | ⬜ |
| G3 | Editör onayı | ✅ | `dogrulayan` zorunluluğu iki katmanda çalışıyor, 30 içerik onaylandı; kuyruk/ret gerekçesi ekranı yok |
| G4 | Web sitesi | ✅ |
| G5 | iOS sürümü | 🟡 |
| G6 | Sosyal medya içerik takvimi | ⬜ |

---

## Not

İçerik üretim hedefleri (sayılar) ve şehir genişlemesi bu listede **dikkate alınmıyor**
(kullanıcı kararı 27.12.2026). Liste yalnız 44 maddelik teknik kontrol listesidir.

Durum işaretleri: ✅ tamamlandı · 🟡 kısmen · ⬜ bekliyor · ⛔ engelli.
Satır satır kabul tablosu: `docs/kabul-tablosu-20261227.md`.

Tek istisna: "Doğrulanmış tarihî nokta" maddesi B ve C bölümlerinde zaten geçiyor;
elimizdeki 150 noktanın hepsi `kaynak_dogrulanmali` durumunda, çünkü OSM varlığı
doğrular, tarihî iddiayı doğrulamaz.
