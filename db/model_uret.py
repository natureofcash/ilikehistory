"""F5 — basit GLB üretici: 3B model altyapısı için örnek model.

Harici araç (Blender, gltf-transform) kurmadan, elle geçerli bir glTF 2.0
binary (GLB) yazar. Model, Ankara Kalesi için kademeli bir taş kule
siluetidir: üç üst üste kutu, taş rengi tek malzeme.

Kullanım:
    python db/model_uret.py                # app/assets/models/ altına yazar
    python db/model_uret.py --dry-run      # yalnız ölçü basar
"""

from __future__ import annotations

import argparse
import json
import os
import struct

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI_DIZIN = os.path.join(KOK, "app", "assets", "models")

# Kademeli kule: (genişlik, yükseklik, derinlik, taban_y, renk)
KUTULAR = [
    (2.6, 1.2, 2.6, 0.0, (0.42, 0.38, 0.32, 1.0)),   # taban
    (1.9, 1.6, 1.9, 1.2, (0.50, 0.45, 0.38, 1.0)),   # gövde
    (1.2, 1.4, 1.2, 2.8, (0.56, 0.50, 0.42, 1.0)),   # üst kule
]

# F6 — ilk tarihî mekân canlandırmaları. Her model kendi kutu yığınıyla
# kurulur; hepsi aynı üreticiden geçer, ayrı araç gerekmez.
MODELLER: dict[str, list[tuple[float, float, float, float, tuple]]] = {
    "ankara-kalesi": KUTULAR,
    # Ankara Palas: alçak, geniş, simetrik iki kanat + orta giriş kütlesi.
    "ankara-palas": [
        (6.0, 0.5, 4.0, 0.0, (0.46, 0.42, 0.36, 1.0)),
        (5.2, 1.6, 3.4, 0.5, (0.55, 0.49, 0.41, 1.0)),
        (1.6, 2.2, 3.6, 0.5, (0.60, 0.53, 0.44, 1.0)),
        (6.0, 0.4, 4.0, 2.1, (0.42, 0.37, 0.31, 1.0)),
    ],
    # Hamamönü evi: dar cephe, yüksek gövde, çıkma ve geniş saçak.
    "hamamonu-evi": [
        (3.0, 0.6, 3.0, 0.0, (0.44, 0.40, 0.34, 1.0)),
        (2.6, 2.0, 2.6, 0.6, (0.62, 0.55, 0.45, 1.0)),
        (3.0, 0.7, 3.0, 2.6, (0.58, 0.51, 0.42, 1.0)),
        (2.2, 1.0, 2.2, 3.3, (0.52, 0.46, 0.38, 1.0)),
    ],
    # Roma Hamamı: alçak taş platform, uzun gövde, iki sıcak bölme.
    "roma-hamami": [
        (7.0, 0.5, 5.0, 0.0, (0.47, 0.44, 0.38, 1.0)),
        (6.2, 1.4, 4.2, 0.5, (0.54, 0.50, 0.43, 1.0)),
        (2.4, 1.8, 2.4, 1.9, (0.59, 0.54, 0.46, 1.0)),
        (2.4, 1.8, 2.4, 1.9, (0.59, 0.54, 0.46, 1.0)),
    ],
}
# Dördüncü kutunun yanına ikinci bir kütle: konumu kaydır.
KAYDIRMALAR = {"roma-hamami": {3: (2.4, 0.0, 0.0)}}

YUZEYLER = [
    (0, 1, 2), (0, 2, 3),   # ön
    (4, 6, 5), (4, 7, 6),   # arka
    (0, 4, 5), (0, 5, 1),   # sol
    (3, 2, 6), (3, 6, 7),   # sağ
    (0, 3, 7), (0, 7, 4),   # alt
    (1, 5, 6), (1, 6, 2),   # üst
]


