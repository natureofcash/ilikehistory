# Şema ve stil incelemesi — 2 Ocak 2027

Kullanıcının verdiği iki klasör incelendi:

- `C:/Users/Kıvanç/Desktop/İLIKEHISTORY/şema` — 4 Mermaid diyagramı (PNG) + `şema-ilikehistory.rtf`
- `C:/Users/Kıvanç/Desktop/İLIKEHISTORY/stil` — 2 AVIF telefon mockup'ı + `ilikehistory (6).html`

Sonuç: **şema bize uyuyor**, stil uymuyor. Ayrıntı aşağıda.

## 1. Sistem mimarisi (mermaid-diagram.png)

Hedef mimari diyagramı. Bizim bugünkü yapıyla karşılaştırma:

| Kutu | Bizde | Durum |
|---|---|---|
| Flutter Mobil Uygulama (Android/iOS) | `app/` | ✅ var (iOS derlenmedi) |
| Tanıtım ve Keşif Web Sitesi | `site/index.html` | ✅ var |
| Web Yönetim Paneli | `/yonetim` (19 uç) | ✅ var |
| Python REST API | FastAPI, 14 JSON ucu | ✅ var |
| Tarihî İçerik Servisi | `sorgular.py` | ✅ var |
| Konum ve Yakınlık Servisi | `/yakin`, PostGIS | ✅ var |
| Medya Servisi | `/medya-dosya`, `/medya-video` | ✅ var |
| Sesli Anlatım Servisi | 120 bölüm sesi | ✅ var |
| Rota Servisi | `rota` tablosu var, uç yok | 🟡 iskelet |
| Arama ve Filtreleme | `/kategoriler`, `q` parametresi | 🟡 kısmi |
| Editör Onay İş Akışı | C2 doğrulama kuyruğu | ✅ var |
| Kimlik ve Yetkilendirme | `kullanici`/`oturum` tabloları, uç yok | 🟡 iskelet |
| İlişkisel Veri Tabanı | PostgreSQL + PostGIS | ✅ var |
| Fotoğraf / Ses / Video / 3B Deposu | `server/yuklemeler/` yerel disk | 🟡 nesne depolama yok |
| Harita ve Harita Verileri | `flutter_map` + OSM karoları | ✅ var |
| Bildirim Servisi | `flutter_local_notifications`, yerel | 🟡 FCM/APNs yok |
| Ödeme Servisleri | `satin_alma`/`hak` iskeleti | 🟡 sağlayıcı yok |
| Önbellek | Gömülü JSON + `shared_preferences` | 🟡 Redis yok |
| İşlem ve Kullanım Kayıtları | yok | ⬜ |
| Kurumsal Entegrasyon API | yok | ⬜ |
| App Store / Google Play | paket kimliği hazır, keystore yok | 🟡 |

**12 kutu karşılanıyor, 5 eksik, 5 kısmi.** Diyagramdaki "bu şema hedef mimariyi
gösteriyor, bütün servisler tamamlanmış değil" notu bizim durumumuzu doğru
anlatıyor.

Diyagramın kendi mimari kararı da bizimkiyle aynı: **mikroservise geçme,
modüler tek Python API'de kal.** Kullanıcı hacmi büyüyünce medya, arama ve
bildirimi ayır.

## 2. Veri modeli (mermaid-diagram (2).png)

14 tablo. Bizimkiyle eşleme:

| Şema | Bizde | Durum |
|---|---|---|
| `NOKTA` | `nokta` | ✅ (bizde uuid PK, onlarda int) |
| `ICERIK` | `icerik` | ✅ bizde daha zengin (`dil`, `ozet`, `bolumler`, `anlatim_suresi_sn`) |
| `MEDYA` | `medya` | ✅ bizde çok daha zengin (lisans, doğrulama, `bolum_sira`, `kamera_yonu`) |
| `KAYNAK` | `kaynak` | ✅ bizde daha zengin (`kurum`, `yil`, `sayfa`, `bagimsiz`, doğrulama) |
| `KISI` | `kisi` | ✅ |
| `OLAY` | `olay` | ✅ (0 satır) |
| `DONEM` | `donem` | ✅ (7 satır, dün eklendi) |
| `ICERIK_DONEM` | `nokta_donem` | ✅ (bizde nokta bazlı, onlarda içerik bazlı) |
| `ROTA` | `rota` | ✅ |
| `ROTA_NOKTA` | `rota_durak` | ✅ (bizde `UNIQUE (rota_id, sira)`) |
| `KULLANICI` | `kullanici` | ✅ (bizde `rol`, `silindi_at` ek) |
| `FAVORI` | `koleksiyon` + `koleksiyon_nokta` | ✅ daha geniş kapsıyor |
| `NOKTA_KISI` | `kisi_nokta` | ✅ |
| `NOKTA_OLAY` | yok | ⬜ bizde `olay.nokta_id` doğrudan |

**Tek gerçek boşluk: `NOKTA_OLAY` ara tablosu.** Bizde bir olay tek noktaya
bağlı; onlarda bir olay birden çok noktaya bağlanabiliyor. Örnek: 1920'de bir
yangın hem Hamamönü'nü hem Kale'yi etkilediyse bizde iki olay satırı yazmak
gerekir. Bu bir eksik, ama bugün `olay` tablosu **0 satır** — şimdi göç
yapmanın maliyeti faydasından fazla. `olay` dolmaya başlayınca bakılır.

**PK tipi farkı:** onlarda `int`, bizde `uuid`. Bizimki daha doğru (dağıtık
üretim, tahmin edilemez kimlik). Değiştirmeye gerek yok.

