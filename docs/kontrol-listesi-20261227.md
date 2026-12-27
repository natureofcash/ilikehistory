# I Like History — Proje Kontrol Listesi

Tarih: 27.12.2026 · Depo: `natureofcash/ilikehistory` · Son commit: `a75ef47`
Durum: **5 / 43 tamam**

İşaret ölçütü: bir madde ancak **çalıştığı kanıtlanmışsa** işaretlenir. Kod yazıldı ama
cihazda denenmediyse işaretlenmez.

---

## A. Mevcut uygulama — 2/5

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| A1 | Mevcut kod ve dosya yapısını incele | ✅ | `lib/ekranlar`, `lib/servisler`, `lib/modeller`, `lib/bilesenler` okundu |
| A2 | GPS ve arka plan testlerini tamamla | ⬜ | Gerçek cihaz yok; `adb devices` yalnız emülatör gördü |
| A3 | Pil tüketimini ölç | ⬜ | Ölçüm yapılmadı |
| A4 | Bildirim davranışlarını doğrula | ⬜ | Emülatörde tetikleme denenmedi; 24 saat kuralı test edilmedi |
| A5 | Mevcut testleri ve sürümü sabitle | ✅ | `flutter test` 18/18, commit `a75ef47`, APK 0.4.0 |

## B. Veri altyapısı — 2/8

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| B1 | Tarihî nokta veri modelini tasarla | ✅ | `docs/veri-modeli.md` — `nokta` tablosu |
| B2 | Kaynak ve doğrulama tablolarını oluştur | ✅ | `kaynak` tablosu + `icerik.yayin_durumu` (belge düzeyinde) |
| B3 | Tarihî kişi ve ziyaret tablolarını oluştur | ⬜ | Şemada yok |
| B4 | Mimari dönüşüm geçmişini tasarla | ⬜ | Şemada yok |
| B5 | Medya ve lisans kayıtlarını oluştur | ⬜ | `medya.lisans` alanı var; lisans türü kısıtı ve lisans metni yok |
| B6 | PostgreSQL + PostGIS kur | ⬜ | Şema yalnız belge, hiç çalıştırılmadı |
| B7 | Ortak API oluştur | ⬜ | FastAPI iskeleti yok |
| B8 | JSON verilerini kontrollü taşı | ⬜ | 150 nokta hâlâ `assets/data/noktalar.json` içinde |

## C. Yönetim paneli — 0/6

| # | Madde | Durum |
|---|---|---|
| C1 | Tarihî nokta yönetimi | ⬜ |
| C2 | Kaynak doğrulama ekranı | ⬜ |
| C3 | Tarihî kişi yönetimi | ⬜ |
| C4 | Fotoğraf ve medya yükleme | ⬜ |
| C5 | Sesli anlatım yönetimi | ⬜ |
| C6 | Yayın ve arşiv kontrolü | ⬜ |

## D. Kullanıcı deneyimi — 1/6

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| D1 | Sesli anlatım oynatıcı | ⬜ | Detay ekranında satır var, `enabled: false` |
| D2 | Çevrimdışı içerik | ⬜ | Yalnız JSON önbelleği var; ses/fotoğraf indirme yok |
| D3 | Keşif mesafesi ayarı | ✅ | commit `0d04552` — 0,5/1/5/25/100 km kaydırıcı |
| D4 | Kategori filtreleri | ⬜ | Kategori ikonu var, filtre yok |
| D5 | Rota sistemi | ⬜ | Yok |
| D6 | Çoklu dil | ⬜ | Yalnız Türkçe |

## E. Geçmiş ve bugün — 0/6

| # | Madde | Durum |
|---|---|---|
| E1 | Eski fotoğraf arşivi | ⬜ |
| E2 | Kamera açısı ve koordinat eşleştirme | ⬜ |
| E3 | Eski-yeni fotoğraf karşılaştırma | ⬜ |
| E4 | Paylaşım şablonları | ⬜ |
| E5 | Dikey kısa video oluşturma | ⬜ |
| E6 | Sosyal medya paylaşımı | ⬜ |

## F. AR ve yön rehberi — 0/6

| # | Madde | Durum |
|---|---|---|
| F1 | Pusula ve yön testi | ⬜ |
| F2 | Saat yönüyle rehberlik | ⬜ |
| F3 | Kamera üstü tarihî görsel | ⬜ |
| F4 | ARCore / ARKit değerlendirmesi | ⬜ |
| F5 | 3D model altyapısı | ⬜ |
| F6 | İlk tarihî mekân canlandırmaları | ⬜ |

## G. AI ve yayın — 0/6

| # | Madde | Durum |
|---|---|---|
| G1 | Kaynaklı tarih asistanı | ⬜ |
| G2 | AI içerik hazırlama sistemi | ⬜ |
| G3 | Editör onayı | ⬜ |
| G4 | Web sitesi | ⬜ |
| G5 | iOS sürümü | ⬜ |
| G6 | Sosyal medya içerik takvimi | ⬜ |

---

## İçerik üretim hedefleri (Ankara pilotu)

Bunlar mevcut kayıt sayıları değil, ilk içerik üretim hedefleridir.

| İçerik türü | İlk hedef | Bugün | Fark |
|---|---|---|---|
| Doğrulanmış tarihî nokta | 100 | 0 | 100 |
| Sesli anlatım | 50 | 0 | 50 |
| Tarihî kişi kaydı | 30 | 0 | 30 |
| Ziyaret ve olay kaydı | 50 | 0 | 50 |
| Eski-yeni fotoğraf eşleştirmesi | 25 | 0 | 25 |
| Mimari dönüşüm kaydı | 20 | 0 | 20 |
| İlk AR deneyimi | 3-5 | 0 | 3-5 |

**Not:** "Doğrulanmış tarihî nokta" hedefi 0'da, çünkü elimizdeki 150 noktanın hepsi
`kaynak_dogrulanmali` durumunda. OSM varlığı doğrular, tarihî iddiayı doğrulamaz.
100 hedefine ulaşmak için her noktaya iki bağımsız kaynak ve editoryal onay gerekiyor.

## Şehir genişlemesi

Ankara pilotu başarılı olduğunda: **İstanbul, İzmir, Bursa, Konya** ve diğer şehirler.
Şehir başına gereken: sınır kutusu, OSM turu, kaynak kurum listesi, editoryal kapasite.
Kod tarafında şehir eklemek `nokta.sehir` alanına yazmakla sınırlı; asıl iş içerikte.
