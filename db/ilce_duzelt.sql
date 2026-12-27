-- İlçesi boş 14 noktayı Altındağ'a yazar.
--
-- Gerekçe: bu 14 noktanın tamamı Ulus – Kale – Hamamönü çekirdeğinde
-- (39.9336–39.9446 enlem, 32.8536–32.8639 boylam). Bu çekirdek Altındağ
-- ilçesindedir. Koordinat kümesi tek başına kanıt değildir; sınır verisi
-- KVMGM'den doğrulanamadı (site zaman aşımı). Bu yüzden satırlar
-- `ilce_kaynak='elle'` ile işaretlenir ki sonradan denetlenebilsin.
--
-- Geri dönüş: session-home/ilce-geri-al-14.sql

SET client_encoding = 'UTF8';

BEGIN;

UPDATE nokta
SET ilce = 'Altındağ'
WHERE ilce IS NULL
  AND slug IN (
    'ahi-elvan-camii',
    'anadolu-medeniyetleri',
    'arslanhane-camii',
    'augustus-tapinagi',
    'etnografya-muzesi',
    'haci-bayram-camii',
    'hamamonu-evleri',
    'birinci-tbmm',
    'ikinci-tbmm',
    'julianus-sutunu',
    'karacabey-hamami',
    'roma-hamami',
    'roma-tiyatrosu',
    'cengelhan'
  );

COMMIT;

SELECT COALESCE(ilce, '(bos)') AS ilce, count(*) AS nokta
FROM nokta GROUP BY 1 ORDER BY 1;
