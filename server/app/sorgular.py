"""Nokta sorguları. Tüm SQL tek yerde tutulur.

Şema notu: `nokta` tablosunda özet/açıklama yok; metinler dil bazında `icerik`
tablosunda tutulur. Bu yüzden her okuma `icerik` ile `tr` dili üzerinden birleşir.
"""

from __future__ import annotations

from .veritabani import calistir, sorgula, sorgula_tek

# Ortak seçim listesi: nokta + Türkçe içerik alanları.
_SECIM = """
    n.id::text              AS id,
    n.slug                  AS slug,
    n.ad                    AS ad,
    ST_Y(n.konum::geometry) AS enlem,
    ST_X(n.konum::geometry) AS boylam,
    n.kategori              AS kategori,
    n.donem                 AS donem,
    n.ilce                  AS ilce,
    n.sehir                 AS sehir,
    n.osm_kimlik            AS osm_kimlik,
    i.ozet                  AS ozet,
    i.anlatim_suresi_sn     AS anlatim_suresi_sn,
    i.yayin_durumu          AS yayin_durumu,
    CASE
        WHEN i.dogrulayan IS NOT NULL THEN 'editor'
        ELSE 'kaynak_dogrulanmali'
    END                     AS dogrulama
"""

# icerik ile sol birleşim: içeriği olmayan nokta da listede kalsın.
_ICERIK = """
    LEFT JOIN icerik i ON i.nokta_id = n.id AND i.dil = 'tr'
"""


def liste(
    limit: int,
    offset: int,
    kategori: str | None = None,
    ilce: str | None = None,
    sehir: str | None = None,
    arama: str | None = None,
) -> tuple[list[dict], int]:
    """Süzgeçli, sayfalanmış nokta listesi ve toplam sayı."""
    kosullar: list[str] = ["n.aktif"]
    degerler: dict = {}

    if kategori:
        kosullar.append("n.kategori = %(kategori)s")
        degerler["kategori"] = kategori
    if ilce:
        kosullar.append("n.ilce = %(ilce)s")
        degerler["ilce"] = ilce
    if sehir:
        kosullar.append("n.sehir = %(sehir)s")
        degerler["sehir"] = sehir
    if arama:
        kosullar.append("(n.ad ILIKE %(arama)s OR i.ozet ILIKE %(arama)s)")
        degerler["arama"] = f"%{arama}%"

    nerede = f"WHERE {' AND '.join(kosullar)}"

    toplam_satir = sorgula_tek(
        f"SELECT count(*) AS toplam FROM nokta n {_ICERIK} {nerede}", degerler
    )
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT {_SECIM}
        FROM nokta n
        {_ICERIK}
        {nerede}
        ORDER BY n.ad
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def yakin(enlem: float, boylam: float, yaricap_m: int, limit: int) -> list[dict]:
    """Merkeze yarıçap içindeki noktalar, yakından uzağa. GIST indeksi kullanılır."""
    return sorgula(
        f"""
        SELECT {_SECIM},
               ST_Distance(
                   n.konum,
                   ST_SetSRID(ST_MakePoint(%(boylam)s, %(enlem)s), 4326)::geography
               ) AS mesafe_m
        FROM nokta n
        {_ICERIK}
        WHERE n.aktif AND ST_DWithin(
            n.konum,
            ST_SetSRID(ST_MakePoint(%(boylam)s, %(enlem)s), 4326)::geography,
            %(yaricap)s
        )
        ORDER BY mesafe_m
        LIMIT %(limit)s
        """,
        {"enlem": enlem, "boylam": boylam, "yaricap": yaricap_m, "limit": limit},
    )


def detay(slug: str) -> dict | None:
    """Tek nokta, açıklaması ve YouTube referansıyla birlikte."""
    nokta = sorgula_tek(
        f"""
        SELECT {_SECIM}, i.aciklama AS aciklama, i.baslik AS icerik_baslik,
               i.onemli_olaylar AS onemli_olaylar
        FROM nokta n
        {_ICERIK}
        WHERE n.slug = %(slug)s
        """,
        {"slug": slug},
    )
    if nokta is None:
        return None

    video = sorgula_tek(
        """
        SELECT video_id, baslik, kanal, yil, donem, dogrulandi
        FROM youtube_ref
        WHERE nokta_id = %(nokta_id)s::uuid
        ORDER BY dogrulandi DESC, yil DESC NULLS LAST
        LIMIT 1
        """,
        {"nokta_id": nokta["id"]},
    )
    nokta["youtube_ref"] = video

    # Aynı noktanın tüm doğrulanmış videoları (detay tek video taşır).
    nokta["youtube"] = sorgula(
        """
        SELECT video_id, baslik, kanal, yil, donem, dogrulandi
        FROM youtube_ref
        WHERE nokta_id = %(nokta_id)s::uuid AND dogrulandi
        ORDER BY yil DESC NULLS LAST, baslik
        """,
        {"nokta_id": nokta["id"]},
    )

    # Kaynak künyesi: metnin dayandığı kurum ve yayınlar.
    nokta["kaynaklar"] = sorgula(
        """
        SELECT k.tur, k.kurum, k.baslik, k.yil, k.url, k.sayfa, k.bagimsiz
        FROM kaynak k
        JOIN icerik i ON i.id = k.icerik_id
        WHERE i.nokta_id = %(nokta_id)s::uuid AND i.dil = 'tr'
        ORDER BY k.yil NULLS LAST, k.kurum
        """,
        {"nokta_id": nokta["id"]},
    )

    # Medya: foto, ses, video, belge, AR modeli. Lisans künyesiyle birlikte.
    # Bölümlü ses (1+2+3): `bolum_sira` / `bolum_baslik` / `sure_sn` de taşınır.
    nokta["medya"] = sorgula(
        """
        SELECT id::text AS id, tur, dosya_yolu, lisans, lisans_surum,
               lisans_metni, lisans_url, kaynak_url, yukleyen, dogrulama,
               cekim_at, arsiv_turu, kamera_yonu, bolum_sira, bolum_baslik,
               sure_sn
        FROM medya
        WHERE nokta_id = %(nokta_id)s::uuid
        ORDER BY tur, bolum_sira NULLS FIRST, olusturma_at
        """,
        {"nokta_id": nokta["id"]},
    )

    # Anlatımın başlıklı dilimleri; yoksa NULL.
    bolum = sorgula_tek(
        """
        SELECT bolumler
        FROM icerik
        WHERE nokta_id = %(nokta_id)s::uuid AND dil = 'tr'
        """,
        {"nokta_id": nokta["id"]},
    )
    nokta["bolumler"] = bolum["bolumler"] if bolum else None
    return nokta


