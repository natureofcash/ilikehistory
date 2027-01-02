-- Kızılay'ın altı fotoğraf künyesini onaylar (2 Ocak 2027)
--
-- `db/medya_commons.py` künyeyi `bekliyor` durumunda yazar; yayına girmesi
-- için C2 onay kapısından geçmesi gerekir. Altı satırın lisansı, sanatçısı
-- ve dosyası tek tek okundu; altısı da kapalı lisans kümesinde
-- (cc_by, cc_by_sa) ve dosya adı noktayı gösteriyor.
--
-- Yedinci nokta `yuksel-caddesi` bilerek dışarıda: Commons'ta caddeyi
-- gösteren dosya yok, 250 m içindeki dosyalar komşu yapılara ait.
--
-- Geri alma: db/kizilay_foto_onayla_geri.sql

SET client_encoding = 'UTF8';

BEGIN;

UPDATE medya m
SET dogrulama = 'onaylandi',
    dogrulayan = 'kivanc',
    dogrulama_at = now()
FROM nokta n
WHERE n.id = m.nokta_id
  AND m.tur = 'foto'
  AND m.dogrulama = 'bekliyor'
  AND n.slug IN (
      'kizilay-meydani',
      'guvenpark',
      'adnan-otuken-il-halk-kutuphanesi',
      'hitit-gunes-kursu-aniti',
      'kocatepe-camii',
      'tunali-hilmi-caddesi'
  );

COMMIT;
