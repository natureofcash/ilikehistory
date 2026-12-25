# I Like History — Proje Kartı

> Sürüm: 25 Aralık 2026 · Durum: planlama · Kaynak: `G:/ilikehistory.rtf`

## 1. Fikir

İnsanlar tarihin içinden geçer ama hikâyesini bilmez. Bir binanın önünden geçeriz,
bir meydanda yürürüz, bir köprüden geçeriz; yüzlerce yıllık bir olayın yaşandığı
noktada olduğumuzu fark etmeyiz.

I Like History bunu değiştirir: telefon konumu izlenir, kullanıcı tarihî bir noktaya
yaklaşınca bildirim gelir, kullanıcı isterse o yerin hikâyesi sesli anlatımla başlar;
fotoğraf, belge, video ve canlandırmalarla sürer.

**Slogan:** Geçtiğin her yerin bir hikâyesi var.

## 2. Üç kullanım modu

| Mod | Tetikleme mesafesi | Davranış |
|---|---|---|
| **Yürüyüş** | 100–200 m | Bildirim + sesli anlatım + görsel inceleme; çevredeki diğer noktalar keşfedilir |
| **Araç** | 300–700 m | Sesli bildirim ve sesli anlatım öncelikli; ekran etkileşimi minimumda |
| **Serbest keşif** | — | Rota yok; yakındaki yerler listelenir, kullanıcı hikâyeyi kendi seçer |

Mesafeler sabit değil: yapının büyüklüğü, şehir dokusu, GPS doğruluğu ve kullanıcının
hızına göre ayarlanır. Sistem hız ve hareket yönünü değerlendirerek "geçip gidilen"
nokta ile "gerçekten ziyaret edilebilir" noktayı ayırt eder.

## 3. Teknik mimari

```
Flutter (Android + iOS)
  ├── konum servisi (arka plan), geofence, bildirim
  ├── ses oynatıcı, foto/video, çevrimdışı paket
  └── cihaz üzerinde mesafe değerlendirme (gizlilik)
        │ HTTPS
        ▼
FastAPI (Python)
  ├── nokta / içerik / medya API
  ├── çok dilli içerik
  └── yönetim paneli (nokta ekle, koordinat, ses yükle, mesafe ayarı)
        │
        ▼
PostgreSQL + PostGIS  ·  Redis (önbellek)  ·  nesne depolama + CDN
```

Harita: Google Maps, Mapbox veya OpenStreetMap (karar bekliyor).

## 4. MVP kapsamı (Aşama 1)

- Android + iOS uygulaması
- GPS konum algılama, yakındaki noktaları bulma
- Yaklaşınca bildirim
- Kullanıcı onayıyla sesli anlatım
- Fotoğraf + metin gösterimi
- Yönetim paneli
- **Tek şehir (Ankara)** için içerik veritabanı

Aşama 2: video anlatım, çoklu dil, çevrimdışı, favoriler, araç/yürüyüş modları,
yapay zekâ soru-cevap.
Aşama 3: AR, 3D canlandırma, kişiselleştirilmiş anlatım, ilgi alanına göre keşif,
rota ve gezi önerileri.

## 5. Gelir modeli (aday başlıklar)

Ücretsiz temel kullanım · premium sesli/görsel içerik · şehir bazlı tarih paketleri ·
müze ve kültür kurumlarıyla iş birliği · belediye ve turizm kuruluşlarına kurumsal
lisans · profesyonel tarih ve kültür turları · çok dilli uluslararası içerik paketleri.

> Tutar yok. Fiyat, ölçüm yapılmadan yazılmaz.

## 6. Hedef kitle

Şehir gezginleri · yerli ve yabancı turistler · tarih meraklıları · öğrenciler ve
eğitim kurumları · aileler · araçla seyahat edenler · kültür ve tarih turizmi
kuruluşları · belediyeler ve müzeler.

## 7. Gizlilik ve güvenlik kuralları

- Konum izni açık onayla alınır; arka plan takibi açıkça anlatılır.
- Kullanıcı takibi istediği an durdurabilir.
- Gereksiz konum geçmişi tutulmaz; değerlendirme mümkün olduğunca cihazda yapılır.
- Araç modunda ekrana bakmayı teşvik eden etkileşimden kaçınılır.
- Android/iOS arka plan konum ve pil tasarrufu kısıtları tasarımda gözetilir.

## 8. İçerik kuralı

Yapay zekâ ile üretilen tarihî anlatımlar **doğrulanmadan yayımlanmaz**. Tarihî
gerçekler ile tahminler ayrı işaretlenir. Kaynağı gösterilemeyen bilgi içeriğe girmez.

## 9. Riskler

| Risk | Etki | Karşılık |
|---|---|---|
| İçerik doğrulama yükü | Yavaş büyüme | Tek şehirde derinleş; uzman/editoryal denetim |
| Arka plan konum kısıtları (iOS/Android) | Bildirim gecikir veya gelmez | Geofence + significant-change API; pil ölçümü |
| Pil tüketimi | Kullanıcı siler | Cihazda filtreleme, düşük frekanslı kontrol |
| Konum gizliliği algısı | Kurulum düşer | Açık izin akışı, cihazda işleme, geçmiş tutmama |
| Harita/ses lisans bedelleri | Maliyet | Açık kaynak harita, TTS ile başla |
| Tek şehirde kalma | Ölçeklenememe | Şehir paketi şablonu, yerel iş birliği |

## 9b. Anlatım (yazılı + sesli)

Ayrıntı: `docs/anlatim-uretim-plani.md`.

- **Tek kaynak metin**: yazılı ve sesli anlatım aynı metinden üretilir; ses
  metinden bağımsız düzenlenmez.
- Yazılı alanlar `icerik` tablosunda: `ozet` (90–140 karakter, bildirim metni),
  `aciklama` (300–400 kelime), `onemli_olaylar` (3–6 madde).
- Süre ↔ kelime ilişkisi tahmindir (dakikada ~130–150 kelime); pilot
  seslendirmede gerçek süre ölçülüp tabloya yazılır.
- Ses: pilot **TTS**, en çok dinlenen 5 nokta profesyonel seslendirme. Biçim Opus
  (ana) + AAC (yedek), mono, 48 kHz, 32–48 kbps.
- Metin onaylanmadan ses üretilmez; yazar ≠ onaylayan.

## 10. Kararlar

**Verilen kararlar (25.12.2026)**

- **İlk şehir: Ankara.** Pilot bölge Kale – Ulus – Hamamönü aksı.
- **Pilot 15 nokta**, içerik **yalnız Türkçe** (İngilizce Aşama 2'de).
- **Anıtkabir pilotta yok**; ikinci dalga.
- Ayrıntı: `docs/icerik-plani.md`.

**Açık kararlar**

1. Flutter mı React Native mi?
2. Harita sağlayıcısı: Google Maps / Mapbox / OpenStreetMap?
3. Alan adı ve marka tescil durumu?
4. Ses: profesyonel seslendirme mi, TTS mi, ikisi birden mi?
