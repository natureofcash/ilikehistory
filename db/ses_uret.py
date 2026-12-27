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


def yaz(conn: psycopg.Connection, satir: dict, dosya_adi: str, saniye: int) -> str:
    """medya satırını ekler, anlatım süresini günceller; medya kimliğini döndürür."""
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans, lisans_metni,
                               yukleyen, dogrulama)
            VALUES (%(nokta_id)s::uuid, 'ses', %(dosya_yolu)s, %(lisans)s,
                    %(lisans_metni)s, %(yukleyen)s, 'bekliyor')
            RETURNING id::text
            """,
            {
                "nokta_id": satir["id"],
                "dosya_yolu": f"/medya-dosya/{dosya_adi}",
                "lisans": LISANS,
                "lisans_metni": LISANS_METNI,
                "yukleyen": YUKLEYEN,
            },
        )
        medya_id = cur.fetchone()[0]
        cur.execute(
            "UPDATE icerik SET anlatim_suresi_sn = %s "
            "WHERE nokta_id = %s::uuid AND dil = 'tr'",
            (saniye, satir["id"]),
        )
    return medya_id


async def main() -> int:
    ap = argparse.ArgumentParser(description="Sesli anlatım üret")
    ap.add_argument("--kuru", action="store_true", help="yazmadan dene")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--slug", default=None)
    ap.add_argument("--yenile", action="store_true",
                    help="var olan sesi de yeniden üret")
    secenek = ap.parse_args()

    YUKLEME.mkdir(parents=True, exist_ok=True)
    conn = baglan()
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
