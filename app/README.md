# I Like History — Android uygulaması

Flutter tabanlı Android uygulaması. Pilot: **Ankara, 15 nokta, yalnız Türkçe.**

## Durum

Kod yazıldı, **derlenmedi**. Bu makinede Flutter SDK ve Android SDK kurulu değil
(`flutter`, `dart`, `adb`, `sdkmanager` PATH'te yok; `ANDROID_HOME` boş). Bu yüzden
`flutter analyze`, `flutter test` ve APK derlemesi çalıştırılmadı.

Derlemek için gerekenler:

1. Flutter SDK 3.22+ (stable)
2. Android SDK + platform-tools (`adb`)
3. JDK 17 (makinede şu an JDK 8 var — Flutter/Gradle 17 ister)
4. Bir Android cihaz veya emülatör

## Yapı

```
app/
├── lib/
│   ├── main.dart                    uygulama girişi
│   ├── tema.dart                    renkler + MvKart bileşeni
│   ├── modeller/nokta.dart          Nokta modeli (sunucu JSON'u ile aynı alanlar)
│   ├── servisler/
│   │   ├── mesafe.dart              Haversine + mod tahmini (yürüyüş/araç)
│   │   ├── nokta_deposu.dart        JSON okuma, önbellek, yakındakiler, tetikleme
│   │   ├── bildirim.dart            yerel bildirim kanalı (yaklaşma uyarısı)
│   │   └── konum_izleyici.dart      izin akışı, konum akışı, 24 saat tekrar kapısı
│   └── ekranlar/
│       ├── ana_ekran.dart           3 sekme: Yakınımda · Harita · Hakkında
│       ├── harita_ekrani.dart       OpenStreetMap (API anahtarı gerekmez)
│       └── nokta_detay.dart         nokta detayı + doğrulama rozeti
├── assets/data/noktalar.json        pilot 15 nokta (koordinatlar yaklaşık)
├── test/mesafe_test.dart            10 birim testi
└── android/app/src/main/AndroidManifest.xml   konum + bildirim izinleri
```

## Ekranlar

| Sekme | Ne yapar |
|---|---|
| **Yakınımda** | Konuma göre sıralı nokta listesi, mesafe, doğrulama rozeti |
| **Harita** | OpenStreetMap üzerinde 15 işaretçi, dokununca alt sayfa |
| **Hakkında** | Pilot kapsamı, gizlilik özeti |

Nokta detayında içerik yoksa **"Kaynak doğrulanmalı"** kutusu çıkar; uydurma tarihî
metin gösterilmez. Bu, `docs/icerik-plani.md` §6 kuralının kod karşılığıdır.

## Nokta verisi

`assets/data/noktalar.json` içindeki 15 nokta `docs/icerik-plani.md` §3 listesiyle
birebir aynı. Koordinatlar **yaklaşıktır** ve her satırda `"dogrulama":
"kaynak_dogrulanmali"` işareti vardır. `ozet` ve `aciklama` alanları `null`: içerik
doğrulanmadan uygulama metin göstermez.

## Sunucu bağlanınca

`servisler/nokta_deposu.dart` içindeki `yukle()` gövdesi HTTP çağrısına çevrilir;
ekranlar ve model değişmez. Alan adları `docs/veri-modeli.md` şemasıyla aynı
tutulduğu için eşleme gerekmez.

## Testler

`test/mesafe_test.dart` — 10 test:
- aynı noktada sıfır mesafe
- Ankara Kalesi ↔ Hamamönü ~900 m
- bir enlem derecesi ~111 km
- mod tahmini: yürüyüş / araç
- tetikleme: yarıçap içinde / dışında
- araç modunda yarıçapın genişlemesi (yürüyüşte dışarıda, araçta içeride)
- `Nokta.fromJson` alan okuma
- `yayinaHazir` doğrulama kapısı

Çalıştırmak için: `flutter test` (SDK kurulduktan sonra).

## Konum ve bildirim akışı

1. Kullanıcı "Aç" der → `KonumIzleyici.izinDurumu(iste: true)` izin ister.
2. İzin verilirse `Geolocator.getPositionStream` 25 m filtreyle dinler.
3. Her güncellemede hız → mod (yürüyüş ≤2 m/s, araç >2 m/s), mod → yarıçap
   (150 m / 500 m).
4. Yarıçapa giren ilk nokta için yerel bildirim gösterilir.
5. Aynı nokta 24 saat içinde tekrar bildirilmez (`son_bildirim_nokta` anahtarı).
6. "Kapat" takibi durdurur ve bekleyen bildirimleri temizler.

Konum geçmişi tutulmaz: yalnız son bildirilen noktanın kimliği ve zamanı saklanır.
