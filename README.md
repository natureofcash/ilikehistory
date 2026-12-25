# I Like History

**Geçtiğin her yerin bir hikâyesi var.**

Konum tabanlı akıllı tarih ve kültür keşif platformu. Kullanıcı bir tarihî noktaya
yaklaştığında uygulama bildirim gönderir, kullanıcı isterse o yerin hikâyesini
sesli anlatımla dinler; fotoğraf, belge, video ve canlandırmalarla desteklenir.

## Bu depo neyin nesi

I Like History, MezatVitrini'den **tamamen ayrı** bir projedir. Kendi deposu, kendi
sunucusu, kendi alan adı, kendi veritabanı. MezatVitrini koduyla hiçbir dosya,
şablon, oturum veya veritabanı paylaşmaz.

| | MezatVitrini | I Like History |
|---|---|---|
| Depo | `tespih_store` | `ilikehistory` (bu depo) |
| Yığın | Flask + SQLite | FastAPI + PostgreSQL/PostGIS |
| İstemci | Tarayıcı | Flutter (Android + iOS) |
| Alan adı | mezatvitrini.com | ayrı alan adı (belirlenecek) |

## Durum

Planlama aşaması. Kod yok. Belgeler `docs/` altında.

## Uygulama

Android uygulaması `app/` altında (Flutter). Derlenmedi: bu makinede Flutter ve
Android SDK kurulu değil. Ayrıntı: `app/README.md`.

## Belgeler

- `docs/proje-karti.md` — fikir, üç mod, mimari, MVP, aşamalar, gelir modeli, riskler
- `docs/veri-modeli.md` — tablolar, PostGIS kolonları, çok dilli içerik ayrımı
- `docs/icerik-plani.md` — ilk şehir **Ankara**, aday nokta listesi, doğrulama ve kaynak kuralları
- `docs/anlatim-uretim-plani.md` — yazılı + sesli anlatım: tek kaynak metin, TTS kademeleri, ses dosyası kuralları

## Kaynak

Kullanıcının tanıtım dokümanı: `G:/ilikehistory.rtf` (RTF, 55.265 bayt).
Düz metin çıkarımı: `docs/kaynak-metin.md`.

## Kural

Yapay zekâ ile üretilen tarihî anlatımlar **doğrulanmadan yayımlanmaz**.
Tarihî gerçekler ile tahminler ayrı işaretlenir. Kaynağı gösterilemeyen bilgi
içeriğe girmez.
