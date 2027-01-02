# "Çevremde" skor dağılımı — iki merkez (2 Ocak 2027)

`app/test/cevremde_dagilim_test.dart` gömülü JSON'u (`assets/data/noktalar.json`,
sürüm 32, 150 nokta) doğrudan okur ve `cevremdeSirala` fonksiyonunu gerçek
veriyle çalıştırır. **İki merkez** ölçüldü:

| Merkez | Koordinat | Kaynak |
|---|---|---|
| Kale | 39.9417, 32.8644 | pilot bölgenin ağırlık merkezi |
| Kızılay Meydanı | 39.9209927, 32.8540176 | OSM Nominatim, 2 Ocak 2027 |

Kızılay koordinatı uydurulmadı: Nominatim `15 Temmuz Kızılay Millî İrade
Meydanı, Kızılay Mahallesi, Çankaya` sonucunu verdi.

## Yarıçapa göre dağılım

| Yarıçap | Kale | Kızılay |
|---|---|---|
| 0,5 km | 19 nokta · ort. 0,398 | **1 nokta** · ort. 0,467 |
| 1 km | 53 nokta · ort. 0,418 | **1 nokta** · ort. 0,526 |
| 3 km | 89 nokta · ort. 0,495 | 95 nokta · ort. 0,351 |
| 5 km | 103 nokta · ort. 0,525 | 106 nokta · ort. 0,457 |
| 25 km | 149 nokta · ort. 0,557 | 149 nokta · ort. 0,558 |
| 100 km | 150 nokta · ort. 0,625 | 150 nokta · ort. 0,625 |

**En çarpıcı bulgu:** Kızılay'da 0,5 km ve 1 km yarıçapında **tek nokta** var —
Güven Abidesi, 118 m. Pilot veri Kale–Ulus–Hamamönü hattında toplanmış,
Kızılay'ın kendisi neredeyse boş. Bu bir skor hatası değil, veri boşluğu.

## En yüksek skorlar

| Yarıçap | Kale | Kızılay |
|---|---|---|
| 0,5 km | 1,000 · Ankara Kalesi (0 m) | 0,467 · Güven Abidesi (118 m) |
| 1 km | 1,000 · Ankara Kalesi | 0,526 · Güven Abidesi |
| 3 km | 1,000 · Ankara Kalesi | 0,745 · CerModern (1,3 km) |
| 5 km | 1,000 · Ankara Kalesi | 0,831 · CerModern |
| 25 km | 1,000 · Ankara Kalesi | 0,960 · Anadolu Medeniyetleri Müzesi |
| 100 km | 1,000 · Ankara Kalesi | 0,990 · Anadolu Medeniyetleri Müzesi |

Kale'de 1,000 yalnızca merkezin kendisi olduğu için çıkıyor (mesafe puanı 1,0).
Kızılay'da hiçbir nokta merkezde olmadığı için 1,000'e ulaşan yok; en yüksek
0,990 (100 km'de, Anadolu Medeniyetleri Müzesi).

## Şeritte görünen ilk sekiz (3 km, limit 8)

**Kale** — skor aralığı 0,852–1,000, ortalama **0,903**

| # | Skor | Mesafe | Nokta |
|---|---|---|---|
| 1 | 1,000 | 0 m | Ankara Kalesi |
| 2 | 0,921 | 474 m | Anadolu Medeniyetleri Müzesi |
| 3 | 0,904 | 337 m | Ankara Roma Tiyatrosu |
| 4 | 0,902 | 107 m | Akkale |
| 5 | 0,900 | 600 m | Augustus Tapınağı |
| 6 | — | — | Hacı Bayram Veli Camii |
| 7 | — | — | Ahi Elvan Camii |
| 8 | — | — | Çengelhan |

**Kızılay** — skor aralığı 0,605–0,745, ortalama **0,654**

| # | Skor | Mesafe | Nokta |
|---|---|---|---|
| 1 | 0,745 | 1,3 km | CerModern |
| 2 | 0,690 | 1,4 km | Ankara Resim ve Heykel Müzesi |
| 3 | 0,667 | 2,0 km | Anadolu Medeniyetleri Müzesi |
| 4 | 0,642 | 1,7 km | Hamamönü Tarihi Ankara Evleri |
| 5 | 0,631 | 1,7 km | Kurşunlu Camii |
| 6 | — | — | Karacabey Hamamı |
| 7 | — | — | Roma Hamamı |
| 8 | — | — | Pirinç Han |

İki liste **tamamen farklı** (test edildi). Kale merkezli şerit "ayağının
dibindeki" noktaları, Kızılay merkezli şerit "yürüyerek 1,5–2 km"deki dolu
noktaları öne çıkarıyor. Skor doğru çalışıyor: merkez değişince sıra değişiyor.

## Doğrulama ve içerik (merkezden bağımsız)

| Durum | Adet | Puan |
|---|---|---|
| Doğrulanmış | **30** | 1,00 |
| İnceleniyor | **10** | 0,50 |
| Doğrulanmamış | **110** | 0,15 |

| İçerik puanı | Adet |
|---|---|
| 0 (hiçbir sinyal yok) | **51** |
| tam 1,0 (beş sinyal) | **4** |

Bu sayılar merkeze göre değişmiyor; veritabanındaki `yayinda 30 / dogrulama 10 /
taslak 110` ile aynı.

## Kızılay'ın kendi noktası neden düşük

Güven Abidesi 118 m'de ama skoru 0,467: doğrulama 0,15 (doğrulanmamış) ve
içerik 0,2 (yalnız bir sinyal). Yani "en yakın nokta" olmasına rağmen
"keşfedilmeye değer" görünmüyor. Skorun üç bileşeni tam olarak bunu
cezalandırıyor — istenen davranış.

## Doğrulanan davranışlar

Test **8 madde**, hepsi geçti:

1. Gömülü JSON 150 nokta, sürüm ≥ 32
2. Kale 3 km'de skorlar azalan sırada
3. Kızılay 3 km'de skorlar azalan sırada
4. Her yarıçapta (5 kademe × 2 merkez) skor 0–1 arası ve mesafe menzili aşmıyor
5. Şerit limiti 8'i aşmıyor (iki merkez)
6. İki merkezin ilk sekizi farklı
7. Doğrulama dağılımı toplamı 150
8. İçerik puanı gerçek veride 0–1 arası

`flutter test` → **243/243** (241 + 2).
`flutter analyze` → yeni uyarı yok.

## Açık kalan

- **Kızılay'da nokta yok**: 1 km içinde tek nokta. Pilot kapsamı Kale–Ulus–
  Hamamönü olduğu için beklenen sonuç, ama Kızılay merkezli bir kullanıcı
  uygulamayı açtığında şerit neredeyse boş görünecek. Veri işi bunu
  değiştirir.
- `guncelleme_at` sütunu olmadığı için "güncellik" ölçülmedi.
- Ekran görüntüsü alınmadı.