def sayi() -> int:
    satir = sorgula_tek("SELECT count(*) AS toplam FROM nokta WHERE aktif")
    return int(satir["toplam"]) if satir else 0


def kategoriler() -> list[dict]:
    return sorgula(
        """
        SELECT kategori, count(*) AS adet
        FROM nokta
        WHERE aktif AND kategori IS NOT NULL
        GROUP BY kategori
        ORDER BY adet DESC, kategori
        """
    )


# ── B3: Tarihî kişi ────────────────────────────────────────────


def kisi_listesi(limit: int, offset: int, arama: str | None = None) -> tuple[list[dict], int]:
    """Kişi listesi ve toplam sayı. Yalnız yayındaki kişiler döner."""
    kosullar = ["yayin_durumu = 'yayinda'"]
    degerler: dict = {}
    if arama:
        kosullar.append("ad ILIKE %(arama)s")
        degerler["arama"] = f"%{arama}%"
    nerede = f"WHERE {' AND '.join(kosullar)}"

    toplam_satir = sorgula_tek(f"SELECT count(*) AS toplam FROM kisi {nerede}", degerler)
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT id::text AS id, slug, ad, dogum_yil, olum_yil, biyografi
        FROM kisi
        {nerede}
        ORDER BY ad
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def kisi_detay(slug: str) -> dict | None:
    """Tek kişi ve bağlı olduğu noktalar."""
    kisi = sorgula_tek(
        """
        SELECT id::text AS id, slug, ad, dogum_yil, olum_yil, biyografi,
               yayin_durumu, dogrulayan
        FROM kisi
        WHERE slug = %(slug)s
        """,
        {"slug": slug},
    )
    if kisi is None:
        return None
    kisi["noktalar"] = sorgula(
        """
        SELECT n.slug, n.ad, n.kategori, kn.iliski
        FROM kisi_nokta kn
        JOIN nokta n ON n.id = kn.nokta_id
        WHERE kn.kisi_id = %(kisi_id)s::uuid AND n.aktif
        ORDER BY n.ad
        """,
        {"kisi_id": kisi["id"]},
    )
    return kisi


def nokta_kisileri(slug: str) -> list[dict] | None:
    """Bir noktaya bağlı kişiler. Nokta yoksa None."""
    var_mi = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = %(slug)s", {"slug": slug})
    if var_mi is None:
        return None
    return sorgula(
        """
        SELECT k.slug, k.ad, k.dogum_yil, k.olum_yil, kn.iliski
        FROM kisi_nokta kn
        JOIN kisi k ON k.id = kn.kisi_id
        WHERE kn.nokta_id = %(nokta_id)s::uuid
        ORDER BY k.ad
        """,
        {"nokta_id": var_mi["id"]},
    )


# ── B4: Mimari dönüşüm ────────────────────────────────────────


def nokta_mimari(slug: str) -> list[dict] | None:
    """Bir noktanın mimari dönüşüm geçmişi, eskiden yeniye. Nokta yoksa None."""
    var_mi = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = %(slug)s", {"slug": slug})
    if var_mi is None:
        return None
    return sorgula(
        """
        SELECT md.id::text AS id, md.tur, md.yil, md.aciklama,
               md.kaynak_id::text AS kaynak_id, md.medya_id::text AS medya_id
        FROM mimari_donusum md
        WHERE md.nokta_id = %(nokta_id)s::uuid
        ORDER BY md.yil NULLS LAST, md.tur
        """,
        {"nokta_id": var_mi["id"]},
    )


# ── B5: Medya ─────────────────────────────────────────────────


def nokta_medya(slug: str) -> list[dict] | None:
    """Bir noktanın medya kayıtları. Nokta yoksa None."""
    var_mi = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = %(slug)s", {"slug": slug})
    if var_mi is None:
        return None
    return sorgula(
        """
        SELECT id::text AS id, tur, dosya_yolu, lisans, lisans_surum,
               lisans_metni, lisans_url, kaynak_url, yukleyen, cekim_at,
               arsiv_turu, kamera_yonu
        FROM medya
        WHERE nokta_id = %(nokta_id)s::uuid
        ORDER BY tur, olusturma_at
        """,
        {"nokta_id": var_mi["id"]},
    )


