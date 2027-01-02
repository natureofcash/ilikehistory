-- db/kizilay_foto_onayla.sql geri alma (2 Ocak 2027)
--
-- Altı satırı `bekliyor` durumuna döndürür. Satırları silmez.

SET client_encoding = 'UTF8';

BEGIN;

UPDATE medya m
SET dogrulama = 'bekliyor',
    dogrulayan = NULL,
    dogrulama_at = NULL
FROM nokta n
WHERE n.id = m.nokta_id
  AND m.tur = 'foto'
  AND n.slug IN (
      'kizilay-meydani',
      'guvenpark',
      'adnan-otuken-il-halk-kutuphanesi',
      'hitit-gunes-kursu-aniti',
      'kocatepe-camii',
      'tunali-hilmi-caddesi'
  );

COMMIT;
