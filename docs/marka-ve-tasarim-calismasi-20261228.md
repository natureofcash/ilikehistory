# Marka, tasarım referansları ve kapsam kararı — çalışma belgesi

**Tarih:** 28 Aralık 2026 · **Durum:** Kullanıcının değerlendirmesi; üzerinde konuşulacak
**Kaynak:** Kullanıcının 28.12.2026 tarihli mesajı + eklediği `I Like History – iskelet tasarım.html`
**Not:** Bu belge bir karar kaydı değil, tartışma zeminidir. Hiçbir madde uygulanmadı.

---

## 1. Marka adı

İki seçenek öne çıkıyor:

1. **I Like History** — mevcut marka korunur. Tarihî kimliği doğrudan anlatır, eğitim
   ve kültür tarafını kaybetmez, otel/restoran/rota/turizm özellikleri eklendiğinde
   marka altında yeni bölümler açılabilir, mevcut geliştirme ve marka birikimi
   çöpe gitmez.
2. **History & Beyond** — en güçlü yeni aday. Tarihle sınırlı kalmaz; turizm, keşif,
   mimari, kültür, AR ve seyahati kapsar; uluslararası marka hissi verir. Ancak uzun
   ve genel bir ifade.

**Kullanıcının önerisi:** Şimdilik adı değiştirmemek. Gerekçe: uygulamanın farkı otel
bulmak ya da restoran önermek değil, insanlara bulundukları yerin geçmişini göstermek.
Yeni marka arayışı kapanmaz; History & Beyond çizgisinde daha kısa, özgün, akılda
kalıcı isimler üretmek daha mantıklı.

**Uyarı:** Bu araştırma isimlerin internet üzerindeki mevcut kullanımlarını gösterir;
alan adı müsaitliği veya marka tescil uygunluğu anlamına gelmez. Alan adları Namecheap
üzerinden, marka tescili resmî veri tabanı taramasıyla kontrol edilir.

---

## 2. İskelet tasarımı için platformlar

| # | Platform | Ne için |
|---|---|---|
| 1 | **Mobbin** | Gerçek uygulamaların ekranları: harita, keşif, profil, arama, alt menü. İlk bakılacak yer |
| 2 | **Dribbble** | Görsel tasarım: renk, kartlar, ikonlar, fotoğraf kullanımı |
| 3 | **Behance** | Bütün uygulama tasarımları ve tasarım süreçleri |
| 4 | **Figma Community** | Düzenlenebilir şablonlar; Flutter'a uyarlamak için uygun |
| 5 | **Page Flows** | Ekranlar arası akış |

**Önerilen aramalar:** Travel discovery app UI · Tourism guide app UI · History museum
app UI · Map based travel app · Travel itinerary app · AR travel app UI · Editorial
mobile app design.

**Yaklaşım:** Tek bir uygulamayı kopyalamak değil; turizm uygulamasının görsel
zenginliği + harita uygulamasının kullanım kolaylığı + dijital derginin hikâye anlatımı
+ eğitim uygulamasının bilgi düzeni.

---

## 3. Altı Behance referansı ve katkıları

| Tasarım | Alınabilecek özellik | I Like History'deki karşılığı |
|---|---|---|
| Outbound | Onboarding, kullanıcı kazanımı, kişisel hedefler | İlk kullanım ve gezi tercihleri |
| Roamly | Gezi planlama, AI, rota, seyahat günlüğü | Gezi Planım |
| Pinch Oman | Harita merkezli keşif | Yakınımdaki tarihî yerler |
| Virasa Heritage | Kültürel miras, kısa tarih anlatıları, AR, sesli rehber | Projenin ana kimliği |
| Sorrel | Editoryal düzen, tipografi, görsel anlatım | Tarihî hikâye detayları |
| Goodworld | AI destekli seyahat deneyimi | Akıllı gezi asistanı |

**Seçim:** Pinch Oman (harita/keşif) + Virasa Heritage (ürün deneyimi) + Sorrel
(görsel dil) esas; Roamly ikincil; Outbound ve Goodworld yardımcı.

**Not:** Behance sayfalarının tamamı oturumda görüntülenemedi; görsel ayrıntılar
incelenmiş gibi sunulmadı. Virasa'nın özellikleri proje açıklamasından doğrulandı.

---

## 4. Önerilen ekran yapısı

| # | Ekran | İçerik |
|---|---|---|
| 01 | Ana sayfa — Keşfet | Büyük tarihî görseller, yakındaki yerler, kategoriler, keşif önerileri |
| 02 | Harita — Yakınımda | Haritada tarihî yapılar, müzeler, restoranlar ve hizmetler |
| 03 | Tarihî içerik — Bir yerin hikâyesi | Tarihçe, önemli kişiler, mimari dönüşüm, fotoğraflar, sesli anlatım |
| 04 | Gezi planı — Gezi Planım | Rotalar, ziyaret sırası, süreler, yol üzerindeki hizmetler |

**Tasarım kararı:** Alternatif 2'nin orman yeşili, kehribar ve fildişi renkleri korunur;
ekranlar klasik turizm uygulaması gibi yapılmaz.

---

## 5. Kapsam ve faz sırası

