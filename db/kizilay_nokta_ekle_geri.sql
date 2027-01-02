-- db/kizilay_nokta_ekle.sql geri alma (2 Ocak 2027)
--
-- Yalnız bu göçün eklediği 7 slug'ı siler. Başka noktaya dokunmaz.
-- `icerik` ve `kaynak` satırları ON DELETE CASCADE ile birlikte gider.

SET client_encoding = 'UTF8';

BEGIN;

DELETE FROM nokta
WHERE slug IN (
  'kizilay-meydani',
  'guvenpark',
  'yuksel-caddesi',
  'adnan-otuken-il-halk-kutuphanesi',
  'hitit-gunes-kursu-aniti',
  'kocatepe-camii',
  'tunali-hilmi-caddesi'
);

COMMIT;
