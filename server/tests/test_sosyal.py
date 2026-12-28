"""E6/E7 — sosyal paylaşım bağlantıları ve önizleme sayfası testleri."""

from __future__ import annotations

from app import sosyal


def test_baslik_metni_parcalari_birlestirir():
    assert sosyal.baslik_metni("Ankara Kalesi") == "Ankara Kalesi"
    assert (
        sosyal.baslik_metni("Ankara Kalesi", "Altındağ", 1893)
        == "Ankara Kalesi · Altındağ · 1893"
    )


def test_paylasim_metni_karsilastirma_demez():
    """Plan satır 187: metin 'karşılaştırma' iddiası taşımaz."""
    metin = sosyal.paylasim_metni("Ankara Kalesi", "Altındağ", 1893, arsiv=True)
    assert "1893 yılında çekilmiş" in metin
    assert "karşılaştır" not in metin.lower()
    assert "#ILikeHistory" in metin


def test_paylasim_metni_yilsiz():
    metin = sosyal.paylasim_metni("Pirinç Han")
    assert metin.startswith("Pirinç Han.")
    assert "yılında" not in metin


def test_kunye_metni_lisans_adresini_ekler():
    satir = sosyal.kunye_metni(
        "LordReco", "CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"
    )
    assert satir.startswith("LordReco · CC BY-SA 4.0")
    assert satir.endswith(")")


def test_kunye_metni_bos_alanlarda_uydurmaz():
    assert sosyal.kunye_metni(None, None, None) == "Kaynak bilinmiyor"


def test_kampanyali_etiketi_bir_kez_ekler():
    ilk = sosyal.kampanyali("https://ornek.test/?nokta=x", "x")
    assert "utm_source=x" in ilk
    assert sosyal.kampanyali(ilk, "whatsapp") == ilk


def test_kampanyali_soru_isareti_yoksa_ekler():
    assert "?utm_source=" in sosyal.kampanyali("https://ornek.test/paylas/x", "x")


def test_baglantilar_yedi_kanal_ve_kacisli_adres():
    b = sosyal.baglantilar(
        "https://ornek.test/?nokta=ankara-kalesi",
        "Ankara Kalesi · Altındağ · 1893",
        "Metin #ILikeHistory",
        "https://ornek.test/f.jpg",
        "/medya-video/ankara-kalesi.mp4",
    )
    for kanal in ("x", "whatsapp", "telegram", "facebook", "instagram", "tiktok", "linkedin", "reddit", "eposta"):
        assert kanal in b, kanal
        assert " " not in b[kanal], f"{kanal}: kaçışsız boşluk"
    assert b["gorsel"] == "https://ornek.test/f.jpg"
    assert b["video"].endswith(".mp4")
    # Türkçe karakterler yüzde kodlamasına dönmüş olmalı.
    assert "%C3%96" in b["x"] or "%C4%B1" in b["x"] or "%C3%BC" in b["x"]


def test_baglantilar_instagram_ve_tiktok_elle_kanal():
    b = sosyal.baglantilar("https://ornek.test/", "a", "b")
    assert b["instagram"] == "https://www.instagram.com/"
    assert "tiktok.com/upload" in b["tiktok"]
    assert sosyal.ELLE_KANALLAR == ("instagram", "tiktok")


def test_baglantilar_video_yoksa_anahtar_yok():
    b = sosyal.baglantilar("https://ornek.test/", "a", "b")
    assert "video" not in b and "gorsel" not in b


def test_onizleme_etiketi_gorselsiz_ozet_karti():
    o = sosyal.onizleme_etiketi("Başlık", "Açıklama", None, "https://ornek.test/")
    assert o["og:title"] == "Başlık"
    assert o["twitter:card"] == "summary"
    assert "og:image" not in o


def test_onizleme_etiketi_gorselli_buyuk_kart():
    o = sosyal.onizleme_etiketi("B", "A", "https://ornek.test/f.jpg", "https://ornek.test/")
    assert o["og:image"] == "https://ornek.test/f.jpg"
    assert o["twitter:card"] == "summary_large_image"


def test_sosyal_ucu_arsiv_fotografini_secer(istemci):
    yanit = istemci.get("/noktalar/ankara-kalesi/sosyal")
    assert yanit.status_code == 200
    d = yanit.json()
    assert d["slug"] == "ankara-kalesi"
    assert "1893" in d["baslik"]
    assert "karşılaştır" not in d["metin"].lower()
    assert d["gorsel"].startswith("http")
    assert d["video"] == "/medya-video/ankara-kalesi.mp4"
    assert set(d["baglantilar"]) >= {"x", "whatsapp", "telegram", "facebook"}
    assert d["onizleme"]["og:title"] == d["baslik"]


def test_sosyal_ucu_olmayan_slug_404(istemci):
    assert istemci.get("/noktalar/yok-boyle-nokta/sosyal").status_code == 404


def test_paylas_sayfasi_onizleme_etiketleri(istemci):
    yanit = istemci.get("/paylas/ankara-kalesi")
    assert yanit.status_code == 200
    html = yanit.text
    assert 'property="og:title"' in html
    assert 'name="twitter:card"' in html
    assert "Arşiv · 1893" in html
    assert "karşılaştırması" in html  # uyarı satırı: sunulmadığını söyler
    assert "1893 yılında çekilmiş" in html


def test_paylas_sayfasi_olmayan_slug_404(istemci):
    assert istemci.get("/paylas/yok-boyle-nokta").status_code == 404


def test_medya_video_yol_kacisi_404(istemci):
    assert istemci.get("/medya-video/..%2F..%2Fapp.py").status_code == 404
    assert istemci.get("/medya-video/app.py").status_code == 404
