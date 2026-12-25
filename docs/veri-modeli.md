# I Like History — Veri Modeli Taslağı

> Sürüm: 25 Aralık 2026 · PostgreSQL 16 + PostGIS 3 · Taslak, kod yok.

## İlkeler

1. **Konum verisi hassas veridir.** Değerlendirme mümkün olduğunca cihazda yapılır;
   sunucuya sürekli konum akıtılmaz.
2. **Çok dillilik ayrı tabloda.** Bir noktanın bir kaydı, anlatımın dili kadar kaydı olur.
3. **Medya içerikten ayrı.** Aynı ses/foto birden çok içerik kaydında kullanılabilir.
4. **Yayın durumu her içerikte.** `taslak → dogrulama → yayinda → arsiv`.
5. **Kaynak zorunlu.** Doğrulanmış içerikte en az bir kaynak satırı bulunur.

## Şema

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Tarihî nokta ────────────────────────────────────────────────
CREATE TABLE nokta (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    slug            text UNIQUE NOT NULL,
    ad              text NOT NULL,
    konum           geography(Point, 4326) NOT NULL,
    etkilesim_yari_capi_m  integer NOT NULL DEFAULT 150,   -- yürüyüş varsayılanı
    arac_yari_capi_m       integer NOT NULL DEFAULT 500,   -- araç varsayılanı
    kategori        text NOT NULL,        -- cami, kopru, han, meydan, muze, antik_kent…
    donem           text,                 -- Roma, Bizans, Selçuklu, Osmanlı, Cumhuriyet
    sehir           text NOT NULL,
    ulke            text NOT NULL DEFAULT 'TR',
    aktif           boolean NOT NULL DEFAULT true,
    olusturma_at    timestamptz NOT NULL DEFAULT now(),
    guncelleme_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX nokta_konum_gix ON nokta USING GIST (konum);
CREATE INDEX nokta_sehir_idx ON nokta (sehir) WHERE aktif;

-- ── Tarihî içerik (dil başına bir satır) ────────────────────────
CREATE TABLE icerik (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id        uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    dil             text NOT NULL DEFAULT 'tr',   -- tr, en, …
    baslik          text NOT NULL,
    ozet            text,                          -- 1-2 cümle, bildirim metni
    aciklama        text NOT NULL,
    onemli_olaylar  text[],
    anlatim_suresi_sn integer,                     -- 30-60 / 120-180 / 300-600
    yayin_durumu    text NOT NULL DEFAULT 'taslak'
                    CHECK (yayin_durumu IN ('taslak','dogrulama','yayinda','arsiv')),
    dogrulayan      text,                          -- uzman/editoryal denetçi
    dogrulama_at    timestamptz,
    UNIQUE (nokta_id, dil)
);
CREATE INDEX icerik_yayin_idx ON icerik (yayin_durumu) WHERE yayin_durumu = 'yayinda';

-- ── Kaynak (doğrulanmış içerik için zorunlu) ────────────────────
CREATE TABLE kaynak (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    icerik_id       uuid NOT NULL REFERENCES icerik(id) ON DELETE CASCADE,
    tur             text NOT NULL,       -- kitap, makale, arsiv_belgesi, kurum_envanteri, website
    kuresel         text NOT NULL,       -- yazar/kurum
    baslik          text NOT NULL,
    yil             integer,
    url             text,
    sayfa           text
);

-- ── Medya ───────────────────────────────────────────────────────
CREATE TABLE medya (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id        uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    tur             text NOT NULL CHECK (tur IN ('foto','ses','video','belge','ar_model')),
    dosya_yolu      text NOT NULL,        -- nesne depolama anahtarı
    mime            text NOT NULL,
    boyut_bayt      bigint,
    sure_sn         integer,              -- ses/video
    dil             text,                 -- seslendirme dili
    kaynak_kurum    text,                 -- arşiv/ajans adı
    lisans          text,
    sira            integer NOT NULL DEFAULT 0
);
CREATE INDEX medya_nokta_idx ON medya (nokta_id, tur, sira);

-- ── Kullanıcı (cihaz merkezli, minimal) ─────────────────────────
CREATE TABLE kullanici (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    cihaz_anahtari  text UNIQUE,          -- anonim cihaz kimliği
    eposta          text UNIQUE,
    dil             text NOT NULL DEFAULT 'tr',
    ses_tercihi     text DEFAULT 'standart',   -- kisa | standart | ayrintili
    olusturma_at    timestamptz NOT NULL DEFAULT now(),
    silme_talep_at  timestamptz
);

-- ── İndirilen bölge paketi ──────────────────────────────────────
CREATE TABLE bolge_paketi (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    sehir           text NOT NULL,
    surum           text NOT NULL,
    boyut_bayt      bigint NOT NULL,
    dosya_yolu      text NOT NULL,
    yayin_at        timestamptz NOT NULL DEFAULT now(),
    UNIQUE (sehir, surum)
);

-- ── Keşif geçmişi (cihazda tutulur; sunucuda yalnız istenirse) ──
CREATE TABLE kesif (
    id              bigserial PRIMARY KEY,
    kullanici_id    uuid NOT NULL REFERENCES kullanici(id) ON DELETE CASCADE,
    nokta_id        uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    ilk_kesif_at    timestamptz NOT NULL DEFAULT now(),
    dinleme_sn      integer NOT NULL DEFAULT 0,
    favori          boolean NOT NULL DEFAULT false,
    UNIQUE (kullanici_id, nokta_id)
);

-- ── Bildirim tekrarını engelleme ────────────────────────────────
CREATE TABLE bildirim_kaydi (
    kullanici_id    uuid NOT NULL REFERENCES kullanici(id) ON DELETE CASCADE,
    nokta_id        uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    son_bildirim_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (kullanici_id, nokta_id)
);
```

## Sorgu örnekleri

Yakındaki noktalar (yürüyüş, 200 m):

```sql
SELECT n.id, n.ad, n.kategori, i.ozet,
       ST_Distance(n.konum, ST_MakePoint(:lon, :lat)::geography) AS mesafe_m
FROM nokta n
JOIN icerik i ON i.nokta_id = n.id AND i.dil = :dil AND i.yayin_durumu = 'yayinda'
WHERE n.aktif
  AND ST_DWithin(n.konum, ST_MakePoint(:lon, :lat)::geography, 200)
ORDER BY mesafe_m
LIMIT 20;
```

Bildirim gönderilecekler (son 24 saatte bildirilmemiş):

```sql
SELECT n.id, n.ad
FROM nokta n
LEFT JOIN bildirim_kaydi b
       ON b.nokta_id = n.id AND b.kullanici_id = :kullanici
WHERE n.aktif
  AND ST_DWithin(n.konum, ST_MakePoint(:lon, :lat)::geography, n.etkilesim_yari_capi_m)
  AND (b.son_bildirim_at IS NULL OR b.son_bildirim_at < now() - interval '24 hours');
```

## Notlar

- `geography(Point,4326)` seçildi: mesafe metre cinsinden doğru çıkar, coğrafi
  hesaplarda projeksiyon derdi olmaz.
- `kesif` ve `bildirim_kaydi` büyür; 12 aydan eski satırlar arşive taşınır.
- Kullanıcı silme talebinde `kullanici` satırı silinir; `kesif` ve `bildirim_kaydi`
  cascade ile gider.
- Çok dilli içerik `icerik` tablosunda; `nokta` dile bağlı değil.