def nokta_dis_icerik(slug: str, tur: str | None = None) -> list[dict] | None:
    """Bir noktanın onaylı dış içeriği. Nokta yoksa None.

    Yalnız `dogrulama = 'onaylandi'` satırlar döner: onaysız haber veya
    video uygulamaya hiç gitmez (C2 ile aynı kapı).
    """
    var_mi = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = %(slug)s", {"slug": slug})
    if var_mi is None:
        return None
    kosullar = ["nokta_id = %(nokta_id)s::uuid", "dogrulama = 'onaylandi'"]
    degerler: dict = {"nokta_id": var_mi["id"]}
    if tur:
        kosullar.append("tur = %(tur)s")
        degerler["tur"] = tur
    return sorgula(
        f"""
        SELECT id::text AS id, tur, baslik, kaynak_ad, url, yayin_at, dil, dogrulama
        FROM dis_icerik
        WHERE {' AND '.join(kosullar)}
        ORDER BY yayin_at DESC NULLS LAST, baslik
        """,
        degerler,
    )


# ── C1: Yönetim — nokta ve içerik yazma ───────────────────────


def yonetim_noktalari(
    limit: int, offset: int, arama: str | None = None, ilce: str | None = None
) -> tuple[list[dict], int]:
    """Yönetim listesi: aktif/pasif ayrımı yapmadan tüm noktalar."""
    kosullar: list[str] = ["true"]
    degerler: dict = {}
    if arama:
        kosullar.append("(n.ad ILIKE %(arama)s OR n.slug ILIKE %(arama)s)")
        degerler["arama"] = f"%{arama}%"
    if ilce:
        kosullar.append("n.ilce = %(ilce)s")
        degerler["ilce"] = ilce
    nerede = f"WHERE {' AND '.join(kosullar)}"

    toplam_satir = sorgula_tek(f"SELECT count(*) AS toplam FROM nokta n {nerede}", degerler)
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT n.id::text AS id, n.slug, n.ad, n.kategori, n.donem, n.ilce,
               n.aktif, i.yayin_durumu,
               CASE WHEN i.dogrulayan IS NOT NULL THEN 'editor'
                    ELSE 'kaynak_dogrulanmali' END AS dogrulama
        FROM nokta n
        {_ICERIK}
        {nerede}
        ORDER BY n.ilce NULLS LAST, n.ad
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def yonetim_nokta(slug: str) -> dict | None:
    """Yönetim formu için nokta + Türkçe içerik satırı."""
    return sorgula_tek(
        """
        SELECT n.id::text AS id, n.slug, n.ad, n.kategori, n.donem, n.ilce,
               n.sehir, n.etkilesim_yari_capi_m, n.arac_yari_capi_m, n.aktif,
               i.id::text AS icerik_id, i.baslik, i.ozet, i.aciklama,
               i.yayin_durumu, i.dogrulayan, i.anlatim_suresi_sn
        FROM nokta n
        {icerik}
        WHERE n.slug = %(slug)s
        """.format(icerik=_ICERIK),
        {"slug": slug},
    )


def nokta_guncelle(slug: str, alanlar: dict) -> int:
    """Nokta satırını günceller. Yalnız izin verilen alanlar yazılır."""
    izinli = {
        "ad", "kategori", "donem", "ilce", "sehir",
        "etkilesim_yari_capi_m", "arac_yari_capi_m", "aktif",
    }
    yazilacak = {k: v for k, v in alanlar.items() if k in izinli}
    if not yazilacak:
        return 0
    kumeler = ", ".join(f"{k} = %({k})s" for k in yazilacak)
    yazilacak["slug"] = slug
    return calistir(f"UPDATE nokta SET {kumeler} WHERE slug = %(slug)s", yazilacak)


def icerik_guncelle(nokta_id: str, alanlar: dict) -> int:
    """Türkçe içerik satırını günceller; yoksa oluşturur."""
    izinli = {
        "baslik", "ozet", "aciklama", "yayin_durumu",
        "dogrulayan", "dogrulama_at", "anlatim_suresi_sn",
    }
    yazilacak = {k: v for k, v in alanlar.items() if k in izinli}
    if not yazilacak:
        return 0

    # Zorunlu sütunlar her durumda dolu olmalı.
    yazilacak.setdefault("baslik", "Baslik")
    yazilacak.setdefault("aciklama", "[Anlatım henüz yazılmadı — kaynak doğrulanmalı]")
    yazilacak["nokta_id"] = nokta_id

    sutunlar = [s for s in yazilacak if s != "nokta_id"]
    # dogrulama_at bir SQL ifadesi olarak geçer: now() ya da NULL.
    parcalar = []
    for s in sutunlar:
        if s == "dogrulama_at":
            parcalar.append("now()" if yazilacak[s] == "now()" else "NULL")
        else:
            parcalar.append(f"%({s})s")
    yerler = ", ".join(parcalar)
    guncellemeler = ", ".join(f"{s} = EXCLUDED.{s}" for s in sutunlar)
    parametreler = {k: v for k, v in yazilacak.items() if k != "dogrulama_at"}
    return calistir(
        f"""
        INSERT INTO icerik (nokta_id, dil, {", ".join(sutunlar)})
        VALUES (%(nokta_id)s::uuid, 'tr', {yerler})
        ON CONFLICT (nokta_id, dil) DO UPDATE SET {guncellemeler}
        """,
        parametreler,
    )


# ── C2: Kaynak ve medya doğrulama ─────────────────────────────


def _dogrulama_suzgeci(durum: str | None) -> tuple[str, dict]:
    """Kuyruk süzgeci: bekliyor / onaylandi / reddedildi / hepsi."""
    if durum in ("bekliyor", "onaylandi", "reddedildi"):
        return "WHERE m.dogrulama = %(durum)s", {"durum": durum}
    return "WHERE true", {}


