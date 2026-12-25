# I Like History — Android ve iOS kimlik, isim ve yayın planı

> Sürüm: 25 Aralık 2026 · Durum: **karar taslağı, tutar yok**.
> Amaç: iki platformda ismin, paket kimliğinin ve mağaza kaydının çakışmaması.

## 1. Neden ayırmak gerekiyor

Android ve iOS aynı kimliği paylaşmaz. Üç ayrı şey ayrı ayrı tutulur:

| Öğe | Android | iOS | Nerede durur |
|---|---|---|---|
| Paket kimliği | `applicationId` | `bundle identifier` | Gradle / Xcode |
| Mağaza kaydı | Google Play Console | App Store Connect | Ayrı hesaplar |
| İsim | Play'de uygulama adı | App Store'da uygulama adı | Ayrı alanlar |

Paket kimliği **yayına çıktıktan sonra değiştirilemez.** Bu yüzden ilk yayından
önce karar verilir.

## 2. Önerilen kimlik

Tek kök alan adı, iki platform:

```
com.ilikehistory.app      → Android applicationId
com.ilikehistory.app      → iOS bundle identifier
```

Aynı dize iki platformda kullanılabilir; çakışma olmaz. Ayrı tutmak istersen:

```
com.ilikehistory.android
com.ilikehistory.ios
```

**Öneri: aynı dize (`com.ilikehistory.app`).** Gerekçe: tek kod tabanı, tek
`.well-known` dosyası, derin bağlantı ve evrensel bağlantı yapılandırması bir kez
yazılır. Ayrı kimlik ancak iki uygulama gerçekten farklı ürünse gerekir.

Bugün `AndroidManifest.xml` içinde `userAgentPackageName` olarak
`com.ilikehistory.app` yazılı; harita karoları bu adı görüyor. Karar bunu
doğruluyor, değiştirmiyor.

## 3. İsim ve mağaza alanı

| Alan | Değer | Not |
|---|---|---|
| Uygulama adı (kısa) | `I Like History` | 30 karakter sınırı; 14 karakter, rahat sığar |
| Android `android:label` | `I Like History` | Manifest'te bu yazılı |
| iOS `CFBundleDisplayName` | `I Like History` | 12 karakterden uzun; kırpılabilir, `ILikeHistory` yedek |
| Paket adı (Play) | `com.ilikehistory.app` | 50 karakter sınırı |
| Alt başlık (iOS, 30 karakter) | `Yakınındaki tarihi keşfet` | 25 karakter |
| Kısa açıklama (Play, 80 karakter) | `Yaklaştığın tarihî noktayı anlatan konum tabanlı keşif uygulaması` | 70 karakter |

Türkçe karakter: mağaza alanlarında `ı`, `ş`, `ğ` sorunsuz. Paket kimliğinde
yalnız küçük harf, rakam ve nokta; Türkçe karakter **yasak**.

## 4. Alan adı ve doğrulama

Mağaza kaydı için alan adı zorunlu değil, ama iki şey için gerekir:

1. **Gizlilik politikası adresi** — iki mağaza da ister.
2. **Uygulama bağlantıları** (`ilikehistory.com/nokta/<slug>` gibi) ve
   Android App Links / iOS Universal Links doğrulaması.

`ilikehistory.com` alınırsa:

```
https://ilikehistory.com/gizlilik        gizlilik politikası
https://ilikehistory.com/kosullar        kullanım koşulları
https://ilikehistory.com/.well-known/assetlinks.json      Android App Links
https://ilikehistory.com/.well-known/apple-app-site-association   iOS
```

Alan adı alınmazsa gizlilik politikası bir sayfa barındırma servisinde durabilir;
ama App Links/Universal Links kurulamaz. Bu bir eksiklik değil, sonraki adım.

## 5. İmzalama ve sürüm

| Konu | Android | iOS |
|---|---|---|
| İmza | upload key + Play App Signing | Apple dağıtım sertifikası |
| Sürüm | `versionName` + `versionCode` | `CFBundleShortVersionString` + `CFBundleVersion` |
| İlk sürüm | `1.0.0` / `1` | `1.0.0` / `1` |
| Anahtar saklama | depo dışında, yedekli | Xcode hesabı + yedek |

İmza anahtarı **depoya girmez**. Kaybolursa Play'de uygulama güncellenemez;
Play App Signing bu riski azaltır ama upload key yine yedeklenir.

## 6. İki platformda ayrı kalan şeyler

| Konu | Android | iOS |
|---|---|---|
| Konum izni metni | Manifest izinleri + çalışma zamanı | `Info.plist` açıklama metinleri zorunlu |
| Arka plan konum | `ACCESS_BACKGROUND_LOCATION` | "Always" izni + gerekçe metni |
| Bildirim | kanal + `POST_NOTIFICATIONS` | izin istemi + `UNUserNotificationCenter` |
| Ses | Opus destekli | Opus destekli (iOS 11+) |
| Harita | OpenStreetMap karoları | aynı |
| Mağaza incelemesi | Play politikaları | App Store Review Guidelines |

`Info.plist` için gereken üç metin (yazılacak, henüz yok):

