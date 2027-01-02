-- Bölümlü anlatımın `aciklama` alanını bölümlerden geri kurar (2 Ocak 2027)
--
-- Neden: `db/icerik_uygula.py` KURATOR'deki kısa `aciklama` metnini yazar.
-- 30 noktada uzun metin `db/icerik_uzun.py` ile yazılmıştı ve `bolumler`
-- alanına bölünmüştü; betik çalışınca `aciklama` kısa metne düştü, bölümler
-- yerinde kaldı. Sonuç: `aciklama` ile bölümlerin birleşimi uyuşmuyor
-- (30/30 satır). `test_detay_bolumler` bunu yakaladı.
--
-- Bu göç `aciklama`yı bölümlerin birleşiminden yeniden kurar. Bölümlere
-- dokunmaz; yalnız 30 satırı etkiler.
--
-- Yedek: session-home/kizilay-aciklama-yedek.json
-- Geri alma: db/bolum_aciklama_geri.sql

SET client_encoding = 'UTF8';

BEGIN;

UPDATE icerik i
SET aciklama = (
        SELECT string_agg(b->>'metin', ' ' ORDER BY (b->>'sira')::int)
        FROM jsonb_array_elements(i.bolumler) b
    )
WHERE i.bolumler IS NOT NULL
  AND jsonb_array_length(i.bolumler) > 0;

COMMIT;