def medya_kuyrugu(
    limit: int, offset: int, durum: str | None = None, arama: str | None = None
) -> tuple[list[dict], int]:
    """Doğrulama kuyruğu: medya satırları, nokta adı ve lisansıyla."""
    kosullar = ["true"]
    degerler: dict = {}
    if durum in ("bekliyor", "onaylandi", "reddedildi"):
        kosullar.append("m.dogrulama = %(durum)s")
        degerler["durum"] = durum
    if arama:
        kosullar.append("(n.ad ILIKE %(arama)s OR n.slug ILIKE %(arama)s)")
        degerler["arama"] = f"%{arama}%"
    nerede = f"WHERE {' AND '.join(kosullar)}"

    toplam_satir = sorgula_tek(
        f"SELECT count(*) AS toplam FROM medya m JOIN nokta n ON n.id = m.nokta_id {nerede}",
        degerler,
    )
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT m.id::text AS id, m.tur, m.dosya_yolu, m.lisans, m.lisans_surum,
               m.lisans_metni, m.lisans_url, m.kaynak_url, m.yukleyen,
               m.dogrulama, m.dogrulayan, m.dogrulama_at, m.red_gerekcesi,
               n.slug AS nokta_slug, n.ad AS nokta_ad
        FROM medya m
        JOIN nokta n ON n.id = m.nokta_id
        {nerede}
        ORDER BY (m.dogrulama = 'bekliyor') DESC, n.ad, m.tur
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def kaynak_kuyrugu(
    limit: int, offset: int, durum: str | None = None, arama: str | None = None
) -> tuple[list[dict], int]:
    """Doğrulama kuyruğu: kaynak künyeleri, nokta adıyla."""
    kosullar = ["true"]
    degerler: dict = {}
    if durum in ("bekliyor", "onaylandi", "reddedildi"):
        kosullar.append("k.dogrulama = %(durum)s")
        degerler["durum"] = durum
    if arama:
        kosullar.append(
            "(n.ad ILIKE %(arama)s OR k.kurum ILIKE %(arama)s OR k.baslik ILIKE %(arama)s)"
        )
        degerler["arama"] = f"%{arama}%"
    nerede = f"WHERE {' AND '.join(kosullar)}"

    toplam_satir = sorgula_tek(
        f"""
        SELECT count(*) AS toplam
        FROM kaynak k
        JOIN icerik i ON i.id = k.icerik_id
        JOIN nokta n ON n.id = i.nokta_id
        {nerede}
        """,
        degerler,
    )
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT k.id::text AS id, k.tur, k.kurum, k.baslik, k.yil, k.url, k.sayfa,
               k.bagimsiz, k.dogrulama, k.dogrulayan, k.dogrulama_at, k.red_gerekcesi,
               n.slug AS nokta_slug, n.ad AS nokta_ad
        FROM kaynak k
        JOIN icerik i ON i.id = k.icerik_id
        JOIN nokta n ON n.id = i.nokta_id
        {nerede}
        ORDER BY (k.dogrulama = 'bekliyor') DESC, n.ad, k.yil NULLS LAST
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def dogrulama_sayilari() -> dict:
    """Kuyruk başlığındaki sayaçlar."""
    medya = sorgula_tek(
        """
        SELECT count(*) FILTER (WHERE dogrulama = 'bekliyor')    AS bekliyor,
               count(*) FILTER (WHERE dogrulama = 'onaylandi')   AS onaylandi,
               count(*) FILTER (WHERE dogrulama = 'reddedildi')  AS reddedildi,
               count(*)                                          AS toplam
        FROM medya
        """
    ) or {}
    kaynak = sorgula_tek(
        """
        SELECT count(*) FILTER (WHERE dogrulama = 'bekliyor')    AS bekliyor,
               count(*) FILTER (WHERE dogrulama = 'onaylandi')   AS onaylandi,
               count(*) FILTER (WHERE dogrulama = 'reddedildi')  AS reddedildi,
               count(*)                                          AS toplam
        FROM kaynak
        """
    ) or {}
    return {
        "medya": {k: int(v or 0) for k, v in medya.items()},
        "kaynak": {k: int(v or 0) for k, v in kaynak.items()},
    }


def medya_dogrula(medya_id: str, durum: str, dogrulayan: str, gerekce: str | None) -> int:
    """Tek medya satırının doğrulama durumunu yazar."""
    if durum == "bekliyor":
        return calistir(
            """
            UPDATE medya
            SET dogrulama = 'bekliyor', dogrulayan = NULL,
                dogrulama_at = NULL, red_gerekcesi = NULL
            WHERE id = %(id)s::uuid
            """,
            {"id": medya_id},
        )
    return calistir(
        """
        UPDATE medya
        SET dogrulama = %(durum)s, dogrulayan = %(dogrulayan)s,
            dogrulama_at = now(), red_gerekcesi = %(gerekce)s
        WHERE id = %(id)s::uuid
        """,
        {
            "id": medya_id,
            "durum": durum,
            "dogrulayan": dogrulayan,
            "gerekce": gerekce if durum == "reddedildi" else None,
        },
    )


def kaynak_dogrula(kaynak_id: str, durum: str, dogrulayan: str, gerekce: str | None) -> int:
    """Tek kaynak satırının doğrulama durumunu yazar."""
    if durum == "bekliyor":
        return calistir(
            """
            UPDATE kaynak
            SET dogrulama = 'bekliyor', dogrulayan = NULL,
                dogrulama_at = NULL, red_gerekcesi = NULL
            WHERE id = %(id)s::uuid
            """,
            {"id": kaynak_id},
        )
    return calistir(
        """
        UPDATE kaynak
        SET dogrulama = %(durum)s, dogrulayan = %(dogrulayan)s,
            dogrulama_at = now(), red_gerekcesi = %(gerekce)s
        WHERE id = %(id)s::uuid
        """,
        {
            "id": kaynak_id,
            "durum": durum,
            "dogrulayan": dogrulayan,
            "gerekce": gerekce if durum == "reddedildi" else None,
        },
    )


