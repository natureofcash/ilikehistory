# I Like History — Android uygulaması

Flutter tabanlı Android uygulaması. Pilot: **Ankara, 15 nokta, yalnız Türkçe.**

## Durum

**Kod derlendi ve testler geçti (26 Aralık 2026).** Flutter 3.50.4 (stable) + Dart 3.14.4
kuruldu, `flutter pub get` çalıştı, `flutter test` **10/10 geçti**, `flutter analyze`
yalnız `deprecated_member_use` bilgi notları veriyor, `flutter build web --release`
başarılı. Web derlemesi tarayıcıda açıldı.

**Android APK henüz derlenmedi:** Android SDK kurulu değil (`ANDROID_HOME` boş,
`sdkmanager`/`adb` yok). JDK 17 kuruldu (`C:/Users/Kıvanç/tools/jdk-17.0.21.1+2`).

### Bu makinede Flutter nasıl çalıştırılır

`flutter.bat` PowerShell'i `pwsh` adıyla arıyor; bu makinede `pwsh` yok (PATH'te
AbacusAI'nin sahte `pwsh` shim'i var) ve `flutter.bat` "Unable to determine engine
version" hatası veriyor. Bu yüzden doğrudan Dart snapshot'ını çağıran bir sarmalayıcı
kullanılıyor:

```sh
C:/Users/Kıvanç/tools/fl test        # flutter test
C:/Users/Kıvanç/tools/fl analyze     # flutter analyze
C:/Users/Kıvanç/tools/fl build web --release
```

Sarmalayıcı `JAVA_HOME`'u JDK 17'ye ayarlar ve `C:/flutter/bin/cache/flutter_tools.snapshot`
çalıştırır. SDK **`C:/flutter`** altında: yolunda Türkçe karakter (`ı`) olan bir dizinde
(`C:/Users/Kıvanç/tools/flutter`) shader derleyici `Included file not found` hatası
veriyordu.

Derlemek için gerekenler:

1. ~~Flutter SDK 3.22+ (stable)~~ — kuruldu: 3.50.4, `C:/flutter`
2. Android SDK + platform-tools (`adb`) — **eksik**
3. ~~JDK 17~~ — kuruldu
4. Bir Android cihaz veya emülatör — **yok**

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

## Android derlemesi (26.12.2026)

Android SDK `C:/Android/sdk` altında kurulu: platform-tools, platforms;android-36,
build-tools;36.1.0, ndk;28.2.13676358, cmake;3.22.1. `flutter doctor` Android araç
zincirini `[√]` görüyor.

```
export JAVA_HOME="C:/Users/Kıvanç/tools/jdk-17.0.21.1+2"
export ANDROID_HOME="C:/Android/sdk"
"C:/Users/Kıvanç/tools/fl" build apk --debug
```

Çıktı: `build/app/outputs/flutter-apk/app-debug.apk`
(`com.ilikehistory.app`, versionName 0.1.0, minSdk 24, targetSdk 36).

Derleme için yapılan üç yerel yama:

1. `android/gradle.properties` → `android.overridePathCheck=true`. Proje yolu
   `C:/Users/Kıvanç/...` Türkçe karakter içerdiği için Gradle varsayılan olarak duruyor.
2. `C:/flutter/bin/flutter.bat` → `PowerShell.exe` doğrudan kullanılıyor. PATH'teki
   sahte `pwsh` shim'i yüzünden "Unable to determine engine version" alınıyordu.
   Yedek: `flutter.bat.yedek`.
3. `C:/flutter/bin/internal/update_engine_version.ps1` → `engine.version` dosyası
   varsa okunuyor (`git ls-files` yerine `Test-Path`). Yedek:
   `update_engine_version.ps1.yedek`.

`android/app/build.gradle.kts` içinde `isCoreLibraryDesugaringEnabled = true` ve
`desugar_jdk_libs:2.1.5` eklendi; `flutter_local_notifications` bunu istiyor.

## Emülatör (26.12.2026)

Kuruldu: `emulator` 37.3.10, `system-images;android-36;google_apis;x86_64`,
AVD `ilikehistory_api36` (Pixel 6, Android 16 "Baklava").

**Açılmıyor.** Bu makinede donanım sanallaştırması kapalı:

```
systeminfo → Hyper-V Requirements:
  VM Monitor Mode Extensions: Yes
  Virtualization Enabled In Firmware: No      <-- sorun burada
```

`Win32_Processor.VirtualizationFirmwareEnabled` = False (Intel Core i5-2310).
Emülatörün kendi çıktısı: "x86_64 emulation currently requires hardware
acceleration! CPU acceleration status: Android Emulator hypervisor driver is
not installed on this machine".

Yazılım emülasyonu (`-accel off`, `ANDROID_I_WANT_MY_TCG=yes`) denendi:
`-gpu swiftshader_indirect` ile SEGV (exit 139), `-gpu off` ile qemu süreci
0,58 sn CPU'da takılı kaldı, önyükleme ilerlemedi. cihaz `emulator-5554 offline`
durumunda kaldı.

Çözüm kullanıcı tarafında: BIOS'ta Intel Virtualization Technology (VT-x)
açılmalı (ASUS P8P67 LE → Advanced → CPU Configuration), sonra yönetici olarak
Android Emulator hypervisor driver (AEHD) kurulmalı veya Windows Hypervisor
Platform açılmalı. İkisi de bu oturumda yapılmadı.

## Emülatörde çalıştırma (26.12.2026 — çözüldü)

VT-x BIOS'ta açıldı ve makine yeniden başlatıldı. Artık:

```
emulator -accel-check  ->  WHPX(10.0.19045) is installed and usable.
systeminfo             ->  A hypervisor has been detected.
```

Çalışan komutlar:

```
export ANDROID_HOME="C:/Android/sdk"
export ANDROID_AVD_HOME="C:/Users/Kıvanç/.android/avd"
cd "C:/Android/sdk/emulator"
./emulator.exe -avd ilikehistory_api36 -no-snapshot -no-audio -gpu swiftshader_indirect -no-boot-anim

"C:/Android/sdk/platform-tools/adb.exe" install -r ilikehistory-0.1.0-debug.apk
"C:/Android/sdk/platform-tools/adb.exe" shell am start -n com.ilikehistory.app/.MainActivity
"C:/Android/sdk/platform-tools/adb.exe" exec-out screencap -p > ekran.png
```

Doğrulandı: kurulum `Success`, odak `com.ilikehistory.app/.MainActivity`,
ekranda "Yakındaki noktalar — 15 nokta" listesi (Ankara Kalesi 0 m, Ahi Elvan
Camii 161 m, Roma Tiyatrosu 383 m ...), üstte "Konum kapalı" uyarısı ve
"Aç" düğmesi, altta üç sekme (Yakınımda / Harita / Hakkında).

Not: soğuk açılışta sistem "Pixel Launcher isn't responding" ve "System UI
isn't responding" ANR pencereleri çıktı (yazılım GPU + ilk önyükleme). Bunlar
uygulamadan değil, emülatörün kendi kabuğundan; `settings put global
hide_error_dialogs 1` ile kapatıldı.
