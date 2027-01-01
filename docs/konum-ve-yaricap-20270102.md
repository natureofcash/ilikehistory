# Konum ve yarıçap düzeltmesi (2 Ocak 2027)

Saha testinde "GPS ve yarıçap faal değil" bildirimi üzerine yapılan düzeltme.
Karar: kullanıcı "Yap, hepsini uygula" dedi (2 Ocak 2027).

## Belirti

Telefon uygulamayı açıyor, sunucudan veri çekiyor (`api.log`'da
`100.64.224.9`'dan 6 istek, ses dosyaları dahil 200), ama:

- Liste konuma göre süzülmüyor gibi görünüyor.
- Yarıçap kaydırıcısı oynatılınca liste beklenen yerde değişmiyor.
- Konum kartında doğruluk (accuracy) görünmüyor.

## Kök neden

`app/lib/ekranlar/ana_ekran.dart` içinde liste merkezi sabitti:

```dart
static const _varsayilanEnlem = 39.9417;   // Ankara Kale
static const _varsayilanBoylam = 32.8644;
```

`yaricapIcinde()` her zaman bu sabit merkezle çağrılıyordu. `KonumIzleyici`
okuduğu konumu yalnız yaklaşma bildirimi için kullanıyor, ekrana hiç
iletmiyordu. Yani GPS çalışsa bile liste Kale çevresinde kalıyordu.

İkinci nokta: `initState` yalnız `_durumuOku()` çağırıyordu; izin daha önce
verilmiş olsa bile takip kendiliğinden başlamıyordu.

## Yapılan değişiklik

### `app/lib/servisler/konum_izleyici.dart`

- `Position? _sonKonum` + `Position? get sonKonum`.
- `StreamController<Position>.broadcast()` → `Stream<Position> get konumAkisi`.
- `_degerlendir()` her konumda `_sonKonum`'u günceller ve akışa ekler.
- `durdur()` `_sonKonum`'u null'a çeker.
- `eldenCikar()`: `durdur()` + denetleyiciyi kapatır; widget `dispose` bunu çağırır.
- Yeni saf fonksiyon:

```dart
({double enlem, double boylam}) listeMerkezi({double? enlem, double? boylam})
```

Konum varsa onu, yoksa Ankara Kale'yi döndürür. Sensör ve widget import
etmez, testte doğrudan sınanır.

### `app/lib/ekranlar/ana_ekran.dart`

- `_konum` state'i + `_konumAboneligi`; `konumAkisi` dinlenir, her konumda
  `setState`.
- `dispose` → `_konumAboneligi?.cancel()` + `_izleyici.eldenCikar()`.
- `_durumuOku()`: izin `izinli` ve takip kapalıysa `baslat()` kendiliğinden
  çağrılır.
- `build` merkezi `listeMerkezi(enlem: _konum?.latitude, boylam: _konum?.longitude)`
  ile kurar.
- Konum kartı: `Doğruluk ±N m · yaklaştığın noktada bildirim alacaksın…`;
  konum henüz gelmediyse `Konum bekleniyor…`.
- Yarıçap kartı alt metni duruma göre: konum varsa "Konumuna göre süzülüyor",
  yoksa "Ankara Kale merkezine göre süzülüyor. Konumu açınca kendi konumuna
  göre süzülür."
- `_mesafeKarti(..., {bool konumVar = false})`.

### `app/test/konum_test.dart` (yeni, 7 test)

- `listeMerkezi()`: konum yok → Kale; konum var → o; yalnız enlem → boylam
  varsayılan; Kale–Kale mesafe < 1 m; Ankara–İstanbul 300–400 km.
- `KonumIzleyici` sözleşmesi: başlangıçta `sonKonum` null ve `calisiyor` false;
  `konumAkisi` yayın akışı.

## Doğrulama

- `flutter analyze` → **0 hata** (58 info, hepsi önceden var olan stil uyarısı).
- `flutter test` → **151/151** (önceki 144 + 7 yeni).
- APK: `--release --no-shrink --dart-define=API_TABAN=http://100.105.185.38:8099`,
  ASCII yol `C:/ilh-build`.

## Sınırlar

- `KonumIzleyici` gerçek `Geolocator` çağrısı yapar; izin diyaloğu ve gerçek
  GPS yalnız cihazda sınanır. Testler saf fonksiyon ve akış sözleşmesini kapsar.
- Takip hâlâ kullanıcı "Aç" dediğinde ya da izin önceden verilmişse başlar;
  izin yoksa kendiliğinden istenmez (gizlilik kuralı, `docs/proje-karti.md` §7).
- Arka plan takibi (uygulama kapalıyken) bu iş paketinde yok; ayrı iş paketi.