# ── C3: Tarihî kişi yönetimi ──────────────────────────────────


def yonetim_kisileri(
    limit: int, offset: int, arama: str | None = None, durum: str | None = None
) -> tuple[list[dict], int]:
    """Kişi listesi: yayın durumu ve bağlı nokta sayısıyla."""
    kosullar = ["true"]
    degerler: dict = {}
    if arama:
        kosullar.append("(k.ad ILIKE %(arama)s OR k.slug ILIKE %(arama)s)")
        degerler["arama"] = f"%{arama}%"
    if durum in ("taslak", "dogrulama", "yayinda", "arsiv"):
        kosullar.append("k.yayin_durumu = %(durum)s")
        degerler["durum"] = durum
    nerede = f"WHERE {' AND '.join(kosullar)}"

    toplam_satir = sorgula_tek(f"SELECT count(*) AS toplam FROM kisi k {nerede}", degerler)
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT k.id::text AS id, k.slug, k.ad, k.dogum_yil, k.olum_yil,
               k.yayin_durumu, k.dogrulayan,
               (SELECT count(*) FROM kisi_nokta kn WHERE kn.kisi_id = k.id) AS nokta_sayisi
        FROM kisi k
        {nerede}
        ORDER BY k.ad
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def yonetim_kisi(slug: str) -> dict | None:
    """Tek kişi ve bağlı noktaları."""
    kisi = sorgula_tek(
        """
        SELECT id::text AS id, slug, ad, dogum_yil, olum_yil, biyografi,
               kaynak_id::text AS kaynak_id, yayin_durumu, dogrulayan, dogrulama_at
        FROM kisi
        WHERE slug = %(slug)s
        """,
        {"slug": slug},
    )
    if kisi is None:
        return None
    kisi["noktalar"] = sorgula(
        """
        SELECT n.slug, n.ad, n.ilce, kn.iliski
        FROM kisi_nokta kn
        JOIN nokta n ON n.id = kn.nokta_id
        WHERE kn.kisi_id = %(kisi_id)s::uuid
        ORDER BY n.ad, kn.iliski
        """,
        {"kisi_id": kisi["id"]},
    )
    return kisi


def kisi_ekle(alanlar: dict) -> str:
    """Yeni kişi ekler, slug'ı döndürür."""
    satir = sorgula_tek(
        """
        INSERT INTO kisi (slug, ad, dogum_yil, olum_yil, biyografi,
                          yayin_durumu, dogrulayan, dogrulama_at)
        VALUES (%(slug)s, %(ad)s, %(dogum_yil)s, %(olum_yil)s, %(biyografi)s,
                %(yayin_durumu)s, %(dogrulayan)s,
                CASE WHEN %(dogrulayan)s::text IS NULL THEN NULL ELSE now() END)
        RETURNING slug
        """,
        alanlar,
    )
    return satir["slug"] if satir else alanlar["slug"]


def kisi_guncelle(slug: str, alanlar: dict) -> int:
    """Kişi satırını günceller. Yalnız izin verilen alanlar yazılır."""
    izinli = {
        "ad", "dogum_yil", "olum_yil", "biyografi",
        "yayin_durumu", "dogrulayan", "kaynak_id",
    }
    yazilacak = {k: v for k, v in alanlar.items() if k in izinli}
    if not yazilacak:
        return 0
    kumeler = ", ".join(f"{k} = %({k})s" for k in yazilacak)
    if "dogrulayan" in yazilacak:
        kumeler += (
            ", dogrulama_at = CASE WHEN %(dogrulayan)s::text IS NULL THEN NULL ELSE now() END"
        )
    yazilacak["slug"] = slug
    return calistir(f"UPDATE kisi SET {kumeler} WHERE slug = %(slug)s", yazilacak)


def kisi_nokta_ekle(kisi_id: str, nokta_slug: str, iliski: str) -> int:
    """Kişiyi bir noktaya bağlar; bağ zaten varsa hiçbir şey yapmaz."""
    return calistir(
        """
        INSERT INTO kisi_nokta (kisi_id, nokta_id, iliski)
        SELECT %(kisi_id)s::uuid, n.id, %(iliski)s
        FROM nokta n
        WHERE n.slug = %(nokta_slug)s
        ON CONFLICT (kisi_id, nokta_id, iliski) DO NOTHING
        """,
        {"kisi_id": kisi_id, "nokta_slug": nokta_slug, "iliski": iliski},
    )


def kisi_nokta_sil(kisi_id: str, nokta_slug: str, iliski: str) -> int:
    """Kişi–nokta bağını kaldırır."""
    return calistir(
        """
        DELETE FROM kisi_nokta kn
        USING nokta n
        WHERE kn.nokta_id = n.id
          AND kn.kisi_id = %(kisi_id)s::uuid
          AND n.slug = %(nokta_slug)s
          AND kn.iliski = %(iliski)s
        """,
        {"kisi_id": kisi_id, "nokta_slug": nokta_slug, "iliski": iliski},
    )


def kisi_sayilari() -> dict:
    """Kişi listesi başlığındaki sayaçlar."""
    satir = sorgula_tek(
        """
        SELECT count(*) FILTER (WHERE yayin_durumu = 'taslak')    AS taslak,
               count(*) FILTER (WHERE yayin_durumu = 'dogrulama') AS dogrulama,
               count(*) FILTER (WHERE yayin_durumu = 'yayinda')   AS yayinda,
               count(*) FILTER (WHERE yayin_durumu = 'arsiv')     AS arsiv,
               count(*)                                           AS toplam
        FROM kisi
        """
    ) or {}
    return {k: int(v or 0) for k, v in satir.items()}


