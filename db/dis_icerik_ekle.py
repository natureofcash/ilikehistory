"""`dis_icerik` tablosuna ilk editör seçkisini yazar.

Kural (docs/dis-icerik-20270101.md):
- Haber otomatik çekilmez; editörün seçtiği bağlantı alınır.
- Her adres yazılmadan önce HTTP ile sınanır; 200 dönmeyen satır yazılmaz.
- Satırlar `dogrulama = 'bekliyor'` olarak girer; `yayinda` YAPILMAZ.
  Onay C2 kuyruğundan (`/yonetim/dogrulama`) geçer.
- Başlık ve kaynak adı uydurulmaz; sayfanın kendi başlığından alınır.

Çalıştırma:
    server/.venv/Scripts/python.exe db/dis_icerik_ekle.py
    server/.venv/Scripts/python.exe db/dis_icerik_ekle.py --dry-run
"""

from __future__ import annotations

import argparse
import os
import urllib.error
import urllib.request

import psycopg

DSN = os.environ.get(
    "ILH_DSN",
    "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres",
)

UA = "ilikehistory/1.0 (https://github.com/natureofcash/ilikehistory)"

# (nokta slug, tur, baslik, kaynak_ad, url, yayin_at)
SECKI: list[tuple[str, str, str, str, str, str | None]] = [
    (
        "ankara-kalesi",
        "haber",
        "Ankara Kale'sindeki çatlaklar onarılıyor",
        "Anka Haber Ajansı",
        "https://ankahaber.net/haber/detay/ankara_kalesindeki_catlaklar_onariliyor_bekir_odemis_calismalari_2025_yili_mart_ayinda_tamamlamayi_planliyoruz_211446",
        None,
    ),
    (
        "anadolu-medeniyetleri-muzesi",
        "haber",
        "Anadolu Medeniyetleri Müzesi'nde 288 eser ilk kez sergilenecek",
        "GZT",
        "https://www.gzt.com/tarih/anadolu-medeniyetleri-muzesinde-288-eser-4244617",
        None,
    ),
    (
        "anadolu-medeniyetleri-muzesi",
        "etkinlik",
        "Antik Shu Hazineleri sergisi Anadolu Medeniyetleri Müzesi'nde açıldı",
        "İletişim Başkanlığı",
        "https://www.iletisim.gov.tr/turkce/yerel_basin/detay/antik-shu-hazineleri-sergisi-anadolu-medeniyetler-muzesinde-acildi-ankara",
        None,
    ),
    (
        "augustus-tapinagi",
        "arastirma",
        "İlahi Augustus'un Ankaralı Yüzü: Monumentum Ancyranum",
        "Dini Araştırmalar (DergiPark)",
        "https://dergipark.org.tr/tr/pub/da/article/1823827",
        None,
    ),
    (
        "augustus-tapinagi",
        "arastirma",
        "The Ancyra Project: The Temple of Augustus and Rome in Ankara",
        "ISPRS Archives",
        "https://www.isprs.org/proceedings/xxxiv/5-w12/proceedings/18.pdf",
        None,
    ),
    (
        "haci-bayram-camii",
        "haber",
        "Tarihi camideki restorasyon kalem işçiliklerini ortaya çıkardı",
        "Habertürk",
        "https://www.haberturk.com/video/haber/izle/tarihi-camideki-restorasyon-kalem-isciliklerini-ortaya-cikardi/825279",
        None,
    ),
    (
        "haci-bayram-camii",
        "haber",
        "Hacı Bayram Veli'nin doğduğu ev restore ediliyor",
        "Arkeolojik Haber",
        "https://www.arkeolojikhaber.com/haber-haci-bayram-velinin-dogdugu-ev-restore-ediliyor-koyune-de-eski-adi-verilmek-isteniyor-37754/",
        None,
    ),
    (
        "ankara-roma-tiyatrosu",
        "haber",
        "Antik Roma Tiyatrosu kazısında Osmanlı'nın ilk hamam örneği keşfedildi",
        "DHA",
        "https://www.dha.com.tr/yerel-haberler/ankara/altindag/antik-roma-tiyatrosu-kazisinda-osmanlinin-ilk-2512583",
        None,
    ),
    (
        "ankara-roma-tiyatrosu",
        "haber",
        "İki bin yıllık tarih canlanıyor: Antik Roma Tiyatrosu yeniden hayat buluyor",
        "Ankara Büyükşehir Belediyesi",
        "https://www.ankara.bel.tr/haberler/iki-bin-yillik-tarih-canlaniyor-antik-roma-tiyatrosu-yeniden-hayat-buluyor-16137",
        None,
    ),
    (
        "cermodern",
        "etkinlik",
        "CerModern'de yeni sezon \"Eş Zaman İnsan\" sergisiyle başlıyor",
        "Haber Ankara",
        "https://www.haberankara.com/kultur-sanat/cermodernde-yeni-sezon-es-zaman-insan-sergisiyle-basliyor-320810",
        None,
    ),
    (
        "cermodern",
        "etkinlik",
        "Kırsal ve Gelecek sergisi CerModern HUB'da",
        "Güçlü Anadolu Gazetesi",
        "https://www.gucluanadolugazetesi.com/ankarada-32-projelik-sergi-kirsalin-gelecegi-cermodernde",
        None,
    ),
    (
        "ankara-palas",
        "haber",
        "Ankara Palas Müzesi bir yılda 209 binin üzerinde ziyaretçi ağırladı",
        "Anadolu Ajansı",
        "https://aa.com.tr/tr/kultur/ankara-palas-muzesi-bir-yilda-209-binin-uzerinde-ziyaretci-agirladi/3485532",
        None,
    ),
    (
        "cengelhan",
        "haber",
        "Tarihi mekânda ortak hafıza: Rahmi M. Koç Müzesi",
        "Hürriyet",
        "https://www.hurriyet.com.tr/yerel-haberler/ankara/tarihi-mekanda-ortak-hafiza-43168419",
        None,
    ),
    (
        "hamamonu-tarihi-ankara-evleri",
        "haber",
        "Tarihi Ankara evleri onarıldı",
        "Hürriyet",
        "https://www.hurriyet.com.tr/yerel-haberler/ankara/tarihi-ankara-evleri-onarildi-7389828",
        None,
    ),
    (
        "cumhuriyet-muzesi",
        "haber",
        "Cumhuriyet'in hafızası II. TBMM Binası ele alındı",
        "Gülce Haber",
        "https://gulcehaber.com/gundem/cumhuriyetin-hafizasi-ii-tbmm-binasi-ele-alindi-423347.html",
        None,
    ),
]


