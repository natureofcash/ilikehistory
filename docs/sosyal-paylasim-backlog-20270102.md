# Sosyal paylaşım backlog'u — 2 Ocak 2027

Kullanıcının önerisi (2 Ocak 2027): I Like History'nin sosyal tarafı üç kavram
üzerine kurulsun — **Keşfettim, Yaşadım, Paylaştım**. Kullanıcı yalnız tarihî
bilgiyi tüketmez; kendi fotoğrafını, anısını, rotasını ve keşfini arşive katkı
olarak bırakır.

Bu belge bir **backlog**'dur, karar kaydı değil. Kabul tablosu
(`docs/kabul-tablosu-20261227.md`, 45 madde) değiştirilmedi; bu işler H
modülünün altında, Faz 3'te duruyor. H modülü 28 Aralık 2026'da dondurulup
Faz 3'e alınmıştı.

## Neden Faz 3

Bugün `kullanici` tablosu **0 satır**, `oturum` yok, giriş yok, kullanıcı
yüklemesi için uç yok. Sosyal özellik hesapsız çalışmaz. Kullanıcının sırası —
**iskelet → data → Play Store** — bozulmadan bu ancak Faz 3 olur.

İstisna: AR karesi yakalama (madde 3) hesap gerektirmez, yerel yakalama ve
mevcut paylaşım yoluyla çalışır. Yine de önce `0.17.0-gps.apk` saha testi ve
data işi bitmeli.

## Maddeler

| # | Madde | Hesap gerekir | Durum |
|---|---|---|---|
| 1 | Hesap açma + giriş (e-posta, sonra Google/Apple) | evet | ⬜ |
| 2 | Kullanıcı içeriği tablosu (tür, nokta bağı, gizlilik, moderasyon) | evet | ⬜ |
| 3 | AR karesi yakalama + paylaşım ("ben aynı yerdeyim") | hayır | ⬜ |
| 4 | Benim tarih günlüğüm (ziyaret + not, profil sekmesi) | evet | ⬜ |
| 5 | Kendi tarih rotam (`rota`/`rota_durak`/`kullanici_rota` hazır) | evet | ⬜ |
| 6 | Yükleme güvenliği: EXIF temizleme, lisans beyanı, boyut, tür | evet | ⬜ |
| 7 | Moderasyon kuyruğu + şikayet/engelleme (C2 deseninin UGC sürümü) | evet | ⬜ |
| 8 | KVKK: açık rıza, gerçek silme, veri indirme | evet | ⬜ |
| 9 | Paylaşım ekranı: tek düğme + tür seçimi | hayır | ⬜ |

### 1 — Hesap açma + giriş

`kullanici` (eposta lower + regex, `silindi_at` soft delete), `oturum`
(`belirtec_hash`, `saglayici` bağlanti/google/apple, `bitis_at > olusturma_at`)
tabloları hazır. Eksik: uçlar, oturum belirteci üretimi, parola sıfırlama,
e-posta doğrulama.

### 2 — Kullanıcı içeriği tablosu

Yeni tablo. Alan taslağı: `id`, `kullanici_id`, `nokta_id`, `tur`
(`foto`/`video`/`ses`/`hikaye`/`rota`/`karsilastirma`), `baslik`, `metin`,
`medya_id`, `gizlilik` (`herkese_acik`/`baglanti`/`gizli`), `dogrulama`
(`bekliyor`/`onaylandi`/`red`), `red_gerekcesi`, `olusturma_at`, `silindi_at`.

`dis_icerik` tablosu genişletilmez: o editörün seçtiği dış bağlantılar için,
kullanıcı içeriği ayrı bir şey.

### 3 — AR karesi yakalama + paylaşım

Ayrıntı aşağıdaki bölümde.

### 4 — Benim tarih günlüğüm

Ziyaret edilen noktalar, fotoğraflar, tarihler ve kişisel notlar tek profilde.
`nokta_donem` ve ziyaret kaydı için yeni tablo gerekir. Profil sekmesi bugün
yalnız sayaç gösteriyor.

