-- db/goc_hesap_hak_rota.sql geri alma.
-- Bağımlılık sırası: önce çocuk tablolar.
SET client_encoding = 'UTF8';

BEGIN;

DROP TABLE IF EXISTS koleksiyon_nokta;
DROP TABLE IF EXISTS koleksiyon;
DROP TABLE IF EXISTS kullanici_rota;
DROP TABLE IF EXISTS rota_durak;
DROP TABLE IF EXISTS rota;
DROP TABLE IF EXISTS nokta_donem;
DROP TABLE IF EXISTS donem;
DROP TABLE IF EXISTS hak;
DROP TABLE IF EXISTS satin_alma;
DROP TABLE IF EXISTS urun;
DROP TABLE IF EXISTS plan;
DROP TABLE IF EXISTS oturum;
DROP TABLE IF EXISTS kullanici;

COMMIT;