def nokta_secenekleri(arama: str | None = None, limit: int = 200) -> list[dict]:
    """Kişiye bağlanacak nokta seçenekleri."""
    if arama:
        return sorgula(
            """
            SELECT slug, ad, ilce FROM nokta
            WHERE aktif AND (ad ILIKE %(arama)s OR slug ILIKE %(arama)s)
            ORDER BY ad LIMIT %(limit)s
            """,
            {"arama": f"%{arama}%", "limit": limit},
        )
    return sorgula(
        "SELECT slug, ad, ilce FROM nokta WHERE aktif ORDER BY ad LIMIT %(limit)s",
        {"limit": limit},
    )


# ── C4: Medya yükleme ─────────────────────────────────────────


def medya_ekle(alanlar: dict) -> str | None:
    """Yeni medya satırı ekler, kimliğini döndürür. Nokta yoksa None."""
    satir = sorgula_tek(
        """
        INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans, lisans_surum,
                           lisans_metni, lisans_url, kaynak_url, yukleyen,
                           cekim_at, kamera_yonu)
        SELECT n.id, %(tur)s, %(dosya_yolu)s, %(lisans)s, %(lisans_surum)s,
               %(lisans_metni)s, %(lisans_url)s, %(kaynak_url)s, %(yukleyen)s,
               %(cekim_at)s::timestamptz, %(kamera_yonu)s
        FROM nokta n
        WHERE n.slug = %(nokta_slug)s
        RETURNING id::text AS id
        """,
        alanlar,
    )
    return satir["id"] if satir else None


def medya_sil(medya_id: str) -> str | None:
    """Medya satırını siler, silinen satırın dosya yolunu döndürür."""
    satir = sorgula_tek(
        "DELETE FROM medya WHERE id = %(id)s::uuid RETURNING dosya_yolu",
        {"id": medya_id},
    )
    return satir["dosya_yolu"] if satir else None


def nokta_medyalari(slug: str) -> list[dict] | None:
    """Bir noktanın medya satırları, yükleme ekranı için. Nokta yoksa None."""
    var_mi = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = %(slug)s", {"slug": slug})
    if var_mi is None:
        return None
    return sorgula(
        """
        SELECT id::text AS id, tur, dosya_yolu, lisans, lisans_surum,
               lisans_metni, lisans_url, kaynak_url, yukleyen,
               dogrulama, dogrulayan, red_gerekcesi, olusturma_at
        FROM medya
        WHERE nokta_id = %(nokta_id)s::uuid
        ORDER BY olusturma_at DESC
        """,
        {"nokta_id": var_mi["id"]},
    )


def medya_ozeti() -> dict:
    """Yükleme ekranı başlığındaki sayaçlar."""
    satir = sorgula_tek(
        """
        SELECT count(*)                                  AS toplam,
               count(*) FILTER (WHERE tur = 'foto')      AS foto,
               count(*) FILTER (WHERE tur = 'ses')       AS ses,
               count(*) FILTER (WHERE tur = 'video')     AS video,
               count(*) FILTER (WHERE tur = 'belge')     AS belge,
               count(*) FILTER (WHERE tur = 'ar_model')  AS ar_model
        FROM medya
        """
    ) or {}
    return {k: int(v or 0) for k, v in satir.items()}


# ── C6: Yayın ve arşiv kontrolü ───────────────────────────────

_YAYIN_DURUMLARI = ("taslak", "dogrulama", "yayinda", "arsiv")


def yayin_sayilari() -> dict:
    """Dört yayın durumunun nokta sayısı."""
    satir = sorgula_tek(
        """
        SELECT count(*) FILTER (WHERE i.yayin_durumu = 'taslak')    AS taslak,
               count(*) FILTER (WHERE i.yayin_durumu = 'dogrulama') AS dogrulama,
               count(*) FILTER (WHERE i.yayin_durumu = 'yayinda')   AS yayinda,
               count(*) FILTER (WHERE i.yayin_durumu = 'arsiv')     AS arsiv,
               count(*)                                             AS toplam
        FROM nokta n
        {icerik}
        """.format(icerik=_ICERIK)
    ) or {}
    return {k: int(v or 0) for k, v in satir.items()}


def yayin_panosu(
    durum: str | None = None,
    arama: str | None = None,
    limit: int = 25,
    offset: int = 0,
) -> tuple[list[dict], int]:
    """Yayın panosu satırları ve süzgeçli toplam."""
    kosullar: list[str] = []
    degerler: dict = {}
    if durum in _YAYIN_DURUMLARI:
        kosullar.append("i.yayin_durumu = %(durum)s")
        degerler["durum"] = durum
    if arama:
        kosullar.append("(n.ad ILIKE %(arama)s OR n.slug ILIKE %(arama)s)")
        degerler["arama"] = f"%{arama}%"
    nerede = f"WHERE {' AND '.join(kosullar)}" if kosullar else ""

    toplam_satir = sorgula_tek(
        f"SELECT count(*) AS toplam FROM nokta n {_ICERIK} {nerede}", degerler
    )
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT n.slug, n.ad, n.kategori, n.ilce,
               i.yayin_durumu, i.dogrulayan, i.dogrulama_at,
               i.anlatim_suresi_sn,
               (SELECT count(*) FROM medya m WHERE m.nokta_id = n.id) AS medya_sayisi
        FROM nokta n
        {_ICERIK}
        {nerede}
        ORDER BY CASE i.yayin_durumu
                   WHEN 'dogrulama' THEN 1
                   WHEN 'taslak'    THEN 2
                   WHEN 'yayinda'   THEN 3
                   ELSE 4 END,
                 n.ad
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def yayin_degistir(slug: str, durum: str, dogrulayan: str | None) -> int:
    """Tek noktanın yayın durumunu değiştirir."""
    if durum not in _YAYIN_DURUMLARI:
        return 0
    if durum == "yayinda":
        return calistir(
            """
            UPDATE icerik i SET yayin_durumu = 'yayinda',
                   dogrulayan = %(dogrulayan)s, dogrulama_at = now()
            FROM nokta n
            WHERE i.nokta_id = n.id AND n.slug = %(slug)s
              AND %(dogrulayan)s::text IS NOT NULL
            """,
            {"slug": slug, "dogrulayan": dogrulayan},
        )
    return calistir(
        """
        UPDATE icerik i SET yayin_durumu = %(durum)s
        FROM nokta n
        WHERE i.nokta_id = n.id AND n.slug = %(slug)s
        """,
        {"slug": slug, "durum": durum},
    )


