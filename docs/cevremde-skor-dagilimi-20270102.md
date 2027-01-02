# "Çevremde" skor dağılımı — 150 gerçek nokta (2 Ocak 2027)

`app/test/cevremde_dagilim_test.dart` gömülü JSON'u (`assets/data/noktalar.json`,
sürüm 32, 150 nokta) doğrudan okur ve `cevremdeSirala` fonksiyonunu gerçek
veriyle çalıştırır. Ölçüm Kale merkezinden (39.9417, 32.8644) yapıldı.

## Yarıçapa göre dağılım

| Yarıçap | Nokta | En yüksek | En düşük | Ortalama |
|---|---|---|---|---|
| 0,5 km | 19/150 | 1,000 | 0,047 | 0,398 |
| 1 km | 53/150 | 1,000 | 0,087 | 0,418 |
| 3 km | 89/150 | 1,000 | 0,050 | 0,495 |
| 5 km | 103/150 | 1,000 | 0,047 | 0,525 |
| 25 km | 149/150 | 1,000 | 0,081 | 0,557 |
| 100 km | 150/150 | 1,000 | 0,429 | 0,625 |

Sayılar `docs/konum-ve-yaricap-20270102.md`'teki mesafe dağılımıyla tutarlı
(500 m → 19, 1 km → 53, 5 km → 103, 25 km → 149, 100 km → 150).

## Şeritte görünen ilk sekiz (3 km, limit 8)

| Skor | Mesafe | Nokta | Doğrulama | İçerik |
|---|---|---|---|---|
| 1,000 | 0 m | Ankara Kalesi | 1,0 | 1,0 |
| 0,921 | 474 m | Anadolu Medeniyetleri Müzesi | 1,0 | 1,0 |
| 0,904 | 337 m | Ankara Roma Tiyatrosu | 1,0 | 0,8 |
| 0,902 | 107 m | Akkale | 1,0 | 0,6 |
| 0,900 | 600 m | Augustus Tapınağı | 1,0 | 1,0 |
| 0,852 | — | (ilk sekizin sonu) | — | — |

İlk sekizin skor aralığı **0,852–1,000**, ortalaması **0,903**. Yani şerit
gerçekten "hem yakın hem dolu" noktaları gösteriyor.

## Doğrulama dağılımı (150 nokta)

| Durum | Adet | Puan |
|---|---|---|
| Doğrulanmış (`yayinda`, `editor`) | **30** | 1,00 |
| İnceleniyor (`onay_bekliyor`) | **10** | 0,50 |
| Doğrulanmamış (`kaynak_dogrulanmali`) | **110** | 0,15 |

Bu, veritabanındaki içerik durumuyla birebir aynı: `yayinda 30 / dogrulama 10 /
taslak 110`.

## İçerik puanı dağılımı

| | Adet |
|---|---|
| İçerik puanı **0** (hiçbir sinyal yok) | **51** |
| İçerik puanı **tam 1,0** (beş sinyal birden) | **4** |

Yani 150 noktanın **51'i** fotoğrafsız, anlatımsız, dış içeriksiz ve videosuz.
Bu noktalar şeritte yalnız mesafeyle öne çıkabiliyor; doğrulama puanları da
0,15 olduğu için üst sıralara çıkamıyorlar. Skorun üç bileşeni bu boşluğu
doğru şekilde cezalandırıyor.

## Skorun sınırları

- **Mesafe ağırlığı 0,50 baskın**: 3 km'de en yakın nokta (0 m) 1,000 alırken
  600 m'deki dolu nokta 0,900 alıyor. Bu kasıtlı: kullanıcı yürüyerek
  gideceği yeri arıyor.
- **Doğrulanmamış 0,15 taban**: 110 nokta hiçbir zaman 0'a düşmüyor ama
  1,0'a da çıkamıyor. Rivayet noktalar keşifte kalıyor, başa geçemiyor.
- **İçerik 0,20**: dolu bir nokta en fazla 0,20 kazanıyor; tek başına
  mesafeyi yenmiyor. Zengin uzak nokta boş yakın noktayı ancak mesafe farkı
  küçükse geçiyor (test: 1200 m dolu > 200 m boş).

## Doğrulanan davranışlar

Test 6 madde, hepsi geçti:

1. Gömülü JSON 150 nokta, sürüm ≥ 32
2. 3 km'de skorlar azalan sırada
3. Her yarıçapta skor 0–1 arası ve mesafe menzili aşmıyor
4. Şerit limiti 8'i aşmıyor
5. Doğrulama dağılımı toplamı 150
6. İçerik puanı gerçek veride 0–1 arası

`flutter test` → **241/241** (235 + 6).
`flutter analyze` → yeni uyarı yok.

## Açık kalan

- Ölçüm Kale merkezinden yapıldı; başka bir merkez (Kızılay, Hamamönü) farklı
  sıra verebilir. Test tek merkezli.
- `guncelleme_at` sütunu olmadığı için "güncellik" ölçülmedi.
- Ekran görüntüsü alınmadı.