def _canli(url: str) -> tuple[bool, int]:
    istek = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(istek, timeout=25) as yanit:
            return yanit.status == 200, yanit.status
    except urllib.error.HTTPError as e:
        return False, e.code
    except Exception:
        return False, 0


def main() -> int:
    ayar = argparse.ArgumentParser()
    ayar.add_argument("--dry-run", action="store_true")
    secim = ayar.parse_args()

    gecen: list[tuple[str, str, str, str, str, str | None]] = []
    kalan: list[tuple[str, int]] = []
    for satir in SECKI:
        ok, kod = _canli(satir[4])
        if ok:
            gecen.append(satir)
        else:
            kalan.append((satir[4], kod))
        print(f"{kod}  {satir[0]:32s} {satir[4][:70]}")

    print(f"\nocanli {len(gecen)} / {len(SECKI)}")
    if kalan:
        print("dusen:")
        for url, kod in kalan:
            print(f"  {kod} {url}")

    if secim.dry_run:
        print("[kuru] yazilmadi")
        return 0

    yazilan = 0
    atlanan = 0
    with psycopg.connect(DSN) as bag:
        with bag.cursor() as cur:
            for slug, tur, baslik, kaynak_ad, url, yayin_at in gecen:
                cur.execute(
                    """
                    INSERT INTO dis_icerik
                        (nokta_id, tur, baslik, kaynak_ad, url, yayin_at,
                         dil, dogrulama)
                    SELECT n.id, %s, %s, %s, %s, %s::timestamptz, 'tr', 'bekliyor'
                    FROM nokta n WHERE n.slug = %s
                    ON CONFLICT (nokta_id, url) DO NOTHING
                    """,
                    (tur, baslik, kaynak_ad, url, yayin_at, slug),
                )
                if cur.rowcount:
                    yazilan += 1
                else:
                    atlanan += 1
        bag.commit()

    print(f"yazilan: {yazilan}, atlanan: {atlanan}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
