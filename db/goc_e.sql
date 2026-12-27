-- E1/E2: geçmiş fotoğraf arşivi ve çekim bilgisi
--
-- `medya` tablosunda `cekim_at`, `cekim_konum`, `kamera_yonu` alanları
-- zaten var (bkz. db/sema.sql) ama hiçbiri dolu değildi. Bu göç:
--   1. Arşiv fotoğrafını işaretleyen kapalı kümeli bir `arsiv_turu` alanı ekler.
--   2. Çekim tarihi olan satırlar için kısmi indeks kurar.
--   3. Çekim tarihi gelecekte olamaz kısıtını koyar.
--
-- Çalıştırma:
--   cd C:/pg && ./bin/psql.exe -h 127.0.0.1 -p 5433 -U postgres -d ilikehistory -f <bu dosya>

SET client_encoding = 'UTF8';

BEGIN;

-- 1. Arşiv türü: bir fotoğrafın "bugün" mü "geçmiş" mi olduğunu söyler.
--    NULL = sıradan güncel fotoğraf; 'arsiv' = tarihî arşiv görseli.
ALTER TABLE medya
    ADD COLUMN IF NOT EXISTS arsiv_turu text;

ALTER TABLE medya
    DROP CONSTRAINT IF EXISTS medya_arsiv_turu_kume;
ALTER TABLE medya
    ADD CONSTRAINT medya_arsiv_turu_kume
    CHECK (arsiv_turu IS NULL OR arsiv_turu IN ('arsiv'));

-- Arşiv satırı çekim tarihi taşımak zorunda: karşılaştırma ekranı tarihi
-- yazmadan iki fotoğrafı yan yana koymaz.
ALTER TABLE medya
    DROP CONSTRAINT IF EXISTS medya_arsiv_cekim_zorunlu;
ALTER TABLE medya
    ADD CONSTRAINT medya_arsiv_cekim_zorunlu
    CHECK (arsiv_turu IS DISTINCT FROM 'arsiv' OR cekim_at IS NOT NULL);

-- 2. Çekim tarihi gelecekte olamaz; 1800 öncesi fotoğraf da yok.
ALTER TABLE medya
    DROP CONSTRAINT IF EXISTS medya_cekim_at_aralik;
ALTER TABLE medya
    ADD CONSTRAINT medya_cekim_at_aralik
    CHECK (
        cekim_at IS NULL
        OR (cekim_at >= TIMESTAMPTZ '1800-01-01'
            AND cekim_at <= now() + INTERVAL '1 day')
    );

-- 3. Karşılaştırma ekranı "bu noktanın arşiv fotoğrafı" diye arıyor.
CREATE INDEX IF NOT EXISTS medya_arsiv_idx
    ON medya (nokta_id)
    WHERE arsiv_turu = 'arsiv';

COMMIT;

-- Sınama: kısıtlar gerçekten çalışıyor mu (hepsi hata vermeli).
--   INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans, lisans_metni, arsiv_turu)
--     VALUES ((SELECT id FROM nokta LIMIT 1), 'foto', 'x.jpg', 'cc0', 'CC0', 'arsiv');
--   -> medya_arsiv_cekim_zorunlu ihlali
--   UPDATE medya SET cekim_at = now() + INTERVAL '10 day' WHERE tur = 'foto';
--   -> medya_cekim_at_aralik ihlali
--   UPDATE medya SET arsiv_turu = 'baska' WHERE tur = 'foto';
--   -> medya_arsiv_turu_kume ihlali
