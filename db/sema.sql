-- I Like History — PostGIS şeması
-- Kaynak: docs/veri-modeli.md (27.12.2026), youtube_ref tablosu eklenerek güncellendi.
-- Çalıştırma: psql -v ON_ERROR_STOP=1 -f db/sema.sql
-- Tamamı tek işlemde: hata olursa hiçbir tablo kalmaz.

BEGIN;

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Tarihî nokta ────────────────────────────────────────────────
CREATE TABLE nokta (
    id                    uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    slug                  text UNIQUE NOT NULL,
    ad                    text NOT NULL,
    konum                 geography(Point, 4326) NOT NULL,
    etkilesim_yari_capi_m integer NOT NULL DEFAULT 150
                          CHECK (etkilesim_yari_capi_m BETWEEN 10 AND 5000),
    arac_yari_capi_m      integer NOT NULL DEFAULT 500
                          CHECK (arac_yari_capi_m BETWEEN 10 AND 5000),
    kategori              text NOT NULL,
    donem                 text,
    sehir                 text NOT NULL,
    ilce                  text,
    ulke                  text NOT NULL DEFAULT 'TR',
    osm_kimlik            text UNIQUE,          -- "node/12345", "way/678"
    aktif                 boolean NOT NULL DEFAULT true,
    olusturma_at          timestamptz NOT NULL DEFAULT now(),
    guncelleme_at         timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX nokta_konum_gix ON nokta USING GIST (konum);
CREATE INDEX nokta_sehir_idx ON nokta (sehir) WHERE aktif;
CREATE INDEX nokta_kategori_idx ON nokta (kategori) WHERE aktif;

-- ── Tarihî içerik (dil başına bir satır) ────────────────────────
CREATE TABLE icerik (
    id                 uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id           uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    dil                text NOT NULL DEFAULT 'tr',
    baslik             text NOT NULL,
    ozet               text,
    aciklama           text NOT NULL,
    onemli_olaylar     text[],
    anlatim_suresi_sn  integer,
    yayin_durumu       text NOT NULL DEFAULT 'taslak'
                       CHECK (yayin_durumu IN ('taslak','dogrulama','yayinda','arsiv')),
    dogrulayan         text,
    dogrulama_at       timestamptz,
    UNIQUE (nokta_id, dil),
    -- Yayına çıkmak için doğrulayan ve tarih zorunlu
    CONSTRAINT yayinda_dogrulama_zorunlu CHECK (
        yayin_durumu <> 'yayinda'
        OR (dogrulayan IS NOT NULL AND dogrulama_at IS NOT NULL)
    )
);
CREATE INDEX icerik_yayin_idx ON icerik (yayin_durumu) WHERE yayin_durumu = 'yayinda';

-- ── Kaynak (doğrulanmış içerik için zorunlu) ────────────────────
CREATE TABLE kaynak (
    id         uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    icerik_id  uuid NOT NULL REFERENCES icerik(id) ON DELETE CASCADE,
    tur        text NOT NULL
               CHECK (tur IN ('kitap','makale','arsiv_belgesi','kurum_envanteri','website','sozlu_tarih')),
    kurum      text NOT NULL,       -- yazar veya kurum (eski ad: kuresel)
    baslik     text NOT NULL,
    yil        integer CHECK (yil IS NULL OR yil BETWEEN 1000 AND 2100),
    url        text,
    sayfa      text,
    bagimsiz   boolean NOT NULL DEFAULT true,   -- iki sayfa aynı kaynaktan kopyalandıysa false
    olusturma_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX kaynak_icerik_idx ON kaynak (icerik_id);

-- ── Medya ───────────────────────────────────────────────────────
CREATE TABLE medya (
    id           uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id     uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    tur          text NOT NULL CHECK (tur IN ('foto','ses','video','belge','ar_model')),
    dosya_yolu   text NOT NULL,
    cekim_at     timestamptz,
    cekim_konum  geography(Point, 4326),
    kamera_yonu  numeric(5,2) CHECK (kamera_yonu IS NULL OR kamera_yonu BETWEEN 0 AND 360),
    lisans       text NOT NULL
                 CHECK (lisans IN ('cc0','cc_by','cc_by_sa','cc_by_nc','cc_by_nd',
                                   'kamu_mali','kurum_izni','telifli','bilinmiyor')),
    lisans_surum text,
    lisans_metni text NOT NULL,
    lisans_url   text,
    kaynak_url   text,
    yukleyen     text,
    olusturma_at timestamptz NOT NULL DEFAULT now(),
    -- Telifli ve bilinmiyor dışındaki lisanslarda künye bağlantısı aranır
    CONSTRAINT medya_lisans_url_zorunlu CHECK (
        lisans IN ('telifli','bilinmiyor') OR lisans_url IS NOT NULL
    )
);
CREATE INDEX medya_nokta_idx ON medya (nokta_id);
CREATE INDEX medya_tur_idx ON medya (tur);

-- ── YouTube başvurusu (yalnız gömme) ────────────────────────────
CREATE TABLE youtube_ref (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id    uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    video_id    text NOT NULL CHECK (video_id ~ '^[A-Za-z0-9_-]{11}$'),
    baslik      text NOT NULL,
    kanal       text,
    yil         integer,
    donem       text,
    dogrulandi  boolean NOT NULL DEFAULT false,
    UNIQUE (nokta_id, video_id)
);
CREATE INDEX youtube_ref_nokta_idx ON youtube_ref (nokta_id);

-- ── Tarihî kişi ─────────────────────────────────────────────────
CREATE TABLE kisi (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    slug        text UNIQUE NOT NULL,
    ad          text NOT NULL,
    dogum_yil   integer CHECK (dogum_yil IS NULL OR dogum_yil BETWEEN -3000 AND 2100),
    olum_yil    integer CHECK (olum_yil IS NULL OR olum_yil BETWEEN -3000 AND 2100),
    biyografi   text,
    kaynak_id   uuid REFERENCES kaynak(id) ON DELETE SET NULL,
    yayin_durumu text NOT NULL DEFAULT 'taslak'
                CHECK (yayin_durumu IN ('taslak','dogrulama','yayinda','arsiv')),
    dogrulayan  text,
    dogrulama_at timestamptz,
    -- Kişi de içerik gibi doğrulanmadan yayına girmez (B3)
    CONSTRAINT kisi_yayinda_dogrulama_zorunlu CHECK (
        yayin_durumu <> 'yayinda'
        OR (dogrulayan IS NOT NULL AND dogrulama_at IS NOT NULL)
    ),
    CONSTRAINT kisi_yil_sirasi CHECK (
        dogum_yil IS NULL OR olum_yil IS NULL OR olum_yil >= dogum_yil
    )
);

CREATE TABLE kisi_nokta (
    kisi_id   uuid NOT NULL REFERENCES kisi(id) ON DELETE CASCADE,
    nokta_id  uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    iliski    text NOT NULL
              CHECK (iliski IN ('dogdu','yasadigi','yaptirdigi','defnedildigi',
                                'eser_biraktigi','ad_verdigi')),
    PRIMARY KEY (kisi_id, nokta_id, iliski)
);
CREATE INDEX kisi_nokta_nokta_idx ON kisi_nokta (nokta_id);

-- ── Ziyaret ve olay kaydı ───────────────────────────────────────
CREATE TABLE olay (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id    uuid REFERENCES nokta(id) ON DELETE CASCADE,
    kisi_id     uuid REFERENCES kisi(id) ON DELETE SET NULL,
    baslik      text NOT NULL,
    tarih_metin text,           -- "MÖ 25", "1330", "1920 sonbaharı"
    tarih_yil   integer,        -- sıralama için kaba yıl
    aciklama    text,
    kaynak_id   uuid REFERENCES kaynak(id) ON DELETE SET NULL,
    olusturma_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX olay_nokta_idx ON olay (nokta_id);
CREATE INDEX olay_yil_idx ON olay (tarih_yil);

-- ── Mimari dönüşüm ──────────────────────────────────────────────
CREATE TABLE mimari_donusum (
    id          uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id    uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    tur         text NOT NULL
                CHECK (tur IN ('insa','ekleme','yikim','restorasyon','kullanim_degisikligi')),
    yil         integer CHECK (yil IS NULL OR yil BETWEEN -3000 AND 2100),
    aciklama    text NOT NULL CHECK (length(btrim(aciklama)) > 0),
    kaynak_id   uuid REFERENCES kaynak(id) ON DELETE SET NULL,
    medya_id    uuid REFERENCES medya(id) ON DELETE SET NULL
);
CREATE INDEX mimari_donusum_nokta_idx ON mimari_donusum (nokta_id);
CREATE INDEX mimari_donusum_yil_idx ON mimari_donusum (yil);

-- ── Güncelleme zamanı tetikleyicisi ─────────────────────────────
CREATE OR REPLACE FUNCTION nokta_guncelleme_at() RETURNS trigger AS $$
BEGIN
    NEW.guncelleme_at := now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER nokta_guncelleme_trg
    BEFORE UPDATE ON nokta
    FOR EACH ROW EXECUTE FUNCTION nokta_guncelleme_at();

-- ── Yakınlık sorgusu için yardımcı görünüm ──────────────────────
CREATE VIEW yayindaki_nokta AS
SELECT n.id, n.slug, n.ad, n.konum, n.kategori, n.donem, n.sehir, n.ilce,
       n.etkilesim_yari_capi_m, n.arac_yari_capi_m,
       i.baslik, i.ozet, i.aciklama
FROM nokta n
JOIN icerik i ON i.nokta_id = n.id AND i.dil = 'tr' AND i.yayin_durumu = 'yayinda'
WHERE n.aktif;

COMMIT;