- `NSLocationWhenInUseUsageDescription` — "Yakınındaki tarihî noktayı göstermek için konumunu kullanır."
- `NSLocationAlwaysAndWhenInUseUsageDescription` — "Sen yürürken yaklaştığın noktayı bildirmek için."
- `NSUserTrackingUsageDescription` — **gerekmiyor**; takip yapılmıyor, eklenmez.

## 7. Google Play — kayıt ve yayın

### 7.1 Hesap

| Konu | Durum |
|---|---|
| Hesap türü | **Kuruluş** hesabı (Akor Organizasyon Ltd. Şti. adına) |
| Tek seferlik kayıt ücreti | Ödenir; tutar ölçülmeden yazılmaz |
| Doğrulama | Şirket belgesi + vergi bilgisi istenir |
| Geliştirici adı | Mağazada görünen ad; şirket unvanı veya kısa marka adı |

Kişisel hesap yerine **kuruluş hesabı** önerilir: uygulama şirket adına çıkar,
hesap devri ve ekip erişimi kolay olur.

### 7.2 Zorunlu mağaza alanları

| Alan | Sınır | Taslak |
|---|---|---|
| Uygulama adı | 30 karakter | `I Like History` |
| Kısa açıklama | 80 karakter | `Yaklaştığın tarihî noktayı anlatan konum tabanlı keşif uygulaması` |
| Tam açıklama | 4000 karakter | Pilot kapsamı, 15 nokta, üç rota |
| Uygulama simgesi | 512×512 PNG | Yok — çizilecek |
| Öne çıkan görsel | 1024×500 PNG/JPEG | Yok — çizilecek |
| Telefon ekran görüntüsü | en az 2, en çok 8 | Önizlemeden üretilebilir |
| Kategori | — | `Seyahat ve Yerel` veya `Eğitim` |
| İletişim e-postası | zorunlu | Şirket adresi |
| Gizlilik politikası URL | zorunlu | Alan adı gerekir |

Ekran görüntüleri ve simge **henüz yok**. Önizleme sayfasından üretilebilir ama
mağaza için ayrı bir çizim gerekir.

### 7.3 Veri güvenliği formu

Play, uygulamanın hangi veriyi topladığını beyan etmeyi zorunlu tutar. Bu proje
için doğru beyan:

| Veri | Toplanıyor mu | Not |
|---|---|---|
| Konum (yaklaşık/hassas) | **Evet, cihazda işlenir** | Sunucuya sürekli akıtılmaz |
| Kişisel bilgi (ad, e-posta) | Pilot'ta **hayır** | Hesap sistemi yok |
| Uygulama içi arama geçmişi | Hayır | — |
| Çökme günlükleri | Açılırsa evet | Sonra karar |
| Reklam kimliği | **Hayır** | Reklam yok, takip yok |

Konum "toplanıyor" olarak beyan edilir çünkü cihazda işlense de izinle erişilir.
Yanlış beyan uygulamanın kaldırılmasına yol açar.

### 7.4 İnceleme kuralları — bu projeyi ilgilendirenler

| Kural | Ne ister | Bizde durum |
|---|---|---|
| Hassas izin gerekçesi | Konum izni açıkça açıklanmalı | Manifest + ekran metni var |
| Arka plan konum | Ayrı form doldurulur, gerekçe video ile gösterilir | Pilot'ta arka plan izni **istenmeyecek** |
| İçerik doğruluğu | Yanıltıcı iddia yasak | "kaynak doğrulanmalı" rozeti var |
| Telif | Görsel/ses lisansı belgeli olmalı | Şemalar kendi çizimimiz; fotoğraf yok |
| Gizlilik politikası | Erişilebilir URL | Alan adı bekliyor |

**Karar: pilotta arka plan konum izni istenmeyecek.** Uygulama açıkken izler.
Bu, Play'in arka plan konum formunu ve video kanıtını gereksiz kılar. Arka plan
izni ikinci sürümde, form hazırlanınca açılır.

### 7.5 Sürüm ve kanallar

```
internal  →  kendi test cihazları
alpha     →  kapalı grup (10-20 kişi)
beta      →  açık test
production→  yayın
```

Pilot 15 nokta için öneri: **internal → kapalı test → production**. Açık beta
gereksiz; içerik zaten sınırlı.

### 7.6 Türkiye'ye özgü

| Konu | Not |
|---|---|
| Vergi | Play ödemeleri için vergi bilgisi beyanı; konu mali müşavir |
| ETBİS | Uygulama üzerinden satış yoksa kapsam dışı; satış açılırsa ayrıca değerlendirilir |
| KVKK | Gizlilik politikası ve aydınlatma metni Türkçe olmalı |
| Tüketici | Pilot ücretsiz; ödeme açılırsa mesafeli satış metni gerekir |

ETBİS ve vergi konusunda kesin ifade kullanılmaz; mali müşavir/avukat onayı
gerekir.

## 8. Kararlar

**Verilen**

1. Tek kod tabanı (Flutter), iki platform.
2. Paket kimliği iki platformda aynı: `com.ilikehistory.app`.
3. Uygulama adı iki mağazada `I Like History`.

**Bekleyen**

1. `ilikehistory.com` alınacak mı? (App Links ve gizlilik adresi için)
2. iOS tarafı bu aşamada mı açılacak, yoksa Android pilotundan sonra mı?
3. Apple Developer ve Google Play hesapları kimin adına açılacak?
4. Gizlilik politikası ve kullanım koşulları metnini kim yazacak?
