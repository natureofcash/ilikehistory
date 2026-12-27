# I Like History

**Geçtiğin her yerin bir hikâyesi var.**

Konum tabanlı tarih ve kültür keşif platformu. Kullanıcı bir tarihî noktaya
yaklaştığında uygulama bildirim gönderir; kullanıcı isterse o yerin hikâyesini
okur ya da dinler. Anlatım fotoğraf, belge, video ve canlandırmalarla
desteklenir.

Pilot: **Ankara**, iki ilçe (Çankaya + Altındağ), yalnız Türkçe.

## Durum

| | |
|---|---|
| Sürüm | `0.9.0+9` |
| Nokta | **150** (Çankaya 95, Altındağ 40, elle 15) |
| Anlatım | **40** noktada — 30 yayında, 10 doğrulamada |
| Fotoğraf künyesi | **106** satır, 75 noktada |
| Testler | `flutter test` **43/43** · `pytest` **92/92** |
| Kabul tablosu | **19 ✅ · 3 🟡 · 22 ⬜** (44 madde) |
| Release APK | 49,5 MB, `com.ilikehistory.app`, debug anahtarıyla imzalı |

Yol haritası ve açık maddeler: `docs/kabul-tablosu-20261227.md`.
Nerede kalındığı: `docs/durum-20261227.md`.

## Depo düzeni

```
app/            Flutter uygulaması (Android hedefi)
  lib/          ekranlar, servisler, modeller, bileşenler
  test/         43 test
  assets/data/  noktalar.json — gömülü veri seti (sürüm 13)
server/         FastAPI okuma API'si + yönetim paneli
  app/          main.py, sorgular.py, semalar.py, veritabani.py
  app/sablonlar/ 9 Jinja2 şablonu
  tests/        92 test
db/             PostGIS şeması, göçler, tohum ve içerik betikleri
docs/           plan, veri modeli, kabul tablosu, durum belgeleri
```

## Yığın

| Katman | Seçim | Neden |
|---|---|---|
| İstemci | Flutter / Dart | Tek dil, arka plan konum ve geofence eklentileri olgun |
| Sunucu | FastAPI + uvicorn | Küçük okuma API'si, Swagger hazır |
| Veritabanı | PostgreSQL 17 + PostGIS 3.7 | Konum sorguları GIST indeksiyle |
| Yönetim | Jinja2, sunucu tarafı HTML | Ayrı ön yüz derlemesi yok |
| Harita | `flutter_map` + OpenStreetMap | API anahtarı gerekmez |
| Ses | `just_audio` | Onay kapısı uygulama katmanında |

PostGIS taşınabilir kurulum: `C:/pg` ikili, `C:/pgdata` veri, port **5433**.
Ayrıntı: `docs/postgis-kurulumu-20261227.md`.

## Çalıştırma

### Uygulama

```sh
cd app
C:/Users/Kıvanç/tools/fl test
C:/Users/Kıvanç/tools/fl build apk --debug
```

`JAVA_HOME=C:/Users/Kıvanç/tools/jdk-17.0.21.1+2`,
`ANDROID_HOME=C:/Android/sdk` ayarlanmalı. SDK `C:/flutter` altında: yolunda
Türkçe karakter olan dizinde shader derleyici bozuluyor.

### Sunucu

```sh
cd server
.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8099
.venv/Scripts/python.exe -m pytest tests -q
```

- API: `http://127.0.0.1:8099/docs`
- Yönetim: `http://127.0.0.1:8099/yonetim`

### Veritabanı

```sh
cd C:/pg
./bin/postgres.exe -D C:/pgdata -p 5433 &
./bin/psql.exe -h 127.0.0.1 -p 5433 -U postgres -d ilikehistory
```

## API uçları

**JSON (10):** `/saglik` · `/noktalar` · `/noktalar/{slug}` · `/yakin` ·
`/kategoriler` · `/kisiler` · `/kisiler/{slug}` · `/noktalar/{slug}/kisiler` ·
`/noktalar/{slug}/mimari` · `/noktalar/{slug}/medya`

**Yönetim (17):** nokta listesi ve detayı · doğrulama kuyruğu (medya + kaynak) ·
kişi listesi, yeni, detay, kişi-nokta bağı · medya yükleme ve silme · yayın
panosu (tekli + toplu) · ses panosu ve süre yazma.

## Kurallar

- **Doğrulanmamış tarihî bilgi yayına girmez.** Kaynağı gösterilemeyen bilgi
  içeriğe yazılmaz; yazılabiliyorsa `kaynak_dogrulanmali` işareti alır.
- **Tarihî gerçek ile tahmin ayrı işaretlenir.**
- **Onaysız ses oynatılmaz** — DB kısıtı ile uygulama kapısı aynı kuralı tutar.
- **Yayın durumu kapalı küme**: `taslak | dogrulama | yayinda | arsiv`.

Katkı için: `CONTRIBUTING.md`. Lisans: `LICENSE` (kod MIT, içerik ayrı).

## Kaynak

Kullanıcının tanıtım dokümanı `G:/ilikehistory.rtf` (55.265 bayt); düz metin
çıkarımı `docs/kaynak-metin.md`. Ana proje planı:
`docs/ana-proje-plani-metin.md` kopyası.
