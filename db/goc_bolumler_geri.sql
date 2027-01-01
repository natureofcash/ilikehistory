-- Bölümlü anlatım göçünü geri alır.
--
-- Yalnız `db/goc_bolumler.sql` ile eklenen sütun, kısıt ve indeksi kaldırır.
-- Veri silmez: `bolumler` doluysa önce yedek alın.
--
-- Çalıştırma:
--   cd C:/pg && ./bin/psql.exe -h 127.0.0.1 -p 5433 -U postgres -d ilikehistory -f <bu dosya>

BEGIN;

SET client_encoding = 'UTF8';

DROP INDEX IF EXISTS medya_ses_bolum_tekil;

ALTER TABLE medya DROP CONSTRAINT IF EXISTS medya_bolum_baslik_zorunlu;
ALTER TABLE medya DROP CONSTRAINT IF EXISTS medya_bolum_sira_aralik;
ALTER TABLE medya DROP CONSTRAINT IF EXISTS medya_sure_sn_aralik;
ALTER TABLE icerik DROP CONSTRAINT IF EXISTS icerik_bolumler_bicim;
DROP FUNCTION IF EXISTS icerik_bolumler_gecerli(jsonb);

ALTER TABLE medya
    DROP COLUMN IF EXISTS sure_sn,
    DROP COLUMN IF EXISTS bolum_baslik,
    DROP COLUMN IF EXISTS bolum_sira;

ALTER TABLE icerik DROP COLUMN IF EXISTS bolumler;

COMMIT;
