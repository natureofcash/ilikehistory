-- Tek parça ses satırlarını siler (kullanıcı kararı, 1 Ocak 2027).
--
-- Bölümlü ses (bolum_sira dolu) satırlara dokunmaz. Silinen 30 satırın tam
-- dökümü session-home/tek-parca-ses-yedek.json dosyasında duruyor.
-- Geri alma: session-home/tek-parca-ses-geri.sql
BEGIN;
SET client_encoding = 'UTF8';

SELECT count(*) AS silinecek
FROM medya
WHERE tur = 'ses' AND bolum_sira IS NULL;

DELETE FROM medya
WHERE tur = 'ses' AND bolum_sira IS NULL;

SELECT tur, count(*) AS kalan
FROM medya
GROUP BY tur
ORDER BY tur;

COMMIT;