### 5 — Kendi tarih rotam

`rota`, `rota_durak` (`UNIQUE (rota_id, sira)`, `UNIQUE (rota_id, nokta_id)`),
`kullanici_rota` (`son_durak`) hazır. Eksik: kullanıcı rotası oluşturma ekranı,
`ucretsiz`/`urun_kod` kapısının kullanıcı rotasında nasıl işleyeceği kararı.

### 6 — Yükleme güvenliği

- EXIF GPS **silinir**: yüklenen fotoğraftan konum çıkarılmazsa kullanıcının evi
  açığa çıkar.
- Lisans beyanı zorunlu: "bu fotoğraf bana ait" onayı olmadan yükleme kapalı.
- Boyut sınırı ve tür kapalı kümesi (`image/jpeg`, `image/png`, `video/mp4`,
  `audio/mpeg`).
- Sunucu tarafında yeniden kodlama: gelen dosya olduğu gibi servis edilmez.

### 7 — Moderasyon kuyruğu

C2 doğrulama ekranının (`/yonetim/dogrulama`) kullanıcı içeriği sürümü. Play
Store UGC politikası şikayet + engelleme + moderasyon istiyor; bunlar yoksa
uygulama reddedilir. Tek kişilik ekipte kuyruk hacmi sorun olacak.

### 8 — KVKK

Konum + aile fotoğrafı + ses kaydı kişisel veri. Gerekli: açık rıza metni,
gerçek silme (soft delete yeterli değil), veri indirme, veri işleyen sözleşmesi,
saklama süresi.

### 9 — Paylaşım ekranı

Nokta detayında tek düğme, tür seçimi: fotoğraf, video, AR geçmiş-bugün, sesli
anı, kişisel hikâye, gezi rotası, keşif kartı. Her paylaşım mekânın adı, konumu
ve tarihiyle ilişkilendirilir.

## AR görünümünde yakalama ve paylaşım — seçenekler

Bugünkü durum (`app/lib/ekranlar/ar_ekrani.dart`): kamera önizlemesi + arşiv
görseli `Opacity(0.45)` ile üst üste, altta opaklık kaydırıcısı, üstte
"birebir hizalama değildir" şeridi. **Yakalama yok**: `CameraController`
yalnız `CameraPreview` için açılıyor, `takePicture()` çağrılmıyor, ekran
`RepaintBoundary` ile sarılı değil. Yani bugün AR görünümünden paylaşılabilir
bir kare çıkmıyor.

Yakalama üç yoldan biriyle yapılabilir:

| Yol | Nasıl | Artı | Eksi |
|---|---|---|---|
| **A. Ham fotoğraf** | `takePicture()` → yalnız kamera karesi | en basit, yeni paket yok | arşiv görseli kareye girmez, "geçmiş+bugün" iddiası boş kalır |
| **B. Ekran yakalama** | `RepaintBoundary` + `toImage()` → görünen kompozit | arşiv + kamera + etiket aynı karede, opaklık neyse o | çözünürlük ekranla sınırlı, `CameraPreview` platform görünümü olduğu için bazı cihazlarda boş kare riski |
| **C. Sunucuda birleştirme** | ham kare + arşiv + opaklık sunucuya → birleşik JPEG | en yüksek kalite, cihazdan bağımsız | yükleme, işleme kuyruğu, hesap ve depolama gerekir |

Öneri: **B birinci, A yedek**. B başarısız olursa (platform görünümü
çizilmediyse) kullanıcıya "yalnız kamera karesi" sunulur ve arşiv ayrı
katman olarak paylaşılır. C, hesap ve depolama geldikten sonra (Faz 3).

Yakalanan kareye yazılacaklar — hepsi bugün elimizde:

- Nokta adı, ilçe, yıl (`arsiv.cekimYili`)
- Arşiv künyesi: `arsiv.kunye` (yükleyen · lisans)
- "Birebir hizalama değildir" şeridi
- Kamera yönü varsa açı notu (`aciFarki`)