def _kutu(w: float, h: float, d: float, y: float, kaydir=(0.0, 0.0, 0.0)):
    """Bir kutunun 8 köşesi, 6 yüzeyi ve yüzey normalleri."""
    x, z = w / 2, d / 2
    kx, ky, kz = kaydir
    konumlar = [
        (-x + kx, y + ky, z + kz), (x + kx, y + ky, z + kz),
        (x + kx, y + h + ky, z + kz), (-x + kx, y + h + ky, z + kz),
        (-x + kx, y + ky, -z + kz), (x + kx, y + ky, -z + kz),
        (x + kx, y + h + ky, -z + kz), (-x + kx, y + h + ky, -z + kz),
    ]
    normaller = [
        (0, 0, 1), (0, 0, -1), (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0),
    ]
    # Her yüzey için ayrı köşe: düz gölgeleme (flat shading).
    poz, nor, idx = [], [], []
    for i, (a, b, c) in enumerate(YUZEYLER):
        n = normaller[i // 2]
        taban = len(poz)
        for v in (a, b, c):
            poz.append(konumlar[v])
            nor.append(n)
        idx.extend([taban, taban + 1, taban + 2])
    return poz, nor, idx


def _birlesik(ad: str):
    kutular = MODELLER[ad]
    kaydirma = KAYDIRMALAR.get(ad, {})
    poz, nor, idx, malzeme = [], [], [], []
    for sira, (w, h, d, y, renk) in enumerate(kutular):
        p, n, i = _kutu(w, h, d, y, kaydirma.get(sira, (0.0, 0.0, 0.0)))
        ofset = len(poz)
        poz.extend(p)
        nor.extend(n)
        idx.extend(x + ofset for x in i)
        malzeme.append(renk)
    return poz, nor, idx, malzeme


def _bayt(veri: bytes, hizalama: int = 4, dolgu: bytes = b"\x00") -> bytes:
    kalan = (-len(veri)) % hizalama
    return veri + dolgu * kalan


def glb_uret(ad: str = "ankara-kalesi") -> bytes:
    poz, nor, idx, _ = _birlesik(ad)

    konum_bayt = b"".join(struct.pack("<3f", *p) for p in poz)
    normal_bayt = b"".join(struct.pack("<3f", *n) for n in nor)
    indeks_bayt = b"".join(struct.pack("<H", i) for i in idx)

    ikili = b""
    parcalar = []
    for ad, veri, hedef in (
        ("POSITION", konum_bayt, 34962),
        ("NORMAL", normal_bayt, 34962),
        ("indices", indeks_bayt, 34963),
    ):
        ofset = len(ikili)
        ikili += _bayt(veri)
        parcalar.append((ad, ofset, len(veri), hedef))

    # Sınır kutusu (accessor.min / max zorunlu).
    minx = min(p[0] for p in poz)
    miny = min(p[1] for p in poz)
    minz = min(p[2] for p in poz)
    maxx = max(p[0] for p in poz)
    maxy = max(p[1] for p in poz)
    maxz = max(p[2] for p in poz)

    erisimler = []
    for ad, ofset, uzunluk, hedef in parcalar:
        if ad == "indices":
            erisimler.append({
                "bufferView": len(erisimler),
                "componentType": 5123,
                "count": uzunluk // 2,
                "type": "SCALAR",
            })
        else:
            erisimler.append({
                "bufferView": len(erisimler),
                "componentType": 5126,
                "count": uzunluk // 12,
                "type": "VEC3",
                "min": [minx, miny, minz] if ad == "POSITION" else None,
                "max": [maxx, maxy, maxz] if ad == "POSITION" else None,
            })
    # None alanları temizle.
    for e in erisimler:
        for k in ("min", "max"):
            if e.get(k) is None:
                e.pop(k, None)

    gltf = {
        "asset": {"version": "2.0", "generator": "ilikehistory/db/model_uret.py"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": ad}],
        "meshes": [{
            "name": "kule",
            "primitives": [{
                "attributes": {"POSITION": 0, "NORMAL": 1},
                "indices": 2,
                "material": 0,
            }],
        }],
        "materials": [{
            "name": "tas",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.50, 0.45, 0.38, 1.0],
                "metallicFactor": 0.0,
                "roughnessFactor": 0.85,
            },
        }],
        "buffers": [{"byteLength": len(ikili)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": ofset, "byteLength": uzunluk, "target": hedef}
            for _, ofset, uzunluk, hedef in parcalar
        ],
        "accessors": erisimler,
    }

    json_bayt = _bayt(json.dumps(gltf, separators=(",", ":")).encode("utf-8"),
                      dolgu=b" ")
    ikili = _bayt(ikili)

    toplam = 12 + 8 + len(json_bayt) + 8 + len(ikili)
    bas = struct.pack("<III", 0x46546C67, 2, toplam)
    json_bas = struct.pack("<II", len(json_bayt), 0x4E4F534A)
    bin_bas = struct.pack("<II", len(ikili), 0x004E4942)
    return bas + json_bas + json_bayt + bin_bas + ikili


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ad", default=None, help="tek model; yoksa hepsi")
    a = ap.parse_args()

    adlar = [a.ad] if a.ad else list(MODELLER)
    for ad in adlar:
        if ad not in MODELLER:
            print(f"bilinmeyen model: {ad}")
            return 2
        veri = glb_uret(ad)
        poz, nor, idx, _ = _birlesik(ad)
        print(f"{ad}: kutu {len(MODELLER[ad])} · kokse {len(poz)} "
              f"· ucgen {len(idx) // 3} · glb {len(veri)} bayt")
        if a.dry_run:
            continue
        os.makedirs(CIKTI_DIZIN, exist_ok=True)
        yol = os.path.join(CIKTI_DIZIN, f"{ad}.glb")
        with open(yol, "wb") as f:
            f.write(veri)
        print(f"  yazildi: {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
