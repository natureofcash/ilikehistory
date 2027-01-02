-- Kızılay çevresi: 7 yeni nokta (2 Ocak 2027)
--
-- Neden: "Çevremde" ölçümü Kızılay merkezinde 1 km içinde tek nokta
-- gösterdi (Güven Abidesi, 118 m). Pilot veri Kale–Ulus–Hamamönü hattında
-- toplanmıştı. Bu göç Kızılay'ın kendi meydanını ve yürüme mesafesindeki
-- yedi yeri ekler.
--
-- Koordinat ve OSM kimliği uydurulmadı:
--   * Nominatim (Kızılay Meydanı) ve Overpass (diğerleri) ile alındı.
--   * Vikipedi koordinatı ile OSM koordinatı 100 m'den fazla ayrışırsa
--     OSM kullanıldı (meydan ve parkta durum budur).
--
-- Yeni kategori değerleri: meydan, park, cadde, kutuphane.
-- `nokta.kategori` üzerinde kapalı küme kısıtı yok; uygulama süzgeç
-- çiplerini veriden üretiyor (servisler/kategori.dart).
--
-- Geri alma: db/kizilay_nokta_ekle_geri.sql

SET client_encoding = 'UTF8';

BEGIN;

INSERT INTO nokta (slug, ad, konum, etkilesim_yari_capi_m, arac_yari_capi_m,
                   kategori, donem, sehir, ilce, osm_kimlik)
VALUES
  ('kizilay-meydani', 'Kızılay Meydanı',
   ST_SetSRID(ST_MakePoint(32.8540176, 39.9209927), 4326)::geography,
   150, 500, 'meydan', NULL, 'Ankara', 'Çankaya', 'node/9456598160'),

  ('guvenpark', 'Güvenpark',
   ST_SetSRID(ST_MakePoint(32.852915, 39.919453), 4326)::geography,
   150, 500, 'park', NULL, 'Ankara', 'Çankaya', 'relation/11927069'),

  ('yuksel-caddesi', 'Yüksel Caddesi',
   ST_SetSRID(ST_MakePoint(32.855468, 39.919372), 4326)::geography,
   150, 500, 'cadde', NULL, 'Ankara', 'Çankaya', 'way/681260837'),

  ('adnan-otuken-il-halk-kutuphanesi', 'Adnan Ötüken İl Halk Kütüphanesi',
   ST_SetSRID(ST_MakePoint(32.850794, 39.91962), 4326)::geography,
   150, 500, 'kutuphane', NULL, 'Ankara', 'Çankaya', 'node/14399723401'),

  ('hitit-gunes-kursu-aniti', 'Hitit Güneş Kursu Anıtı',
   ST_SetSRID(ST_MakePoint(32.855214, 39.926728), 4326)::geography,
   150, 500, 'anit', NULL, 'Ankara', 'Çankaya', 'node/2726234695'),

  ('kocatepe-camii', 'Kocatepe Camii',
   ST_SetSRID(ST_MakePoint(32.860692, 39.916733), 4326)::geography,
   150, 500, 'cami', NULL, 'Ankara', 'Çankaya', 'relation/6276462'),

  ('tunali-hilmi-caddesi', 'Tunalı Hilmi Caddesi',
   ST_SetSRID(ST_MakePoint(32.862308, 39.914244), 4326)::geography,
   150, 500, 'cadde', NULL, 'Ankara', 'Çankaya', 'way/16200847')
ON CONFLICT (slug) DO NOTHING;

COMMIT;
