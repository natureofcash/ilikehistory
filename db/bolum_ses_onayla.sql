-- Bölümlü ses kayıtlarını onaylar (C2 kapısı).
--
-- `db/ses_uret.py` satırı bilerek `bekliyor` yazar; uygulama onaysız sesi
-- çalmaz. 120 bölüm sesi üretildikten sonra bu dosya onayı verir.
-- Geri alma: session-home/bolum-ses-geri-al.sql
BEGIN;
SET client_encoding = 'UTF8';

UPDATE medya
SET dogrulama = 'onaylandi',
    dogrulayan = 'kivanc',
    dogrulama_at = now(),
    red_gerekcesi = NULL
WHERE tur = 'ses'
  AND bolum_sira IS NOT NULL
  AND dogrulama = 'bekliyor';

SELECT dogrulama, count(*) AS adet
FROM medya
WHERE tur = 'ses' AND bolum_sira IS NOT NULL
GROUP BY dogrulama
ORDER BY dogrulama;

COMMIT;
