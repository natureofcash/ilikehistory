-- 48 bekleyen kaynak künyesini onaylar.
--
-- Kullanıcı 28.12.2026'da "onay" verdi. Kaynakların hepsi küratörlü içerikle
-- birlikte yazıldı (db/icerik_kaynaklar.py KURATOR); 26'sında URL yok, künye
-- kurum + yıl + başlık olarak duruyor. Onay bu künyelerin doğru olduğunu
-- beyan eder; URL'siz satırlar sonradan tamamlanabilir.
--
-- Geri dönüş: session-home/kaynak-geri-al.sql

SET client_encoding = 'UTF8';

BEGIN;

UPDATE kaynak
SET dogrulama = 'onaylandi',
    dogrulayan = 'kivanc',
    dogrulama_at = now(),
    red_gerekcesi = NULL
WHERE dogrulama = 'bekliyor';

COMMIT;

SELECT dogrulama, count(*) AS adet FROM kaynak GROUP BY 1 ORDER BY 1;