def yayin_toplu(sluglar: list[str], durum: str, dogrulayan: str | None) -> int:
    """Seçili noktaların yayın durumunu topluca değiştirir."""
    if not sluglar or durum not in _YAYIN_DURUMLARI:
        return 0
    if durum == "yayinda":
        if not dogrulayan:
            return 0
        return calistir(
            """
            UPDATE icerik i SET yayin_durumu = 'yayinda',
                   dogrulayan = %(dogrulayan)s, dogrulama_at = now()
            FROM nokta n
            WHERE i.nokta_id = n.id AND n.slug = ANY(%(sluglar)s)
            """,
            {"sluglar": sluglar, "dogrulayan": dogrulayan},
        )
    return calistir(
        """
        UPDATE icerik i SET yayin_durumu = %(durum)s
        FROM nokta n
        WHERE i.nokta_id = n.id AND n.slug = ANY(%(sluglar)s)
        """,
        {"sluglar": sluglar, "durum": durum},
    )


# ── C5: Sesli anlatım yönetimi ────────────────────────────────


def ses_kuyrugu(
    durum: str | None = None,
    arama: str | None = None,
    limit: int = 25,
    offset: int = 0,
) -> tuple[list[dict], int]:
    """Ses kayıtları ve sesi olmayan noktalar; süzgeçli toplam."""
    kosullar: list[str] = []
    degerler: dict = {}
    if durum == "sesli":
        kosullar.append("EXISTS (SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'ses')")
    elif durum == "sessiz":
        kosullar.append("NOT EXISTS (SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'ses')")
    elif durum in ("bekliyor", "onaylandi", "reddedildi"):
        kosullar.append(
            "EXISTS (SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'ses' "
            "AND m.dogrulama = %(durum)s)"
        )
        degerler["durum"] = durum
    if arama:
        kosullar.append("(n.ad ILIKE %(arama)s OR n.slug ILIKE %(arama)s)")
        degerler["arama"] = f"%{arama}%"
    nerede = f"WHERE {' AND '.join(kosullar)}" if kosullar else ""

    toplam_satir = sorgula_tek(
        f"SELECT count(*) AS toplam FROM nokta n {nerede}", degerler
    )
    toplam = int(toplam_satir["toplam"]) if toplam_satir else 0

    degerler["limit"] = limit
    degerler["offset"] = offset
    satirlar = sorgula(
        f"""
        SELECT n.slug, n.ad, n.ilce, i.yayin_durumu, i.anlatim_suresi_sn,
               coalesce(length(i.aciklama), 0) AS metin_uzunluk,
               (SELECT count(*) FROM medya m
                 WHERE m.nokta_id = n.id AND m.tur = 'ses') AS ses_sayisi,
               (SELECT m.id::text FROM medya m
                 WHERE m.nokta_id = n.id AND m.tur = 'ses'
                 ORDER BY m.olusturma_at DESC LIMIT 1) AS ses_id,
               (SELECT m.dosya_yolu FROM medya m
                 WHERE m.nokta_id = n.id AND m.tur = 'ses'
                 ORDER BY m.olusturma_at DESC LIMIT 1) AS ses_yolu,
               (SELECT m.dogrulama FROM medya m
                 WHERE m.nokta_id = n.id AND m.tur = 'ses'
                 ORDER BY m.olusturma_at DESC LIMIT 1) AS ses_dogrulama
        FROM nokta n
        {_ICERIK}
        {nerede}
        ORDER BY (SELECT count(*) FROM medya m
                   WHERE m.nokta_id = n.id AND m.tur = 'ses') DESC,
                 n.ad
        LIMIT %(limit)s OFFSET %(offset)s
        """,
        degerler,
    )
    return satirlar, toplam


def ses_sayilari() -> dict:
    """Ses panosu sayaçları."""
    satir = sorgula_tek(
        """
        SELECT (SELECT count(*) FROM nokta) AS nokta,
               (SELECT count(DISTINCT nokta_id) FROM medya WHERE tur = 'ses') AS sesli,
               (SELECT count(*) FROM nokta n WHERE NOT EXISTS (
                   SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'ses')) AS sessiz,
               (SELECT count(*) FROM medya WHERE tur = 'ses') AS kayit,
               (SELECT count(*) FROM medya WHERE tur = 'ses' AND dogrulama = 'onaylandi') AS onaylandi,
               (SELECT count(*) FROM medya WHERE tur = 'ses' AND dogrulama = 'bekliyor') AS bekliyor,
               (SELECT count(*) FROM medya WHERE tur = 'ses' AND dogrulama = 'reddedildi') AS reddedildi,
               (SELECT count(*) FROM icerik WHERE anlatim_suresi_sn IS NOT NULL) AS sureli
        """
    ) or {}
    return {k: int(v or 0) for k, v in satir.items()}