**`son_kontrol` alanı:** onların `ICERIK` tablosunda var, bizde yok. Akış
diyagramının son adımı da "Sonraki Kontrol Tarihi". Bu gerçek bir eksik:
doğrulanmış içeriğin ne zaman yeniden gözden geçirileceğini tutmuyoruz.
`icerik` tablosuna tek sütun eklemek yeterli, ama bu **şema değişikliği** —
kullanıcı kararı bekliyor.

## 3. Yayın ve doğrulama akışı (mermaid-diagram (3).png)

Akış bizim C2 kuyruğuyla birebir aynı: yeni içerik → kaynak ve lisans →
editör incelemesi → "yeterli kanıt var mı?" → üç dal:

- **Evet** → Doğrulanmış
- **Eksik bilgi** → İnceleniyor
- **Kanıt yok** → Doğrulanmamış / Rivayet

Üçü de yayın kontrolünden geçip mobil API'ye çıkıyor. Bu, dün eklediğimiz üç
renkli `DogrulamaEtiketi` ile **aynı üç durum**. Diyagram bizim tasarımı
doğruluyor; değiştirecek bir şey yok.

Diyagramın notu da bizim kuralımızla aynı: "kırmızı içeriklerin tamamen
silinmesini önermiyorum, rivayet olarak sunulmalı."

Tek eksik yine **"Sonraki Kontrol Tarihi"** adımı: akışta var, veritabanında
yok.

## 4. Ticari akış (mermaid-diagram (4).png)

Mobil uygulama + kurumsal yönetim → merkezi API → kullanıcı ve içerik DB;
çıkışta ücretsiz kullanıcı, premium kullanıcı, ücretli rotalar.

Bizim dün kurduğumuz iskelet bunu karşılıyor: `plan` (`ucretsiz`, `premium`),
`urun` (`rota`/`abonelik`/`paket`), `satin_alma`, `hak`. **Kurumsal müşteri**
tarafı modellenmedi (kiracı/tenant tablosu yok); diyagramda kutu olarak duruyor,
bizde yok. Faz 3 işi.

## 5. Stil klasörü — uymuyor

`ilikehistory (6).html` (1.067.275 bayt) bir tasarım dosyası değil: **ChatGPT
sohbet sayfasının kaydedilmiş hâli**. İçinde "Yeni sohbet", "Kitaplık",
"Sabitlenenler", "Görsel Doğrulama (109)" gibi arayüz metinleri var; renkleri
de ChatGPT'nin kendi paleti (`#0d0d0d`, `#2f2f2f`, `#10a37f` tonları). Tasarım
referansı olarak kullanılamaz.

İki AVIF dosyası ise gerçek mockup: **Qutub Minar sesli rehber** uygulaması.
Beyaz zemin, mavi vurgu (`#2c67c5`, `#3a83f7`), hap düğmeler, yuvarlak köşeli
kartlar, alt panelde "Stop 5 of 20", ilerleme çubuğu ve 0:56 / 2:02 süreleri,
ortada yuvarlak oynat düğmesi.

**Palet uyuşmuyor.** Bizim Alternatif 2 paletimiz orman/kâğıt/mürekkep/kehribar;
onlarınki beyaz/mavi. İkisini karıştırmak marka kimliğini bozar. Paleti
almıyoruz.

**Alınacak üç fikir** (renk değil, düzen):

1. **Durak sayacı**: "5/20" — bizim bölümlü anlatımda "Bölüm 2/4" olarak
   kullanılabilir. `BolumListesi` başlığına tek satır.
2. **İlerleme çubuğunda başlangıç ve bitiş süresi**: bizde `Slider` var ama
   iki uçta süre yazmıyor. `SesKarti`'ya `0:00` / `2:45` eklemek küçük iş.
3. **Detay başındaki bilgi ızgarası**: "Başlangıç noktası · Diller · Durak ·
   Süre" — bizim nokta detayında konum kartı bunun bir kısmını veriyor;
   `anlatim_suresi_sn` ve bölüm sayısı eklenebilir.

## 6. Şemayı etkilemeyen maddeler

Kullanıcının "iskeleti ve şemayı etkilemeyenleri yapalım" isteğine göre
backlog'un ayrımı:

| Madde | Şema etkisi | Hesap |
|---|---|---|
| 3 — AR karesi yakalama + paylaşım | **yok** (yerel yakalama, mevcut paylaşım yolu) | gerekmez |
| 9 — Paylaşım ekranı tür seçimi | **yok** (arayüz) | gerekmez |
| 4 — Tarih günlüğü | ziyaret tablosu gerekir | gerekir |
| 5 — Kendi rotam | tablolar hazır | gerekir |
| 1, 2, 6, 7, 8 | tablo/uç gerekir | gerekir |

Yani backlog'dan şemasız yapılabilen ikisi: **madde 3 ve madde 9**.

Bunlara ek olarak daha önceki 13 maddelik listeden şemasız kalanlar:
`0.17.0-gps.apk` kurulumu ve saha ölçümü, "Çevremde" şeridi (arayüz), E2 kamera
açısı (veri), 56 fotoğrafsız nokta (veri), 110 noktaya anlatım (veri),
`dis_icerik` genişletmesi (veri), `utm` parametre temizliği (veri).

## 7. Öneri

Sıra: **madde 3 (AR karesi yakalama) → madde 9 (paylaşım ekranı) → saha
testi**. İlk ikisi şemaya dokunmuyor, hesap istemiyor, mevcut kodu yeniden
kullanıyor.

`son_kontrol` sütunu ve `NOKTA_OLAY` ara tablosu **şema değişikliği** olduğu
için bu turda yapılmıyor; kullanıcı kararı bekliyor.
