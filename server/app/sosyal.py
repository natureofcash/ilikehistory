"""E6 — Sosyal medya paylaşım bağlantıları ve metinleri.

Saf fonksiyonlar: ağ isteği yok, veritabanı yok. Hem API ucu hem yönetim
paneli hem de uygulama aynı kuralları kullanır (uygulama tarafı
`app/lib/servisler/sosyal.dart` içinde aynı kuralı yazar; iki taraf
`test_sosyal.py` ve `sosyal_test.dart` ile ayrı ayrı sınanır).

Doğruluk kuralı (plan satır 187): paylaşım metni "karşılaştırma" demez;
arşiv fotoğrafı kendi yılıyla anılır.
"""

from __future__ import annotations

import urllib.parse

# Paylaşım bağlantısına eklenen kampanya etiketi; hangi kanaldan geldiğini
# ayırt eder. Reklam izleme çerezi değil, yalnız kaynak adı.
UTM = "utm_source={kanal}&utm_medium=social&utm_campaign=ilikehistory"


def kampanyali(url: str, kanal: str) -> str:
    """Adrese kanal etiketi ekler; adreste zaten varsa dokunmaz."""
    if "utm_source=" in url:
        return url
    ayrac = "&" if "?" in url else "?"
    return f"{url}{ayrac}{UTM.format(kanal=kanal)}"


def _q(metin: str) -> str:
    return urllib.parse.quote(metin, safe="")


def baslik_metni(ad: str, ilce: str | None = None, yil: int | None = None) -> str:
    """Kart ve paylaşım başlığı: yer adı, ilçe, varsa fotoğrafın yılı."""
    parcalar = [ad]
    if ilce:
        parcalar.append(ilce)
    if yil:
        parcalar.append(str(yil))
    return " · ".join(parcalar)


def paylasim_metni(
    ad: str,
    ilce: str | None = None,
    yil: int | None = None,
    arsiv: bool = False,
) -> str:
    """Sosyal medya gövde metni.

    Arşiv fotoğrafında "1893'te çekilmiş fotoğraf" denir; "o gün ile bugün
    karşılaştırması" denmez — açı eşleşmesi doğrulanmadı.
    """
    yer = f"{ad}" + (f", {ilce}" if ilce else "")
    if arsiv and yil:
        ilk = f"{yer} — {yil} yılında çekilmiş bir fotoğraf."
    elif yil:
        ilk = f"{yer} — {yil} yılından bir kare."
    else:
        ilk = f"{yer}."
    return (
        f"{ilk} Geçtiğin her yerin bir hikâyesi var. "
        f"#ILikeHistory #Ankara #Tarih"
    )


def kunye_metni(
    sanatci: str | None, lisans_metni: str | None, lisans_url: str | None
) -> str:
    """Lisansın istediği atıf satırı: sanatçı · lisans · lisans adresi."""
    parcalar = [p for p in (sanatci, lisans_metni) if p]
    satir = " · ".join(parcalar) if parcalar else "Kaynak bilinmiyor"
    if lisans_url:
        satir = f"{satir} ({lisans_url})"
    return satir


def baglantilar(
    url: str,
    baslik: str,
    metin: str,
    gorsel: str | None = None,
    video: str | None = None,
) -> dict[str, str]:
    """Kanal başına paylaşım adresi.

    `gorsel` ve `video` yalnız X ve Telegram'da doğrudan kullanılamaz
    (onlar adresin önizlemesini çeker); yine de çağırana döndürülür ki
    kullanıcı elle ekleyebilsin.
    """
    kanallar = {
        "x": "https://twitter.com/intent/tweet?text={t}&url={u}",
        "whatsapp": "https://wa.me/?text={t}%20{u}",
        "telegram": "https://t.me/share/url?url={u}&text={t}",
        "facebook": "https://www.facebook.com/sharer/sharer.php?u={u}",
        "linkedin": "https://www.linkedin.com/sharing/share-offsite/?url={u}",
        "reddit": "https://www.reddit.com/submit?url={u}&title={t}",
        "eposta": "mailto:?subject={t}&body={m}%20{u}",
        # TikTok ve Instagram metin+bağlantı paylaşım adresi sunmuyor:
        # gönderi yalnız uygulamadan yüklenir. Bu iki kanalda metin panoya
        # kopyalanır ve site açılır; kullanıcı yapıştırır.
        "instagram": "https://www.instagram.com/",
        "tiktok": "https://www.tiktok.com/upload?lang=tr",
    }
    cikti: dict[str, str] = {}
    for kanal, kalip in kanallar.items():
        hedef = kampanyali(url, kanal)
        cikti[kanal] = kalip.format(
            u=_q(hedef), t=_q(baslik), m=_q(metin)
        )
    if gorsel:
        cikti["gorsel"] = gorsel
    if video:
        cikti["video"] = video
    return cikti


# Metin+bağlantı paylaşım adresi sunmayan kanallar: gönderi yalnız
# uygulamadan yüklenir. Bu iki kanalda metin panoya kopyalanır, site açılır.
ELLE_KANALLAR = ("instagram", "tiktok")


def onizleme_etiketi(baslik: str, aciklama: str, gorsel: str | None,
                     url: str) -> dict[str, str]:
    """Open Graph / Twitter Card etiketleri (E7 önizleme sayfası için)."""
    return {
        "og:type": "article",
        "og:site_name": "I Like History",
        "og:title": baslik,
        "og:description": aciklama,
        "og:url": url,
        **({"og:image": gorsel} if gorsel else {}),
        "twitter:card": "summary_large_image" if gorsel else "summary",
        "twitter:title": baslik,
        "twitter:description": aciklama,
        **({"twitter:image": gorsel} if gorsel else {}),
    }