def anlatim_suresi_guncelle(slug: str, saniye: int | None) -> int:
    """Noktanın anlatım süresini yazar; None ise temizler."""
    return calistir(
        """
        UPDATE icerik i SET anlatim_suresi_sn = %(saniye)s
        FROM nokta n
        WHERE i.nokta_id = n.id AND n.slug = %(slug)s
        """,
        {"slug": slug, "saniye": saniye},
    )


# ── 7. paket: uygulamaya toplu veri ───────────────────────────


def toplu_noktalar() -> list[dict]:
    """Uygulamanın çevrimdışı veri seti: 150 nokta, içerik ve medyayla.

    `NoktaDeposu.yukle()` bu ucu bir kez çağırır. Nokta başına ayrı istek
    atmak 150 gidiş-dönüş demek olurdu; tek yanıt 150 noktayı birlikte taşır.

    Medya tüm doğrulama durumlarıyla döner: fotoğraf künyesi `bekliyor` olsa da
    gösterilir (mevcut uygulama davranışı), ses ise istemcide `onaylandi`
    kapısından geçmeden oynatılmaz. Kapı iki katmanda: DB kısıtı + model.
    """
    satirlar = sorgula(
        f"""
        SELECT {_SECIM}, i.aciklama AS aciklama, i.baslik AS icerik_baslik,
               i.onemli_olaylar AS onemli_olaylar
        FROM nokta n
        {_ICERIK}
        WHERE n.aktif
        ORDER BY n.ad
        """
    )
    if not satirlar:
        return []

    kimlikler = [s["id"] for s in satirlar]

    # Kaynak künyeleri tek sorguda, nokta kimliğine göre gruplanır.
    kaynaklar: dict[str, list[dict]] = {k: [] for k in kimlikler}
    for k in sorgula(
        """
        SELECT i.nokta_id::text AS nokta_id, k.tur, k.kurum, k.baslik, k.yil, k.url
        FROM kaynak k
        JOIN icerik i ON i.id = k.icerik_id
        WHERE i.dil = 'tr' AND i.nokta_id = ANY(%(kimlikler)s::uuid[])
        ORDER BY k.yil NULLS LAST, k.kurum
        """,
        {"kimlikler": kimlikler},
    ):
        kaynaklar[k.pop("nokta_id")].append(k)

    medyalar: dict[str, list[dict]] = {k: [] for k in kimlikler}
    for m in sorgula(
        """
        SELECT nokta_id::text AS nokta_id, id::text AS id, tur, dosya_yolu,
               lisans, lisans_surum, lisans_metni, lisans_url, kaynak_url,
               yukleyen, dogrulama, cekim_at, arsiv_turu, kamera_yonu,
               bolum_sira, bolum_baslik, sure_sn
        FROM medya
        WHERE nokta_id = ANY(%(kimlikler)s::uuid[])
        ORDER BY tur, bolum_sira NULLS FIRST, olusturma_at
        """,
        {"kimlikler": kimlikler},
    ):
        medyalar[m.pop("nokta_id")].append(m)

    for s in satirlar:
        s["kaynaklar"] = kaynaklar.get(s["id"], [])
        s["medya"] = medyalar.get(s["id"], [])

    # Dış içerik: yalnız onaydan geçmiş satır (C2 kapısı).
    dis: dict[str, list[dict]] = {k: [] for k in kimlikler}
    for d in sorgula(
        """
        SELECT nokta_id::text AS nokta_id, id::text AS id, tur, baslik,
               kaynak_ad, url, yayin_at, dil, dogrulama
        FROM dis_icerik
        WHERE nokta_id = ANY(%(kimlikler)s::uuid[])
          AND dogrulama = 'onaylandi'
        ORDER BY yayin_at DESC NULLS LAST, baslik
        """,
        {"kimlikler": kimlikler},
    ):
        dis[d.pop("nokta_id")].append(d)

    # Videolar: yalnız doğrulanmış satır; ilki `youtube_ref` olarak da yazılır.
    videolar: dict[str, list[dict]] = {k: [] for k in kimlikler}
    for v in sorgula(
        """
        SELECT nokta_id::text AS nokta_id, video_id, baslik, kanal, yil, donem,
               dogrulandi
        FROM youtube_ref
        WHERE nokta_id = ANY(%(kimlikler)s::uuid[]) AND dogrulandi
        ORDER BY yil DESC NULLS LAST, baslik
        """,
        {"kimlikler": kimlikler},
    ):
        videolar[v.pop("nokta_id")].append(v)

    # Anlatım bölümleri: metnin başlıklı dilimleri (1+2+3).
    bolumler: dict[str, object] = {k: None for k in kimlikler}
    for b in sorgula(
        """
        SELECT nokta_id::text AS nokta_id, bolumler
        FROM icerik
        WHERE dil = 'tr' AND nokta_id = ANY(%(kimlikler)s::uuid[])
        """,
        {"kimlikler": kimlikler},
    ):
        bolumler[b["nokta_id"]] = b["bolumler"]

    for s in satirlar:
        s["dis_icerik"] = dis.get(s["id"], [])
        liste = videolar.get(s["id"], [])
        s["youtube"] = liste
        s["youtube_ref"] = liste[0] if liste else None
        s["bolumler"] = bolumler.get(s["id"])
    return satirlar