Paylaşım yolları: mevcut `PaylasimSayfasi` (1080×1080 kart) ve
`paylasim_platform_web.dart` (Web Share API, yoksa indirme) yeniden
kullanılır; AR karesi için ayrı bir kart türü eklenir.

Güvenlik: yakalanan kareye **EXIF yazılmaz** (konum sızdırmasın), kullanıcının
kendi fotoğrafı ile arşiv görseli etiketle ayrılır.

### Görünüm varyasyonları

1. **Opaklık kaydırmalı tek kare** — bugünkü ekranın dondurulmuş hâli;
   kullanıcı kaydırıcıyı ayarlar, çeker, o oran kareye basılır. En yakın.
2. **Yan yana bölünmüş** — sol arşiv, sağ canlı kamera; kaydırıcı yok, iki yarı
   net. `KarsilastirmaModu.bolunmus` deseni hazır.
3. **Kenar süslemeli kart** — kare + alt şeritte nokta adı, yıl → bugün, künye.
   `PaylasimSayfasi`'nın 1080×1080 düzenine oturur.
4. **Kadraj kılavuzu** — arşiv görselinin silueti %20 opaklıkla; çekim anında
   yardımcı, kareye basılmaz.
5. **Zaman şeridi** — 1893 · 1950 · 1995 · bugün; birden fazla arşivi olan
   noktalarda (Ankara Kalesi'nde 3) alt şeritte yıl çipleri.

1 ve 2 bugün kod olarak hazır sayılır; 3 mevcut paylaşım kartına bir tür
eklemek; 4 ve 5 yeni iş.

## Belgede sayılmayan riskler

| # | Risk | Neden şimdi konuşulmalı |
|---|---|---|
| 1 | **Play Store UGC politikası** | Kullanıcı içeriği varsa şikayet + engelleme + moderasyon zorunlu; yoksa uygulama reddedilir |
| 2 | **KVKK** | Konum + aile fotoğrafı + ses kaydı; açık rıza, silme hakkı, veri işleyen sözleşmesi. `silindi_at` var ama gerçek silme işi yok |
| 3 | **Telif** | Kullanıcının yüklediği fotoğrafın hakkı; yükleme sırasında lisans beyanı zorunlu olmalı |
| 4 | **EXIF GPS** | Yüklenen fotoğraftan konum silinmezse kullanıcının evi açığa çıkar |
| 5 | **Depolama** | Bugün 253 medya satırı; kullanıcı yüklemeleri bunu katlar, obje depolama + CDN gerekir |
| 6 | **Moderasyon yükü** | Tek kişilik ekip; C2 kuyruğu hacim olarak yetmez |
| 7 | **Video/ses transcode** | 15–30 sn video ve sesli anı için kuyruk gerekir |

## Bilerek backlog'a alınmayanlar

Kullanıcının 4. bölümündeki bazı fikirler AI görsel üretimi gerektiriyor:
"100 yıl önce ben", "Tarihî karakterle fotoğrafım", "Bir dönemi seç". Bunlar
projenin değişmez kuralıyla çelişiyor — **gerçek ile tahmin ayrılır**. Üretilmiş
bir sahne arşiv fotoğrafıyla aynı rafta durursa A/B/C/D doğrulama sisteminin
anlamı kalmaz. Ayrıca ücretli görsel üretimi ve model lisansı gerektirir.
Bu fikirler backlog'a alınmadı; ayrı bir "deneysel, karar bekliyor" başlığında
tartışılabilir.

"Tarih tahmin oyunu" da alınmadı: oylama + moderasyon + kötüye kullanım kalkanı
ister, Faz 3'ün de sonuna kalır.

## Sıradaki adım

Madde 3 (AR karesi yakalama) hesap gerektirmeyen tek parça. Sıra:
`0.17.0-gps.apk` saha testi → data işi → madde 3. Diğer maddeler hesap
katmanıyla birlikte Faz 3'te.
