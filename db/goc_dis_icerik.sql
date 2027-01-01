-- I Like History — dış içerik göçü: haber, belgesel, araştırma, etkinlik, arşiv
--
-- Amaç: bir tarihî noktaya bağlı DIŞ içeriği (YouTube belgeseli, haber,
-- akademik yayın, etkinlik duyurusu, dijital arşiv) tek tabloda tutmak.
--
-- Neden `kaynak` tablosu genişletilmedi:
--   `kaynak` bir noktanın TARİHÎ İDDİASINI destekleyen kaynaktır
--   (`icerik_id` ile içeriğe bağlı, `bagimsiz` alanı taşır, 49 satır onaylı).
--   Dış içerik ise noktaya doğrudan bağlı, tarihi geçebilen ve ayrı bir
--   yayın akışı olan bir şeydir. İkisini aynı tabloda tutmak, "bu haber
--   noktanın tarihini mi doğruluyor yoksa sadece ilgili mi" sorusunu
--   cevapsız bırakırdı.
--
-- Çalıştırma:
--   cd C:/pg && ./bin/psql.exe -h 127.0.0.1 -p 5433 -U postgres -d ilikehistory -f <bu dosya>

SET client_encoding = 'UTF8';

BEGIN;

CREATE TABLE IF NOT EXISTS dis_icerik (
    id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    nokta_id       uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,

    -- İçeriğin türü. Kapalı küme: yeni tür eklemek göç ister.
    tur            text NOT NULL,

    baslik         text NOT NULL,
    kaynak_ad      text NOT NULL,          -- yayıncı / kanal / kurum
    url            text NOT NULL,
    yayin_at       timestamptz,            -- arşivde bilinmeyebilir
    dil            text NOT NULL DEFAULT 'tr',

    -- C2 ile aynı doğrulama deseni: onaysız dış içerik yayına gitmez.
    dogrulama      text NOT NULL DEFAULT 'bekliyor',
    dogrulayan     text,
    dogrulama_at   timestamptz,
    red_gerekcesi  text,

    olusturma_at   timestamptz NOT NULL DEFAULT now(),
    guncelleme_at  timestamptz NOT NULL DEFAULT now()
);

-- ── kapalı kümeler ────────────────────────────────────────────
ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_tur_kume;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_tur_kume
    CHECK (tur IN ('haber','belgesel','arastirma','etkinlik','arsiv','podcast'));

ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_dogrulama_kume;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_dogrulama_kume
    CHECK (dogrulama IN ('bekliyor','onaylandi','reddedildi'));

-- Onay ve ret bir doğrulayan ister; 'bekliyor' istemez.
ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_dogrulayan_zorunlu;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_dogrulayan_zorunlu
    CHECK (dogrulama = 'bekliyor' OR dogrulayan IS NOT NULL);

-- Ret gerekçesiz olamaz.
ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_red_gerekcesi_zorunlu;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_red_gerekcesi_zorunlu
    CHECK (dogrulama <> 'reddedildi' OR red_gerekcesi IS NOT NULL);

-- Bağlantı http(s) olmalı: göreli yol veya boş metin yazılamaz.
ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_url_http;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_url_http
    CHECK (url ~ '^https?://[^[:space:]]+$');

-- Yayın tarihi gelecekte olamaz (etkinlik duyurusu ileri tarihli olabilir,
-- o yüzden 1 yıl tolerans; geçmiş sınırı 1800).
ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_yayin_at_aralik;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_yayin_at_aralik
    CHECK (
        yayin_at IS NULL
        OR (yayin_at >= TIMESTAMPTZ '1800-01-01'
            AND yayin_at <= now() + INTERVAL '1 year')
    );

-- Dil iki harfli ISO kodu.
ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_dil_bicim;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_dil_bicim
    CHECK (dil ~ '^[a-z]{2}$');

-- Aynı bağlantı aynı noktaya iki kez yazılmaz.
ALTER TABLE dis_icerik DROP CONSTRAINT IF EXISTS dis_icerik_nokta_url_tekil;
ALTER TABLE dis_icerik
    ADD CONSTRAINT dis_icerik_nokta_url_tekil
    UNIQUE (nokta_id, url);

-- ── indeksler ─────────────────────────────────────────────────
-- Nokta detayı "bu noktanın onaylı dış içeriği" diye arıyor.
CREATE INDEX IF NOT EXISTS dis_icerik_nokta_idx
    ON dis_icerik (nokta_id, tur)
    WHERE dogrulama = 'onaylandi';

-- Yönetim kuyruğu.
CREATE INDEX IF NOT EXISTS dis_icerik_dogrulama_idx
    ON dis_icerik (dogrulama, olusturma_at);

COMMIT;

-- Sınama (hepsi hata vermeli):
--   INSERT INTO dis_icerik (nokta_id, tur, baslik, kaynak_ad, url)
--     VALUES ((SELECT id FROM nokta LIMIT 1), 'baska', 'x', 'y', 'https://a.b');
--   -> dis_icerik_tur_kume
--   INSERT INTO dis_icerik (nokta_id, tur, baslik, kaynak_ad, url)
--     VALUES ((SELECT id FROM nokta LIMIT 1), 'haber', 'x', 'y', 'a.b/c');
--   -> dis_icerik_url_http
--   UPDATE dis_icerik SET dogrulama = 'onaylandi';
--   -> dis_icerik_dogrulayan_zorunlu
--   UPDATE dis_icerik SET dogrulama = 'reddedildi', red_gerekcesi = NULL;
--   -> dis_icerik_red_gerekcesi_zorunlu
