"""Nokta sorguları. Tüm SQL tek yerde tutulur.

Şema notu: `nokta` tablosunda özet/açıklama yok; metinler dil bazında `icerik`
tablosunda tutulur. Bu yüzden her okuma `icerik` ile `tr` dili üzerinden birleşir.
"""

from __future__ import annotations

from .veritabani import sorgula, sorgula_tek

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
    i.ozet                  AS ozet,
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
               n.osm_kimlik AS osm_kimlik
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
