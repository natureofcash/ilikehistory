"""E5 — 9:16 dikey kısa video üretir: bugün → geçmiş → bugün.

Akış (ses varsa süresi video süresi olur, yoksa 12 sn):

    güncel fotoğraf (3.6 sn) → arşiv fotoğrafı (3.6 sn) → güncel fotoğraf (3.6 sn)

Her segment 1080×1920 kareye ortadan kırpılır (`scale` + `crop`), hafif
zoompan ile hareket eder, aralarında 0.4 sn çapraz geçiş (`xfade`) vardır.
Üstte marka, altta yer adı ve ilçe · yıl yazar; arşiv segmentinde kehribar
"Arşiv · 1893" etiketi durur. Ses varsa (`medya.tur='ses'`, `onaylandi`)
alttan çalar.

Doğruluk kuralı (plan satır 187): video "karşılaştırma" sunmaz; arşiv
fotoğrafı kendi yılıyla, güncel fotoğraf "Bugün" etiketiyle çıkar.

Çalıştırma:
    server/.venv/Scripts/python.exe db/video_uret.py --kuru
    server/.venv/Scripts/python.exe db/video_uret.py --slug ankara-kalesi
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import urllib.request

import psycopg
from psycopg.rows import dict_row

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)
UA = "ILikeHistory/0.1 (https://github.com/natureofcash/ilikehistory)"
FFMPEG = os.environ.get("ILH_FFMPEG", "C:/ffmpeg/bin/ffmpeg.exe")

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI_DIZINI = os.path.join(KOK, "server", "yuklemeler", "video")
FONT_BASLIK = os.path.join(KOK, "app", "assets", "fonts", "Lora.ttf")
FONT_GOVDE = os.path.join(KOK, "app", "assets", "fonts", "Inter.ttf")

GEN, YUK = 1080, 1920
SEG = 3.6
GECIS = 0.4


def _indir(url: str, hedef: str) -> str:
    if os.path.exists(hedef) and os.path.getsize(hedef) > 1024:
        return hedef
    istek = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(istek, timeout=60) as y, open(hedef, "wb") as f:
        f.write(y.read())
    return hedef


def _calistir(komut: list[str]) -> None:
    sonuc = subprocess.run(komut, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
    if sonuc.returncode != 0:
        raise RuntimeError((sonuc.stderr or "")[-1200:])


def _yol(p: str) -> str:
    """ffmpeg süzgeç deyiminde Windows yolunu kaçırır."""
    return p.replace("\\", "/").replace(":", "\\:")


def _metin_dosyasi(dizin: str, ad: str, metin: str) -> str:
    yol = os.path.join(dizin, ad + ".txt")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)
    return yol


def segment(ft: str, kaynak: str, sure: float, etiket: str, cikti: str) -> None:
    """Tek segment: kırp, marka şeridi ve alt etiket.

    `zoompan` 2160×3840 karede çok yavaş (tek video 10 dakikayı aştı);
    hareket yerine sabit kırpma kullanılıyor, hız 20 kat artıyor.
    """
    olcek = (
        f"scale={GEN}:{YUK}:force_original_aspect_ratio=increase,"
        f"crop={GEN}:{YUK}"
    )
    marka = _metin_dosyasi(ft, "marka", "I Like History")
    yer = _metin_dosyasi(ft, "yer", etiket)
    suzgec = (
        f"{olcek},"
        f"drawbox=x=0:y=0:w={GEN}:h=210:color=0x1B3A34@0.72:t=fill,"
        f"drawbox=x=0:y=h-260:w={GEN}:h=260:color=0x1B3A34@0.72:t=fill,"
        f"drawtext=fontfile='{_yol(FONT_BASLIK)}':textfile='{_yol(marka)}':"
        f"fontcolor=0xF7F2E8:fontsize=54:x=60:y=80,"
        f"drawtext=fontfile='{_yol(FONT_GOVDE)}':textfile='{_yol(yer)}':"
        f"fontcolor=0xF7F2E8:fontsize=44:x=60:y=h-170,"
        f"format=yuv420p"
    )
    _calistir([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-t", f"{sure}", "-i", kaynak,
        "-vf", suzgec, "-r", "25", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "22", "-pix_fmt", "yuv420p", cikti,
    ])


def birlestir(ft: str, parcalar: list[str], ses: str | None, sure: float,
              cikti: str, parca_sure: float) -> None:
    """Segmentleri çapraz geçişle birleştirir, varsa sesi altına koyar."""
    girdi = []
    for p in parcalar:
        girdi += ["-i", p]
    suzgec = []
    onceki = "0:v"
    for i in range(1, len(parcalar)):
        etiket = f"v{i}"
        ofset = (parca_sure - GECIS) * i
        suzgec.append(
            f"[{onceki}][{i}:v]xfade=transition=fade:duration={GECIS}:"
            f"offset={ofset:.2f}[{etiket}]"
        )
        onceki = etiket
    zincir = ";".join(suzgec)
    komut = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"] + girdi
    if ses:
        komut += ["-i", ses]
        ses_indis = len(parcalar)
        zincir += f";[{onceki}]trim=duration={sure}[vout]"
        zincir += (
            f";[{ses_indis}:a]atrim=0:{sure},afade=t=out:st={max(0, sure - 1.2):.2f}:"
            f"d=1.2[aout]"
        )
        komut += ["-filter_complex", zincir, "-map", "[vout]", "-map", "[aout]",
                  "-c:a", "aac", "-b:a", "128k"]
    else:
        zincir += f";[{onceki}]trim=duration={sure}[vout]"
        komut += ["-filter_complex", zincir, "-map", "[vout]"]
    komut += ["-t", f"{sure}", "-c:v", "libx264", "-preset", "veryfast",
              "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
              cikti]
    _calistir(komut)


def main() -> int:
    kuru = "--kuru" in sys.argv
    slug = None
    if "--slug" in sys.argv:
        slug = sys.argv[sys.argv.index("--slug") + 1]

    with psycopg.connect(DSN, row_factory=dict_row) as bag:
        with bag.cursor() as cur:
            cur.execute(
                """
                SELECT n.slug, n.ad, n.ilce, n.kategori,
                       i.anlatim_suresi_sn,
                       (SELECT json_agg(json_build_object(
                                   'url', m.dosya_yolu,
                                   'cekim', m.cekim_at,
                                   'arsiv', m.arsiv_turu
                               ) ORDER BY m.cekim_at)
                          FROM medya m
                         WHERE m.nokta_id = n.id AND m.tur = 'foto'
                           AND m.dogrulama = 'onaylandi') AS fotolar,
                       (SELECT m.dosya_yolu FROM medya m
                         WHERE m.nokta_id = n.id AND m.tur = 'ses'
                           AND m.dogrulama = 'onaylandi'
                         ORDER BY m.olusturma_at DESC LIMIT 1) AS ses
                  FROM nokta n
                  JOIN icerik i ON i.nokta_id = n.id AND i.dil = 'tr'
                 WHERE EXISTS (SELECT 1 FROM medya m
                                WHERE m.nokta_id = n.id
                                  AND m.arsiv_turu = 'arsiv')
                   AND (%(slug)s::text IS NULL OR n.slug = %(slug)s::text)
                 ORDER BY n.slug
                """,
                {"slug": slug},
            )
            noktalar = cur.fetchall()

    if not noktalar:
        print("arsiv fotografi olan nokta yok")
        return 1

    os.makedirs(CIKTI_DIZINI, exist_ok=True)
    for n in noktalar:
        fotolar = n["fotolar"] or []
        arsivler = [f for f in fotolar if f["arsiv"] == "arsiv"]
        gunceller = [f for f in fotolar if f["arsiv"] != "arsiv"]
        if not arsivler or not gunceller:
            print(f"  - {n['slug']:<24} atlandi: arsiv={len(arsivler)} guncel={len(gunceller)}")
            continue

        arsiv = arsivler[0]
        yil = (arsiv["cekim"] or "")[:4] or "Arşiv"
        guncel = gunceller[0]
        ses = n["ses"]
        if ses and not str(ses).startswith("http"):
            # DB'de ses adresi `/medya-dosya/<ad>`; dosya `server/yuklemeler/` altında.
            ad = str(ses).rstrip("/").split("/")[-1]
            ses = os.path.join(KOK, "server", "yuklemeler", ad)

        sure = float(n["anlatim_suresi_sn"] or 12)
        sure = max(9.0, min(sure, 60.0))
        # Üç segment + iki çapraz geçiş tam olarak `sure` saniye sürsün.
        parca_sure = (sure + 2 * GECIS) / 3
        cikti = os.path.join(CIKTI_DIZINI, f"{n['slug']}.mp4")

        if kuru:
            print(f"  + {n['slug']:<24} {sure:.0f} sn  arsiv={yil}  "
                  f"guncel={len(gunceller)}  ses={'var' if ses else 'yok'}")
            continue

        with tempfile.TemporaryDirectory() as ft:
            kaynaklar = []
            for i, f in enumerate([guncel, arsiv, guncel]):
                yol = os.path.join(ft, f"k{i}.jpg")
                _indir(f["url"], yol)
                kaynaklar.append(yol)

            parcalar = []
            for i, (yol, etiket) in enumerate([
                (kaynaklar[0], f"{n['ad']} · Bugün"),
                (kaynaklar[1], f"{n['ad']} · Arşiv {yil}"),
                (kaynaklar[2], f"{n['ad']} · Bugün"),
            ]):
                p = os.path.join(ft, f"s{i}.mp4")
                segment(ft, yol, parca_sure, etiket, p)
                parcalar.append(p)

            birlestir(ft, parcalar, ses if ses and os.path.exists(ses) else None,
                      sure, cikti, parca_sure)

        boyut = os.path.getsize(cikti)
        print(f"  + {n['slug']:<24} {sure:.0f} sn  {boyut / 1024:.0f} kB  {cikti}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
