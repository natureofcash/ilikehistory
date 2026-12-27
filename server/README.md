# I Like History API

Nokta verisini PostgreSQL + PostGIS üzerinden okuyan FastAPI servisi.
Yalnız okuma uçları vardır; yazma uçları henüz yok.

## Kurulum

```sh
cd server
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

## Çalıştırma

Veritabanı ayakta olmalı (`docs/postgis-kurulumu-20261227.md`).

```sh
cd server
.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8099
```

- Swagger: <http://127.0.0.1:8099/docs>
- OpenAPI: <http://127.0.0.1:8099/openapi.json>

## Uçlar

| Uç | Ne yapar |
|---|---|
| `GET /saglik` | Servis + veritabanı + PostGIS sürümü + nokta sayısı |
| `GET /noktalar` | Süzgeçli, sayfalanmış liste (`limit`, `offset`, `kategori`, `ilce`, `sehir`, `arama`) |
| `GET /noktalar/{slug}` | Tek nokta, açıklaması ve YouTube referansıyla |
| `GET /yakin` | Merkeze yarıçap içindeki noktalar, yakından uzağa (`enlem`, `boylam`, `yaricap_m`, `limit`) |
| `GET /kategoriler` | Kategori listesi ve her kategorideki nokta sayısı |

Sınırlar: `limit` 1–500 (varsayılan 50), `yaricap_m` 1–100 000 (varsayılan 1000),
`enlem` ±90, `boylam` ±180. Sınır dışı istek **422** döner.

## Ayarlar

Ortam değişkenleri `ILH_` önekiyle okunur, `server/.env` dosyasından da yüklenir.

| Değişken | Varsayılan |
|---|---|
| `ILH_DB_HOST` | `127.0.0.1` |
| `ILH_DB_PORT` | `5433` |
| `ILH_DB_ADI` | `ilikehistory` |
| `ILH_DB_KULLANICI` | `postgres` |
| `ILH_DB_SIFRE` | (boş) |
| `ILH_VARSAYILAN_LIMIT` | `50` |
| `ILH_EN_YUKSEK_LIMIT` | `500` |
| `ILH_VARSAYILAN_YARICAP_M` | `1000` |

Parola `.env` içinde tutulur, depoya girmez (`.gitignore`).

## Şema notu

`nokta` tablosunda özet/açıklama sütunu **yok**. Metinler dil bazında `icerik`
tablosunda tutulur; API her okumada `icerik` ile `dil = 'tr'` üzerinden sol birleşim
yapar, böylece içeriği olmayan nokta da listede kalır. `dogrulama` alanı
`icerik.dogrulayan` doluysa `editor`, değilse `kaynak_dogrulanmali` döner.

## Testler

```sh
cd server
.venv/Scripts/python.exe -m pytest tests -q
```

Testler canlı veritabanı ister; ayakta değilse `skip` ile atlanır.
Ölçülen sonuç: **34 test geçti** (27.12.2026).

## Uçlar

| Uç | Ne döner |
|---|---|
| `GET /saglik` | servis, veritabanı, PostGIS sürümü, nokta sayısı |
| `GET /noktalar` | süzgeçli, sayfalanmış nokta listesi |
| `GET /noktalar/{slug}` | tek nokta, açıklama ve YouTube referansı |
| `GET /yakin` | merkeze yarıçap içindeki noktalar, yakından uzağa |
| `GET /kategoriler` | kategori ve nokta sayısı |
| `GET /kisiler` | yayındaki tarihî kişiler, sayfalanmış |
| `GET /kisiler/{slug}` | tek kişi ve bağlı noktaları |
| `GET /noktalar/{slug}/kisiler` | noktaya bağlı kişiler |
| `GET /noktalar/{slug}/mimari` | mimari dönüşüm geçmişi, eskiden yeniye |
| `GET /noktalar/{slug}/medya` | medya ve lisans kayıtları |
| `GET /yonetim` | yönetim listesi (HTML, 25 satır/sayfa, ad-sluq araması) |
| `GET /yonetim/nokta/{slug}` | nokta düzenleme formu (HTML) |
| `POST /yonetim/nokta/{slug}` | formu kaydeder, listeye 303 ile döner |

Alt kaynak uçları (`/kisiler`, `/mimari`, `/medya`) nokta yoksa **404** döner;
nokta varsa ama bağlı kayıt yoksa boş liste `[]` döner.
