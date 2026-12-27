# PostGIS kurulumu — 27.12.2026

Çalışan veritabanı: **PostgreSQL 17.6 + PostGIS 3.7**, port **5433**, veritabanı `ilikehistory`.

## Nerede

| Bileşen | Yol |
|---|---|
| PostgreSQL ikili dosyaları | `C:/pg` (EDB binaries, kurulum gerektirmedi) |
| Veri dizini | `C:/pgdata` |
| Sunucu günlüğü | `C:/pgdata/sunucu.log` |
| Şema | `db/sema.sql` |
| Tohum | `db/tohum.sql` (üretici: `db/tohum_uret.py`) |

**Neden `C:/pg`:** `C:/Users/Kıvanç/...` yolundaki `ı` harfi `initdb`'yi
`invalid byte sequence for encoding "UTF8": 0xfd` ile düşürüyordu. Türkçe karakter
içermeyen bir yola taşındı. Aynı sebep Android SDK ve Flutter için de geçerliydi.

## Başlatma

```sh
cd C:/pg
./bin/postgres.exe -D C:/pgdata -p 5433 > C:/pgdata/sunucu.log 2>&1 &
./bin/pg_isready.exe -h 127.0.0.1 -p 5433
```

`pg_ctl start` bu makinede çalışmadı: alt süreçler
`exception 0xC0000142` ile düşüyordu. `postgres.exe` doğrudan çalıştırıldığında
sorunsuz açılıyor, bu yüzden arka planda öyle başlatılıyor.

## Bağlantı

```sh
cd C:/pg
./bin/psql.exe -h 127.0.0.1 -p 5433 -U postgres -d ilikehistory
```

Kimlik doğrulama `trust` (yerel bağlantı, parola yok). Yalnız `127.0.0.1` dinleniyor.

## Şemayı ve tohumu yükleme

```sh
./bin/psql.exe -h 127.0.0.1 -p 5433 -U postgres -d ilikehistory -v ON_ERROR_STOP=1 -f db/sema.sql
python db/tohum_uret.py
./bin/psql.exe -h 127.0.0.1 -p 5433 -U postgres -d ilikehistory -v ON_ERROR_STOP=1 -f db/tohum.sql
```

## Doğrulanan sonuçlar

| Ölçüm | Sonuç |
|---|---|
| `postgis_version()` | `3.7 USE_GEOS=1 USE_PROJ=1 USE_STATS=1` |
| `nokta` satır sayısı | **150** |
| `SELECT count(*) FROM pg_tables` (public) | 10 tablo (9 uygulama + `spatial_ref_sys`) |
| Kale merkezinden 1 km içindeki nokta | **53** |
| Sorgu planı | `Index Scan using nokta_konum_gix` — GIST indeksi kullanılıyor |
| Sorgu süresi | 11,097 ms (150 satır, soğuk önbellek) |
| `yayinda_dogrulama_zorunlu` kısıtı | Doğrulayansız `yayinda` reddedildi ✔ |
| `youtube_ref_video_id_check` kısıtı | 11 karakterden kısa `video_id` reddedildi ✔ |

## PostGIS DLL sorunu ve çözümü

PostGIS paketi EDB'nin PostgreSQL'iyle aynı DLL'leri farklı sürümlerde getiriyor.
`CREATE EXTENSION postgis` sürekli `could not load library "postgis-3.dll": unknown error 126`
veriyordu. Kök neden: PostGIS'in `libcurl.dll`'i EDB'nin `libcurl.dll`'inin üzerine
yazılmıştı ve EDB'nin `libssl`/`libcrypto` sürümüyle uyuşmuyordu.

Çözüm: EDB arşivinden (`pg.zip`) özgün `libcurl.dll`, `libwinpthread-1.dll`,
`libstdc++-6.dll`, `libgcc_s_seh-1.dll` geri kondu; PostGIS'in kendi
`libgeos`, `libproj_9`, `libprotobuf-c-1`, `libxml2-2`, `libtiff-6`, `libsqlite3-0`,
`libzstd`, `liblzma-5`, `zlib1` DLL'leri `C:/pg/bin` içinde bırakıldı. Sonrasında
eklenti yüklendi.

**Not:** Bu DLL düzeni elle kurulmuş bir düzendir; `C:/pg` silinirse yeniden
kurulması gerekir. Kalıcı çözüm Docker imajı (`postgis/postgis:17-3.5`) olurdu,
ama bu makinede Docker kurulu değil.