| Faz | İçerik | Neden |
|---|---|---|
| 1. Yayınlanabilir çekirdek | Kaynak doğrulama, anlatım ve fotoğraf eksiği, teknik borç (ANR, APK, gerçek cihaz testi, lisans) | İçerik eksik ve teknik borç açıkken yeni özellik riski büyütür |
| 2. İmza özellik | Geçmiş–bugün, minimal tarihî kişi ve olay haritası | Rakiplerden ayıran şey bu; otel ve restoran değil |
| 3. Yardımcı hizmetler | "Yakınımda" hafif sürüm, sesli rehber, gezi defteri | Tarih kimliği oturduktan sonra |
| 4. Genişleme | AR prototipi, gezi asistanı, iOS ve web | Doğrulanmış veri tabanı hazır olunca |

**Karar:** Yeni "H" modülü dondurulur, Faz 3'e alınır.

---

## 6. "Yakınımda" ve Google Places

**İlk sürüm önerisi:** Google Places API yerine "Yakındaki restoranlar" düğmesi Google
Maps'i konuma göre açsın (Maps URL bağlantısı). Maliyet ve kural yükü sıfır.

**Places API'ye geçilirse doğrulanan kurallar:**

| Kural | Anlamı |
|---|---|
| Saklama yasağı | Yalnızca place ID süresiz saklanabilir; enlem/boylam en fazla 30 gün. Puan, değerlendirme sayısı, ad gibi içerik kendi veritabanına kopyalanamaz |
| Atıf zorunlu | Google Maps logosu ya da atfı görünmeli, silinmemeli |
| Gizlilik ve kullanım şartları | Herkese açık kullanım şartı ve gizlilik politikası olmalı, Google'ınkileri kapsamalı |
| "Google içeriğinden içerik üretme" yasağı | Google puanından türetilmiş skor gri alan; hukukçuya ya da Google şartlarına danışılmalı |

**Ücretlendirme doğrulanmadı:** Puan ve değerlendirme sayısı alanlarının hangi fiyat
kademesine girdiği güncel fiyat listesinden kontrol edilmeli.

---

## 7. Özellik testi: "tarihi daha iyi mi anlatıyor?"

| Özellik | Karar | Neden |
|---|---|---|
| Geçmiş–bugün, olay ve kişi haritası, sesli rehber, gezi defteri | Yap | Tarih kimliğini derinleştirir |
| Gezi asistanı (yapay zekâ) | Yap, ama yalnızca kendi doğrulanmış veritabanından yanıtlasın | Dışarıdan tarih uydurursa güveni yıkar; kaynak doğrulama işine bağlı |
| Otel, restoran, kafe | Hafif sürüm, Maps bağlantısıyla | Ayırt edici değil, üçüncü taraf verisine bağımlı |
| Tuvalet, eczane, ATM, şarj, otopark, Wi-Fi | Ertele | Veri doğruluğu garanti edilemezse ("kapalı çıktı") güveni zedeler |
| Erişilebilir gezi modu | Yalnızca verin doğruysa | Yanlış rampa bilgisi tehlikeli; "doğrulanmadı" etiketi şart |

---

## 8. İsim ve alan adı için yapılacaklar

- `.com.tr` ve `.app` müsaitliğini resmî kayıt sorgusundan kontrol et.
- TÜRKPATENT'te marka taraması yap.
- Mağaza adı çakışmasına bak.
- `ilikehistory.com` kayıtlı ve satışta görünüyor; peşinden pahalıya koşma.
- Bu maddeler doğrulanmadı.

---

## 9. Tasarım referansları hakkında uyarı

Behance ve Dribbble genelde konsept görselleridir; çalışan, test edilmiş akışlar
değildir. Mobbin ve Page Flows gerçek yayında olan uygulamaları gösterir. Her ekran
için tek bir referans seç, kopyalama. Renk için kontrastı düzeltilmiş palet kullanılır.

---

## 10. Eklenen iskelet dosyası

`C:/Users/Kıvanç/Downloads/I Like History – iskelet tasarım.html` — dört telefon ekranı:
Keşfet, Harita, Hikâye detayı, Gezi planım.

| Ekran | Alınan rol | İçinde ne var |
|---|---|---|
| Keşfet | Roamly + Goodworld keşif ana sayfası | Arama, "Yakınında" fotoğraflı kart, Geçmiş–bugün kaydırıcısı, kategori çipleri |
| Harita | Pinch Oman harita merkezli keşif | Harita, filtre çipleri, seçili noktanın alt kartı, "Google Maps'te aç" bağlantısı |
| Hikâye detayı | Sorrel editoryal düzen + Virasa miras/sesli anlatım | Fotoğraf, Bugün/Geçmiş geçişi, serif başlık, sesli anlatım, kaynak künyesi |
| Gezi planım | Roamly rota ekranı | Zaman çizelgesi, duraklar, yol üzerinde kafe ve tuvalet bağlantısı |

**Kararlar:** Palet kontrastı düzeltilmiş palet; kehribar yalnızca dolgu, bağlantılar
yosun yeşili. Alt menü: Keşfet, Harita, Planım, Profil — Hikâyeler Keşfet'in altında.
Geçmiş–bugün hem ana sayfada hem hikâye detayında.

**Dikkat:** Rota ve süreler örnek. Anıtkabir bilgisi (Rasattepe, 1944–1953) kendi
bilgisinden yazıldı; kaynak künyesindeki `[KAYNAK ADI]` ve `[LİSANS]` yer tutucu.
Fotoğraf alanları boş yer tutucu. Bu bir iskelet, tıklanabilir prototip değil.

---

## 11. Açık soru

Hangi ekran derinleştirilecek: Geçmiş–bugün karşılaştırma ekranı mı, gece modu mu?
