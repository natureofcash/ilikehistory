-- I Like History — C2 göçü: kaynak ve medya doğrulama durumu
--
-- Amaç: `medya` ve `kaynak` satırlarının panelden tek tek onaylanabilmesi.
-- Var olan satırlar 'bekliyor' durumuna düşer; veri kaybı yok.
--
-- Çalıştırma:
--   psql -v ON_ERROR_STOP=1 -d ilikehistory -f db/goc_c2.sql

BEGIN;

-- ── medya: doğrulama durumu ────────────────────────────────────
ALTER TABLE medya
    ADD COLUMN IF NOT EXISTS dogrulama text NOT NULL DEFAULT 'bekliyor',
    ADD COLUMN IF NOT EXISTS dogrulayan text,
    ADD COLUMN IF NOT EXISTS dogrulama_at timestamptz,
    ADD COLUMN IF NOT EXISTS red_gerekcesi text;

ALTER TABLE medya
    ADD CONSTRAINT medya_dogrulama_kume
    CHECK (dogrulama IN ('bekliyor','onaylandi','reddedildi'));

-- Onay ve ret bir doğrulayan ister; 'bekliyor' istemez.
ALTER TABLE medya
    ADD CONSTRAINT medya_dogrulayan_zorunlu
    CHECK (dogrulama = 'bekliyor' OR dogrulayan IS NOT NULL);

-- Ret gerekçesiz olamaz.
ALTER TABLE medya
    ADD CONSTRAINT medya_red_gerekcesi_zorunlu
    CHECK (dogrulama <> 'reddedildi' OR red_gerekcesi IS NOT NULL);

-- ── kaynak: doğrulama durumu ───────────────────────────────────
ALTER TABLE kaynak
    ADD COLUMN IF NOT EXISTS dogrulama text NOT NULL DEFAULT 'bekliyor',
    ADD COLUMN IF NOT EXISTS dogrulayan text,
    ADD COLUMN IF NOT EXISTS dogrulama_at timestamptz,
    ADD COLUMN IF NOT EXISTS red_gerekcesi text;

ALTER TABLE kaynak
    ADD CONSTRAINT kaynak_dogrulama_kume
    CHECK (dogrulama IN ('bekliyor','onaylandi','reddedildi'));

ALTER TABLE kaynak
    ADD CONSTRAINT kaynak_dogrulayan_zorunlu
    CHECK (dogrulama = 'bekliyor' OR dogrulayan IS NOT NULL);

ALTER TABLE kaynak
    ADD CONSTRAINT kaynak_red_gerekcesi_zorunlu
    CHECK (dogrulama <> 'reddedildi' OR red_gerekcesi IS NOT NULL);

-- ── Kuyruk sorgusu için indeks ─────────────────────────────────
CREATE INDEX IF NOT EXISTS medya_dogrulama_idx ON medya (dogrulama, olusturma_at);
CREATE INDEX IF NOT EXISTS kaynak_dogrulama_idx ON kaynak (dogrulama, olusturma_at);

COMMIT;
