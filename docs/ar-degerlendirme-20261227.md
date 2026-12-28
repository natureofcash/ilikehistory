# ARCore / ARKit değerlendirmesi (F4)

**Tarih:** 28 Aralık 2026 · **Kapsam:** I Like History, Android öncelikli, iOS sonra
**Durum:** Değerlendirme tamam. Karar: **AR Foundation değil, önce 2D bindirme (F3) — yapıldı.**

---

## 1. Neden bu belge

F3 (kamera üstü tarihî görsel) `camera` paketiyle, AR çerçevesi olmadan çalışıyor:
kamera görüntüsünün üstüne arşiv fotoğrafı yarı saydam bindiriliyor, opaklık
kaydırıcıyla ayarlanıyor. Bu, cihazda ek donanım yazılımı istemez ve bugün
150 noktanın 4'ünde (arşiv fotoğrafı olanlar) çalışır.

ARCore/ARKit'e geçmek **dünya takibi** (world tracking) ister: telefonun
konumunu ve yönünü 3B uzayda tutmak, düzlem tanımak, sanal nesneyi sabitlemek.
Bu belge o geçişin maliyetini ve sınırlarını yazıyor.

---

## 2. Platform gereksinimleri (kaynaklı)

| Platform | Gereksinim | Kaynak |
|---|---|---|
| ARCore | Android 7.0 (API 24) ve üzeri; listede özel sürüm yoksa bu geçerli | developers.google.com/ar/devices |
| ARCore "AR Required" | `minSdkVersion` 24 | developers.google.com/ar/develop/java/enable-arcore |
| ARCore "AR Optional" | `minSdkVersion` 19, AR çalışmazsa uygulama yine açılır | aynı sayfa |
| ARCore cihaz listesi | Üretici/model bazlı **kapalı liste**; listede olmayan cihazda ARCore çalışmaz | developers.google.com/ar/devices |
| ARKit | A9 yonga veya üzeri; dünya takibi bu sınırla başlıyor | developer.apple.com/forums/thread/84765, stackoverflow.com/questions/45061941 |

**Bizim projedeki karşılığı:** `app/android/app/build.gradle.kts` içinde
`minSdk 24`. Yani ARCore "AR Required" sınırının tam üstündeyiz; ek bir sürüm
yükseltmesi gerekmiyor. Buna karşılık ARCore cihaz listesi kapalı küme olduğu
için **her Android 7+ cihazda çalışacağı varsayılamaz**; çalışma anında
`ArCoreApk.checkAvailability()` ile sorulmalı.

---

## 3. Üç seçenek ve maliyet

### A. Bugünkü durum — 2D bindirme (F3, yapıldı)
- **Paket:** `camera ^0.12.2` (zaten eklendi).
- **Ne yapar:** canlı kamera + arşiv fotoğrafı, opaklık kaydırıcısı.
- **Ne yapmaz:** fotoğrafı mekâna sabitlemez; kullanıcı telefonu çevirdikçe
  fotoğraf ekranda kalır.
- **Maliyet:** 0 ek paket, 0 ek izin. Bugün çalışıyor.
- **Doğruluk:** üst şerit "birebir hizalama değildir" yazar (plan satır 187).

### B. ARCore + ARKit — dünya takibi
- **Flutter tarafı:** `ar_flutter_plugin` türevi paketler bakımda değil;
  `arcore_flutter_plugin` arşivlenmiş. Sağlıklı yol **platform kanalı yazmak**:
  Android'de ARCore Java/Kotlin, iOS'ta ARKit Swift, Flutter'a `MethodChannel`.
- **Android:** `com.google.ar:core` bağımlılığı, `AndroidManifest.xml`'e
  `android.hardware.camera.ar` (gerekli) + `<meta-data android:name="com.google.ar.core" android:value="optional"/>`,
  ARCore ölçümü için Play Services for AR.
- **iOS:** `Podfile`'a ARKit, `Info.plist`'e `NSCameraUsageDescription`,
  `ARKit` çerçevesi; Xcode hedefi şu an depoda yok (G5 ⬜).
- **Maliyet:** 3–5 hafta (iş planı 12. paket), iki platformda ayrı kod.
- **Risk:** ARCore cihaz listesi kapalı küme; listede olmayan telefonda AR
  düğmesi gizlenmeli, F3'e düşülmeli.

### C. WebXR — tarayıcıda AR
- Chrome Android'de WebXR `immersive-ar` var; iOS Safari'de yok.
- Flutter web derlemesi WebXR'i doğrudan kullanamaz; ayrı bir JS sayfası gerekir.
- **Maliyet:** 1–2 hafta, ama iOS'ta çalışmaz. Pilot için gereksiz.

---

## 4. Karar

1. **Şimdi:** F3 (2D bindirme) kalır. Pilot iki ilçede (Çankaya + Altındağ)
   sahada denenebilir, ek donanım istemez.
2. **Sonra:** 12. iş paketi (AR prototipi) açıldığında **B** yolu seçilir —
   platform kanalı, `ar_flutter_plugin` değil. Gerekçe: mevcut paketlerin
   bakımı durmuş, Flutter 3.50 ile uyumluluk garantisi yok.
3. **Kapı:** AR düğmesi yalnız `ArCoreApk.checkAvailability()` `SUPPORTED_INSTALLED`
   döndüğünde görünür; aksi hâlde F3 ekranı açılır ve nedenini yazar.
4. **Doğruluk kuralı korunur:** dünya takibi gelse bile arşiv fotoğrafı "o gün ile
   bugün karşılaştırması" olarak sunulmaz; kendi yılıyla anılır.

---

## 5. Açık kalan

- **Gerçek cihaz yok:** `adb devices` yalnız `emulator-5554`. Emülatörde ARCore
  çalışmaz (sanal kamera, dünya takibi yok). AR ölçümü gerçek telefonda
  yapılmalı.
- **iOS hedefi yok:** `app/ios/` dizini oluşturulmadı; ARKit değerlendirmesi
  kâğıt üstünde kaldı (G5 ⬜).
- **ARCore cihaz listesi doğrulanmadı:** elimizdeki test telefonunun listede
  olup olmadığı bilinmiyor; `checkAvailability()` ile ölçülecek.
