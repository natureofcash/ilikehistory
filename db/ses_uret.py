"""Yayındaki noktalar için sesli anlatım üretir (edge-tts, Türkçe nöral ses).

Tek kaynak metin kuralı (`docs/anlatim-uretim-plani.md`): ses, `icerik` tablosundaki
`ozet` + `aciklama` metninden üretilir. Ses metinden bağımsız düzenlenmez;
metin değişirse yeniden üretilir.

Üretilen dosya `server/yuklemeler/` altına yazılır (depoya girmez), `medya`
tablosuna `tur='ses'` satırı eklenir ve `icerik.anlatim_suresi_sn` gerçek
ölçümle güncellenir.

Doğrulama kapısı: satır `bekliyor` olarak yazılır. Onay C2 ekranından verilir
(`/yonetim/dogrulama`); onaylanmadan uygulama oynatmaz.

Kullanım:
    python db/ses_uret.py --kuru            # ne üretileceğini yazar, dosya yazmaz
    python db/ses_uret.py --limit 3         # ilk 3 nokta
    python db/ses_uret.py --slug ankara-kalesi
    python db/ses_uret.py                   # yayındaki tüm noktalar
    python db/ses_uret.py --yenile          # var olan sesi de yeniden üret
    python db/ses_uret.py --bolumlu         # bölüm başına ayrı ses (1+2+3)

`--bolumlu` kipi `icerik.bolumler` alanını okur ve her bölüm için ayrı bir
mp3 üretir; `medya.bolum_sira` / `medya.bolum_baslik` alanları doldurulur,
`icerik.anlatim_suresi_sn` bölümlerin toplam süresi olur. Bölümlü sesi olan
noktaya tekrar yazmaz (`--yenile` verilmedikçe). Eski tek parça ses satırları
silinmez; uygulama bölümlü ses varsa onu, yoksa tek parçayı oynatır.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import subprocess
import sys
import uuid
from pathlib import Path

import psycopg

KOK = Path(__file__).resolve().parent.parent
YUKLEME = KOK / "server" / "yuklemeler"
FFPROBE = Path("C:/ffmpeg/bin/ffprobe.exe")

SES = "tr-TR-EmelNeural"
HIZ = "-5%"  # anlatım için hafif yavaş; ölçüm gerçek süreyi verir

# Üretilen ses bizim eserimiz: telifli, lisans adresi gerekmez.
LISANS = "telifli"
LISANS_METNI = "I Like History üretimi (edge-tts, tr-TR-EmelNeural)"
YUKLEYEN = "edge-tts tr-TR-EmelNeural"


def baglan() -> psycopg.Connection:
    return psycopg.connect(
        host=os.environ.get("ILH_DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("ILH_DB_PORT", "5433")),
        user=os.environ.get("ILH_DB_USER", "postgres"),
        dbname=os.environ.get("ILH_DB_NAME", "ilikehistory"),
        autocommit=True,
    )


def noktalar(conn: psycopg.Connection, limit: int | None, slug: str | None,
             yenile: bool) -> list[dict]:
    kosul = ["n.aktif", "i.dil = 'tr'", "i.yayin_durumu = 'yayinda'",
             "i.aciklama IS NOT NULL", "length(i.aciklama) > 100"]
    if slug:
        kosul.append("n.slug = %(slug)s")
    if not yenile:
        kosul.append(
            "NOT EXISTS (SELECT 1 FROM medya m WHERE m.nokta_id = n.id "
            "AND m.tur = 'ses' AND m.dogrulama <> 'reddedildi')"
        )
    sql = f"""
        SELECT n.id::text AS id, n.slug, n.ad,
               i.ozet, i.aciklama, i.baslik
        FROM nokta n
        JOIN icerik i ON i.nokta_id = n.id
        WHERE {' AND '.join(kosul)}
        ORDER BY n.ad
        {'LIMIT %(limit)s' if limit else ''}
    """
    parametreler: dict = {}
    if slug:
        parametreler["slug"] = slug
    if limit:
        parametreler["limit"] = limit
    with conn.cursor(row_factory=psycopg.rows.dict_row) as cur:
        cur.execute(sql, parametreler)
        return cur.fetchall()


def metin(satir: dict) -> str:
    """Tek kaynak metin: başlık, özet ve açıklama."""
    parcalar = [satir["ad"] + "."]
    ozet = (satir.get("ozet") or "").strip()
    aciklama = (satir.get("aciklama") or "").strip()
    if ozet:
        parcalar.append(ozet)
    if aciklama:
        parcalar.append(aciklama)
    return "\n\n".join(parcalar)


def bolum_metni(baslik: str, govde: str) -> str:
    """Bir bölümün seslendirilecek metni: başlık, sonra bölüm metni."""
    return f"{baslik.strip()}. {govde.strip()}"


def bolumlu_noktalar(conn: psycopg.Connection, limit: int | None,
                     slug: str | None, yenile: bool) -> list[dict]:
    """Bölümleri dolu, yayındaki noktalar."""
    kosul = ["n.aktif", "i.dil = 'tr'", "i.yayin_durumu = 'yayinda'",
             "i.bolumler IS NOT NULL", "jsonb_array_length(i.bolumler) >= 2"]
    if slug:
        kosul.append("n.slug = %(slug)s")
    if not yenile:
        # Bölüm sesi eksik olan noktalar: var olan bölüm sayısı, bölüm
        # sayısından azsa. Tek parça sesi olan nokta da bu koşula girer
        # (bölüm sesi sayısı 0), ama tek parça silinmez.
        kosul.append(
            "(SELECT count(DISTINCT m.bolum_sira) FROM medya m "
            "WHERE m.nokta_id = n.id AND m.tur = 'ses' "
            "AND m.bolum_sira IS NOT NULL AND m.dogrulama <> 'reddedildi')"
            " < jsonb_array_length(i.bolumler)"
        )
    sql = f"""
        SELECT n.id::text AS id, n.slug, n.ad, i.bolumler
        FROM nokta n
        JOIN icerik i ON i.nokta_id = n.id
        WHERE {' AND '.join(kosul)}
        ORDER BY n.ad
        {'LIMIT %(limit)s' if limit else ''}
    """
    parametreler: dict = {}
    if slug:
        parametreler["slug"] = slug
    if limit:
        parametreler["limit"] = limit
    with conn.cursor(row_factory=psycopg.rows.dict_row) as cur:
        cur.execute(sql, parametreler)
        return cur.fetchall()


def sure_olc(dosya: Path) -> int | None:
    """MP3 süresini ffprobe ile saniye cinsinden ölçer."""
    if not FFPROBE.exists():
        return None
    try:
        cikti = subprocess.run(
            [str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(dosya)],
            capture_output=True, text=True, timeout=60, check=True,
        ).stdout
    except (subprocess.SubprocessError, OSError):
        return None
    for satir in cikti.splitlines():
        satir = satir.strip()
        if not satir or satir.startswith("duration="):
            continue
        try:
            return max(1, round(float(satir)))
        except ValueError:
            continue
    return None


async def uret(metin_: str, hedef: Path) -> None:
    import edge_tts

    iletisim = edge_tts.Communicate(metin_, SES, rate=HIZ)
    await iletisim.save(str(hedef))


def yaz(conn: psycopg.Connection, satir: dict, dosya_adi: str, saniye: int,
        bolum_sira: int | None = None, bolum_baslik: str | None = None) -> str:
    """medya satırını ekler, anlatım süresini günceller; medya kimliğini döndürür.

    Bölümlü kipte `bolum_sira` / `bolum_baslik` yazılır ve
    `icerik.anlatim_suresi_sn` bölümlerin toplamı olarak güncellenir.
    """
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans, lisans_metni,
                               yukleyen, dogrulama, bolum_sira, bolum_baslik,
                               sure_sn)
            VALUES (%(nokta_id)s::uuid, 'ses', %(dosya_yolu)s, %(lisans)s,
                    %(lisans_metni)s, %(yukleyen)s, 'bekliyor',
                    %(bolum_sira)s, %(bolum_baslik)s, %(sure_sn)s)
            RETURNING id::text
            """,
            {
                "nokta_id": satir["id"],
                "dosya_yolu": f"/medya-dosya/{dosya_adi}",
                "lisans": LISANS,
                "lisans_metni": LISANS_METNI,
                "yukleyen": YUKLEYEN,
                "bolum_sira": bolum_sira,
                "bolum_baslik": bolum_baslik,
                "sure_sn": saniye,
            },
        )
        medya_id = cur.fetchone()[0]
        if bolum_sira is None:
            cur.execute(
                "UPDATE icerik SET anlatim_suresi_sn = %s "
                "WHERE nokta_id = %s::uuid AND dil = 'tr'",
                (saniye, satir["id"]),
            )
        else:
            cur.execute(
                "UPDATE icerik SET anlatim_suresi_sn = ("
                "  SELECT sum(m.sure_sn) FROM medya m"
                "   WHERE m.nokta_id = %s::uuid AND m.tur = 'ses'"
                "     AND m.bolum_sira IS NOT NULL AND m.dogrulama <> 'reddedildi'"
                ") WHERE nokta_id = %s::uuid AND dil = 'tr'",
                (satir["id"], satir["id"]),
            )
    return medya_id


