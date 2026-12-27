-- I Like History — B3, B4, B5 göçü
--
-- Amaç: kisi, kisi_nokta, mimari_donusum, medya tablolarını yeni kısıtlarla
-- yeniden kurmak. Dört tablo da göç anında BOŞ (0 satır); veri kaybı yok.
-- nokta, icerik, kaynak, olay, youtube_ref tablolarına dokunulmaz.
--
-- Çalıştırma:
--   psql -v ON_ERROR_STOP=1 -d ilikehistory -f db/goc_b3_b4_b5.sql

BEGIN;

-- Bağımlı nesneler önce düşer (hepsi boş).
DROP TABLE IF EXISTS mimari_donusum CASCADE;
DROP TABLE IF EXISTS kisi_nokta CASCADE;
DROP TABLE IF EXISTS kisi CASCADE;
DROP TABLE IF EXISTS medya CASCADE;

-- ── B5: Medya ve lisans ────────────────────────────────────────
CREATE TABLE medya (
    id           uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    nokta_id     uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    tur          text NOT NULL CHECK (tur IN ('foto','ses','video','belge','ar_model')),
    dosya_yolu   text NOT NULL,
    cekim_at     timestamptz,
    cekim_konum  geography(Point, 4326),
    kamera_yonu  numeric(5,2) CHECK (kamera_yonu IS NULL OR kamera_yonu BETWEEN 0 AND 360),
    -- Lisans türü kapalı küme; metin zorunlu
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

-- ── B3: Tarihî kişi ve ziyaret ─────────────────────────────────
CREATE TABLE kisi (
    id           uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    slug         text UNIQUE NOT NULL,
    ad           text NOT NULL,
    dogum_yil    integer CHECK (dogum_yil IS NULL OR dogum_yil BETWEEN -3000 AND 2100),
    olum_yil     integer CHECK (olum_yil IS NULL OR olum_yil BETWEEN -3000 AND 2100),
    biyografi    text,
    kaynak_id    uuid REFERENCES kaynak(id) ON DELETE SET NULL,
    yayin_durumu text NOT NULL DEFAULT 'taslak'
                 CHECK (yayin_durumu IN ('taslak','dogrulama','yayinda','arsiv')),
    dogrulayan   text,
    dogrulama_at timestamptz,
    -- Kişi de içerik gibi doğrulanmadan yayına girmez
    CONSTRAINT kisi_yayinda_dogrulama_zorunlu CHECK (
        yayin_durumu <> 'yayinda'
        OR (dogrulayan IS NOT NULL AND dogrulama_at IS NOT NULL)
    ),
    CONSTRAINT kisi_yil_sirasi CHECK (
        dogum_yil IS NULL OR olum_yil IS NULL OR olum_yil >= dogum_yil
    )
);
CREATE INDEX kisi_yayin_idx ON kisi (yayin_durumu) WHERE yayin_durumu = 'yayinda';

CREATE TABLE kisi_nokta (
    kisi_id   uuid NOT NULL REFERENCES kisi(id) ON DELETE CASCADE,
    nokta_id  uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    iliski    text NOT NULL
              CHECK (iliski IN ('dogdu','yasadigi','yaptirdigi','defnedildigi',
                                'eser_biraktigi','ad_verdigi')),
    PRIMARY KEY (kisi_id, nokta_id, iliski)
);
CREATE INDEX kisi_nokta_nokta_idx ON kisi_nokta (nokta_id);

-- ── B4: Mimari dönüşüm geçmişi ─────────────────────────────────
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

COMMIT;
