-- Hesap, hak (entitlement), ürün, satın alma ve rota iskeleti.
-- Ödeme entegrasyonu YOK; yalnızca taşıyıcı tablolar ve kısıtlar.
-- Geri alma: db/goc_hesap_hak_rota_geri.sql
SET client_encoding = 'UTF8';

BEGIN;

-- ---------------------------------------------------------------- kullanıcı
CREATE TABLE kullanici (
    id             uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    eposta         text UNIQUE NOT NULL CHECK (eposta = lower(eposta) AND eposta ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
    ad             text,
    rol            text NOT NULL DEFAULT 'kullanici'
                   CHECK (rol IN ('kullanici', 'editor', 'admin')),
    eposta_dogrulandi boolean NOT NULL DEFAULT false,
    olusturma_at   timestamptz NOT NULL DEFAULT now(),
    guncelleme_at  timestamptz NOT NULL DEFAULT now(),
    silindi_at     timestamptz
);
COMMENT ON TABLE kullanici IS 'Hesap iskeleti. Parola yok: giriş bağlantısı / sağlayıcı ile.';
COMMENT ON COLUMN kullanici.silindi_at IS 'KVKK silme hakkı: satır kalır, kişisel alanlar boşaltılır.';

CREATE INDEX kullanici_rol_idx ON kullanici (rol);

-- Oturum: parolasız giriş bağlantısı ve sağlayıcı belirteci.
CREATE TABLE oturum (
    id            uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    kullanici_id  uuid NOT NULL REFERENCES kullanici(id) ON DELETE CASCADE,
    belirtec_hash text UNIQUE NOT NULL,
    saglayici     text NOT NULL DEFAULT 'baglanti'
                  CHECK (saglayici IN ('baglanti', 'google', 'apple')),
    olusturma_at  timestamptz NOT NULL DEFAULT now(),
    bitis_at      timestamptz NOT NULL,
    iptal_at      timestamptz,
    CHECK (bitis_at > olusturma_at)
);
CREATE INDEX oturum_kullanici_idx ON oturum (kullanici_id, bitis_at DESC);

-- ---------------------------------------------------------------- plan/ürün
CREATE TABLE plan (
    kod        text PRIMARY KEY CHECK (kod IN ('ucretsiz', 'premium')),
    ad         text NOT NULL,
    aciklama   text,
    sira       integer NOT NULL DEFAULT 0
);

INSERT INTO plan (kod, ad, aciklama, sira) VALUES
    ('ucretsiz', 'Ücretsiz', 'Yakındaki noktalar, harita, temel anlatım, doğrulama bilgisi.', 0),
    ('premium',  'Premium',  'Çevrimdışı paket, gelişmiş ses, özel rotalar, reklamsız.', 1);

-- Satılabilir birim. Fiyat burada tutulur; mağaza fiyatı ayrıca eşlenir.
CREATE TABLE urun (
    kod             text PRIMARY KEY CHECK (kod ~ '^[a-z0-9][a-z0-9._-]{2,63}$'),
    tur             text NOT NULL CHECK (tur IN ('rota', 'abonelik', 'paket')),
    ad              text NOT NULL,
    aciklama        text,
    plan_kod        text REFERENCES plan(kod),
    fiyat_kurus     integer NOT NULL DEFAULT 0 CHECK (fiyat_kurus >= 0),
    para_birimi     text NOT NULL DEFAULT 'TRY' CHECK (para_birimi ~ '^[A-Z]{3}$'),
    deneme_gun      integer NOT NULL DEFAULT 0 CHECK (deneme_gun BETWEEN 0 AND 90),
    periyot         text CHECK (periyot IN ('aylik', 'yillik', 'tek')),
    magaza_play_id     text,
    magaza_appstore_id text,
    aktif           boolean NOT NULL DEFAULT true,
    olusturma_at    timestamptz NOT NULL DEFAULT now(),
    -- Abonelikte periyot zorunlu, rotada 'tek' olmalı.
    CHECK (
        (tur = 'abonelik' AND periyot IN ('aylik', 'yillik')) OR
        (tur IN ('rota', 'paket') AND periyot = 'tek')
    )
);
CREATE UNIQUE INDEX urun_magaza_play_tekil ON urun (magaza_play_id)
    WHERE magaza_play_id IS NOT NULL;
CREATE UNIQUE INDEX urun_magaza_appstore_tekil ON urun (magaza_appstore_id)
    WHERE magaza_appstore_id IS NOT NULL;

-- ---------------------------------------------------------------- satın alma
CREATE TABLE satin_alma (
    id               uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    kullanici_id     uuid NOT NULL REFERENCES kullanici(id) ON DELETE RESTRICT,
    urun_kod         text NOT NULL REFERENCES urun(kod) ON DELETE RESTRICT,
    magaza           text NOT NULL CHECK (magaza IN ('play', 'appstore', 'elle', 'kupon')),
    magaza_islem_id  text,
    makbuz           text,
    tutar_kurus      integer NOT NULL DEFAULT 0 CHECK (tutar_kurus >= 0),
    para_birimi      text NOT NULL DEFAULT 'TRY' CHECK (para_birimi ~ '^[A-Z]{3}$'),
    durum            text NOT NULL DEFAULT 'bekliyor'
                     CHECK (durum IN ('bekliyor', 'dogrulandi', 'reddedildi', 'geri_odendi')),
    dogrulama_at     timestamptz,
    ham_yanit        jsonb,
    olusturma_at     timestamptz NOT NULL DEFAULT now(),
    -- Mağaza satın almasında işlem kimliği zorunlu; elle/kuponda olmayabilir.
    CHECK (magaza IN ('elle', 'kupon') OR magaza_islem_id IS NOT NULL),
    -- Doğrulanmışsa doğrulama zamanı da yazılmalı.
    CHECK (durum <> 'dogrulandi' OR dogrulama_at IS NOT NULL)
);
CREATE UNIQUE INDEX satin_alma_magaza_islem_tekil
    ON satin_alma (magaza, magaza_islem_id)
    WHERE magaza_islem_id IS NOT NULL;
CREATE INDEX satin_alma_kullanici_idx ON satin_alma (kullanici_id, olusturma_at DESC);

-- ---------------------------------------------------------------- hak
-- Kullanıcının neye erişimi olduğu. Rota ve abonelik aynı tabloda.
CREATE TABLE hak (
    id              uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    kullanici_id    uuid NOT NULL REFERENCES kullanici(id) ON DELETE CASCADE,
    tur             text NOT NULL CHECK (tur IN ('rota', 'abonelik', 'paket')),
    hedef           text NOT NULL,
    kaynak          text NOT NULL DEFAULT 'elle'
                    CHECK (kaynak IN ('play', 'appstore', 'elle', 'kupon')),
    satin_alma_id   uuid REFERENCES satin_alma(id) ON DELETE SET NULL,
    baslangic_at    timestamptz NOT NULL DEFAULT now(),
    bitis_at        timestamptz,
    durum           text NOT NULL DEFAULT 'aktif'
                    CHECK (durum IN ('aktif', 'iptal', 'suresi_gecti', 'odenmedi')),
    olusturma_at    timestamptz NOT NULL DEFAULT now(),
    CHECK (bitis_at IS NULL OR bitis_at > baslangic_at)
);
-- Aynı kullanıcı aynı hedefe yalnızca bir açık hak taşır.
CREATE UNIQUE INDEX hak_tekil_acik
    ON hak (kullanici_id, tur, hedef)
    WHERE durum = 'aktif' AND bitis_at IS NULL;
CREATE INDEX hak_kullanici_idx ON hak (kullanici_id, tur, durum);

COMMENT ON COLUMN hak.hedef IS 'tur=rota ise rota.slug, abonelik/paket ise plan veya urun kodu.';
COMMENT ON COLUMN hak.bitis_at IS 'NULL = süresiz (tek seferlik satın alma).';

-- ---------------------------------------------------------------- dönem
-- Kronoloji filtresi: bir nokta birden fazla döneme girebilir.
CREATE TABLE donem (
    kod        text PRIMARY KEY CHECK (kod ~ '^[a-z0-9-]{2,32}$'),
    ad         text NOT NULL,
    baslangic_yil integer,
    bitis_yil     integer,
    sira       integer NOT NULL DEFAULT 0,
    CHECK (bitis_yil IS NULL OR baslangic_yil IS NULL OR bitis_yil >= baslangic_yil)
);

INSERT INTO donem (kod, ad, baslangic_yil, bitis_yil, sira) VALUES
    ('tarih-oncesi',  'Tarih Öncesi',   NULL,  -1200, 0),
    ('antik',         'Antik Çağ',     -1200,   476, 1),
    ('orta-cag',      'Orta Çağ',        476,  1453, 2),
    ('erken-modern',  'Erken Modern',   1453,  1789, 3),
    ('19-yuzyil',     '19. yüzyıl',     1789,  1900, 4),
    ('20-yuzyil',     '20. yüzyıl',     1900,  2000, 5),
    ('guncel',        'Günümüz',        2000,  NULL, 6);

CREATE TABLE nokta_donem (
    nokta_id  uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    donem_kod text NOT NULL REFERENCES donem(kod) ON DELETE RESTRICT,
    elle      boolean NOT NULL DEFAULT true,
    PRIMARY KEY (nokta_id, donem_kod)
);
CREATE INDEX nokta_donem_donem_idx ON nokta_donem (donem_kod);

-- ---------------------------------------------------------------- rota
CREATE TABLE rota (
    id             uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    slug           text UNIQUE NOT NULL CHECK (slug ~ '^[a-z0-9][a-z0-9-]{2,79}$'),
    ad             text NOT NULL,
    aciklama       text,
    sehir          text NOT NULL DEFAULT 'Ankara',
    seviye         text NOT NULL DEFAULT 'kolay'
                   CHECK (seviye IN ('kolay', 'orta', 'zor')),
    tahmini_dk     integer CHECK (tahmini_dk BETWEEN 5 AND 600),
    ucretsiz       boolean NOT NULL DEFAULT false,
    urun_kod       text REFERENCES urun(kod) ON DELETE SET NULL,
    yayin_durumu   text NOT NULL DEFAULT 'taslak'
                   CHECK (yayin_durumu IN ('taslak', 'dogrulama', 'yayinda', 'arsiv')),
    olusturma_at   timestamptz NOT NULL DEFAULT now(),
    guncelleme_at  timestamptz NOT NULL DEFAULT now(),
    -- Ücretli rotanın satılabilir bir ürünü olmalı.
    CHECK (ucretsiz OR urun_kod IS NOT NULL)
);
CREATE INDEX rota_yayin_idx ON rota (yayin_durumu, sehir);

CREATE TABLE rota_durak (
    id           uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    rota_id      uuid NOT NULL REFERENCES rota(id) ON DELETE CASCADE,
    sira         integer NOT NULL CHECK (sira BETWEEN 1 AND 100),
    nokta_id     uuid NOT NULL REFERENCES nokta(id) ON DELETE RESTRICT,
    giris_metni  text,
    cikis_metni  text,
    ses_medya_id uuid REFERENCES medya(id) ON DELETE SET NULL,
    UNIQUE (rota_id, sira),
    UNIQUE (rota_id, nokta_id)
);
CREATE INDEX rota_durak_nokta_idx ON rota_durak (nokta_id);

-- Kullanıcının rota ilerlemesi.
CREATE TABLE kullanici_rota (
    kullanici_id uuid NOT NULL REFERENCES kullanici(id) ON DELETE CASCADE,
    rota_id      uuid NOT NULL REFERENCES rota(id) ON DELETE CASCADE,
    basladi_at   timestamptz NOT NULL DEFAULT now(),
    son_durak    integer NOT NULL DEFAULT 0 CHECK (son_durak BETWEEN 0 AND 100),
    bitirdi_at   timestamptz,
    PRIMARY KEY (kullanici_id, rota_id)
);

-- ---------------------------------------------------------------- koleksiyon
CREATE TABLE koleksiyon (
    id           uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    kullanici_id uuid NOT NULL REFERENCES kullanici(id) ON DELETE CASCADE,
    ad           text NOT NULL,
    gizli        boolean NOT NULL DEFAULT true,
    olusturma_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (kullanici_id, ad)
);

CREATE TABLE koleksiyon_nokta (
    koleksiyon_id uuid NOT NULL REFERENCES koleksiyon(id) ON DELETE CASCADE,
    nokta_id      uuid NOT NULL REFERENCES nokta(id) ON DELETE CASCADE,
    eklendi_at    timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (koleksiyon_id, nokta_id)
);

COMMIT;