async def bolumlu_tur(conn: psycopg.Connection, secenek) -> int:
    """Her bölüm için ayrı ses üretir (`--bolumlu`)."""
    satirlar = bolumlu_noktalar(conn, secenek.limit, secenek.slug, secenek.yenile)
    print(f"bölümlü ses üretilecek nokta: {len(satirlar)}")
    if not satirlar:
        return 0

    basarili_nokta = 0
    basarili_bolum = 0
    toplam_saniye = 0
    for i, satir in enumerate(satirlar, 1):
        bolumler = satir["bolumler"] or []
        if secenek.kuru:
            kr = sum(len(bolum_metni(b["baslik"], b["metin"])) for b in bolumler)
            print(f"  {i:>2}. {satir['slug']:<45} {len(bolumler)} bölüm {kr:>5} kr")
            continue

        # Var olan bölüm sıraları: `--yenile` yoksa atlanır, böylece eksik
        # bölümler tamamlanır ve tekillik kısıtı çiğnenmez.
        with conn.cursor() as cur:
            cur.execute(
                "SELECT bolum_sira FROM medya WHERE nokta_id = %s::uuid "
                "AND tur = 'ses' AND bolum_sira IS NOT NULL "
                "AND dogrulama <> 'reddedildi'",
                (satir["id"],),
            )
            var_olan = {r[0] for r in cur.fetchall()}

        yazilan = 0
        for sira, bolum in enumerate(bolumler):
            if sira in var_olan and not secenek.yenile:
                yazilan += 1
                continue
            govde = bolum_metni(bolum["baslik"], bolum["metin"])
            dosya_adi = f"ses-{satir['slug']}-b{sira + 1}-{uuid.uuid4().hex[:8]}.mp3"
            hedef = YUKLEME / dosya_adi
            try:
                await uret(govde, hedef)
            except Exception as hata:  # ağ hatası tek bölümü düşürsün, turu değil
                print(f"  {i:>2}. {satir['slug']:<45} b{sira + 1} HATA {hata}")
                continue

            saniye = sure_olc(hedef)
            if saniye is None:
                print(f"  {i:>2}. {satir['slug']:<45} b{sira + 1} sure olculemedi")
                hedef.unlink(missing_ok=True)
                continue

            yaz(conn, satir, dosya_adi, saniye, sira, bolum["baslik"])
            yazilan += 1
            basarili_bolum += 1
            toplam_saniye += saniye
            print(f"  {i:>2}. {satir['slug']:<45} b{sira + 1} {saniye:>4} sn "
                  f"{hedef.stat().st_size // 1024:>4} kB")

        if yazilan == len(bolumler) and bolumler:
            basarili_nokta += 1

    print(f"\nuretilen: {basarili_nokta}/{len(satirlar)} nokta, "
          f"{basarili_bolum} bölüm  "
          f"toplam sure: {toplam_saniye // 60}:{toplam_saniye % 60:02d}")
    return 0 if basarili_nokta or secenek.kuru else 1


