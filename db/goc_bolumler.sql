-- 1+2+3: bölümlü anlatım — şema göçü
--
-- `icerik.bolumler`  : metnin başlıklı dilimleri (jsonb dizi)
-- `medya.bolum_sira` : ses kaydının hangi bölüme ait olduğu (0 tabanlı)
-- `medya.bolum_baslik`: bölüm başlığının ses satırında kopyası
--
-- Tek kaynak metin kuralı korunur: `aciklama` tam metindir, `bolumler`
-- onun dilimleridir; `db/icerik_uygula.py` birleşimin `aciklama`'ya birebir
-- eşit olduğunu doğrular. Ses her bölümden ayrı üretilir, ayrı yazılmış
-- ikinci bir metin yoktur.
--
-- Geri alma: db/goc_bolumler_geri.sql

BEGIN;

SET client_encoding = 'UTF8';

ALTER TABLE icerik
    ADD COLUMN IF NOT EXISTS bolumler jsonb;

ALTER TABLE medya
    ADD COLUMN IF NOT EXISTS bolum_sira integer,
    ADD COLUMN IF NOT EXISTS bolum_baslik text,
    ADD COLUMN IF NOT EXISTS sure_sn integer;

-- bolumler ya NULL ya da en az 2 elemanlı dizi; her eleman
-- {"baslik": ..., "metin": ...} biçiminde ve ikisi de dolu olmalı.
-- CHECK içinde alt sorgu kullanılamadığı için doğrulama IMMUTABLE
-- fonksiyonda; kısıt fonksiyonu çağırır.
CREATE OR REPLACE FUNCTION icerik_bolumler_gecerli(b jsonb)
RETURNS boolean
LANGUAGE sql
IMMUTABLE
AS $$
    SELECT b IS NULL OR (
        jsonb_typeof(b) = 'array'
        AND jsonb_array_length(b) >= 2
        AND NOT EXISTS (
            SELECT 1
            FROM jsonb_array_elements(b) AS e
            WHERE jsonb_typeof(e) <> 'object'
               OR coalesce(e->>'baslik', '') = ''
               OR coalesce(e->>'metin', '') = ''
        )
    );
$$;

ALTER TABLE icerik
    DROP CONSTRAINT IF EXISTS icerik_bolumler_bicim;
ALTER TABLE icerik
    ADD CONSTRAINT icerik_bolumler_bicim CHECK (icerik_bolumler_gecerli(bolumler));

-- Ses satırında bölüm sırası negatif olamaz; sıra varsa başlık da olmalı.
ALTER TABLE medya
    DROP CONSTRAINT IF EXISTS medya_bolum_sira_aralik;
ALTER TABLE medya
    ADD CONSTRAINT medya_bolum_sira_aralik CHECK (
        bolum_sira IS NULL OR bolum_sira >= 0
    );

ALTER TABLE medya
    DROP CONSTRAINT IF EXISTS medya_bolum_baslik_zorunlu;
ALTER TABLE medya
    ADD CONSTRAINT medya_bolum_baslik_zorunlu CHECK (
        bolum_sira IS NULL OR coalesce(bolum_baslik, '') <> ''
    );

-- Ses satırının süresi (saniye). Bölümlü sesde her bölümün kendi süresi;
-- `icerik.anlatim_suresi_sn` bölümlerin toplamıdır.
ALTER TABLE medya
    DROP CONSTRAINT IF EXISTS medya_sure_sn_aralik;
ALTER TABLE medya
    ADD CONSTRAINT medya_sure_sn_aralik CHECK (
        sure_sn IS NULL OR (sure_sn > 0 AND sure_sn <= 3600)
    );

-- Aynı noktada aynı bölüm sırası iki kez olamaz (ses türü için).
CREATE UNIQUE INDEX IF NOT EXISTS medya_ses_bolum_tekil
    ON medya (nokta_id, bolum_sira)
    WHERE tur = 'ses' AND bolum_sira IS NOT NULL;

COMMIT;