async def main() -> int:
    ap = argparse.ArgumentParser(description="Sesli anlatım üret")
    ap.add_argument("--kuru", action="store_true", help="yazmadan dene")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--slug", default=None)
    ap.add_argument("--yenile", action="store_true",
                    help="var olan sesi de yeniden üret")
    ap.add_argument("--bolumlu", action="store_true",
                    help="bölüm başına ayrı ses üret (icerik.bolumler)")
    secenek = ap.parse_args()

    YUKLEME.mkdir(parents=True, exist_ok=True)
    conn = baglan()
    if secenek.bolumlu:
        return await bolumlu_tur(conn, secenek)

    satirlar = noktalar(conn, secenek.limit, secenek.slug, secenek.yenile)
    print(f"uretilecek nokta: {len(satirlar)}")
    if not satirlar:
        return 0

    basarili = 0
    toplam_saniye = 0
    for i, satir in enumerate(satirlar, 1):
        govde = metin(satir)
        kelime = len(govde.split())
        if secenek.kuru:
            print(f"  {i:>2}. {satir['slug']:<45} {kelime:>4} kelime")
            continue

        dosya_adi = f"ses-{satir['slug']}-{uuid.uuid4().hex[:8]}.mp3"
        hedef = YUKLEME / dosya_adi
        try:
            await uret(govde, hedef)
        except Exception as hata:  # ağ hatası tek noktayı düşürsün, turu değil
            print(f"  {i:>2}. {satir['slug']:<45} HATA {hata}")
            continue

        saniye = sure_olc(hedef)
        if saniye is None:
            print(f"  {i:>2}. {satir['slug']:<45} sure olculemedi")
            hedef.unlink(missing_ok=True)
            continue

        medya_id = yaz(conn, satir, dosya_adi, saniye)
        basarili += 1
        toplam_saniye += saniye
        print(f"  {i:>2}. {satir['slug']:<45} {kelime:>4} kelime "
              f"{saniye // 60}:{saniye % 60:02d}  {hedef.stat().st_size // 1024} kB "
              f"{medya_id[:8]}")

    print(f"\nuretilen: {basarili}/{len(satirlar)}  "
          f"toplam sure: {toplam_saniye // 60}:{toplam_saniye % 60:02d}")
    return 0 if basarili or secenek.kuru else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
