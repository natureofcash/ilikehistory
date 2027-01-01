"""API sözleşme testleri.

Canlı PostgreSQL + PostGIS gerektirir (port 5433, veritabanı ilikehistory).
Veritabanı yoksa testler `pytest.skip` ile atlanır, böylece CI'da servis
kaldırılmadan da paket kırılmaz.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.veritabani import saglik_kontrolu


def _db_var() -> bool:
    try:
        saglik_kontrolu()
        return True
    except Exception:  # noqa: BLE001
        return False


pytestmark = pytest.mark.skipif(
    not _db_var(), reason="PostgreSQL/PostGIS ayakta değil (port 5433)"
)


@pytest.fixture(scope="module")
def istemci():
    with TestClient(app) as c:
        yield c


def test_saglik(istemci):
    yanit = istemci.get("/saglik")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert govde["durum"] == "ayakta"
    assert govde["veritabani"] == "ilikehistory"
    assert govde["postgis"].startswith("3.")
    assert govde["nokta_sayisi"] >= 150


def test_noktalar_varsayilan(istemci):
    yanit = istemci.get("/noktalar")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert govde["sayfalama"]["toplam"] >= 150
    assert govde["sayfalama"]["offset"] == 0
    assert len(govde["noktalar"]) <= govde["sayfalama"]["limit"]
    ilk = govde["noktalar"][0]
    for alan in ("id", "slug", "ad", "enlem", "boylam", "kategori"):
        assert alan in ilk


def test_noktalar_sayfalama(istemci):
    bir = istemci.get("/noktalar?limit=5&offset=0").json()
    iki = istemci.get("/noktalar?limit=5&offset=5").json()
    assert len(bir["noktalar"]) == 5
    assert len(iki["noktalar"]) == 5
    assert {n["slug"] for n in bir["noktalar"]}.isdisjoint(
        {n["slug"] for n in iki["noktalar"]}
    )


def test_noktalar_ilce_suzgeci(istemci):
    govde = istemci.get("/noktalar?ilce=Altındağ&limit=500").json()
    # 14 nokta db/ilce_duzelt.sql ile Altındağ'a yazıldı: 40 -> 54.
    assert govde["sayfalama"]["toplam"] == 54
    assert all(n["ilce"] == "Altındağ" for n in govde["noktalar"])


def test_noktalar_kategori_suzgeci(istemci):
    govde = istemci.get("/noktalar?kategori=muze&limit=500").json()
    assert govde["sayfalama"]["toplam"] > 0
    assert all(n["kategori"] == "muze" for n in govde["noktalar"])


def test_noktalar_arama(istemci):
    govde = istemci.get("/noktalar?arama=kale&limit=500").json()
    assert govde["sayfalama"]["toplam"] >= 1
    assert any("Kale" in n["ad"] for n in govde["noktalar"])


def test_nokta_detay(istemci):
    yanit = istemci.get("/noktalar/ankara-kalesi")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert govde["slug"] == "ankara-kalesi"
    assert govde["ad"] == "Ankara Kalesi"
    assert govde["kategori"] == "kale"
    assert "youtube_ref" in govde


def test_nokta_detay_404(istemci):
    assert istemci.get("/noktalar/yok-boyle-nokta").status_code == 404


def test_yakin(istemci):
    govde = istemci.get(
        "/yakin?enlem=39.9417&boylam=32.8644&yaricap_m=1000&limit=100"
    ).json()
    assert govde["yaricap_m"] == 1000
    assert govde["toplam"] >= 1
    mesafeler = [n["mesafe_m"] for n in govde["noktalar"]]
    assert mesafeler == sorted(mesafeler), "yakından uzağa sıralı olmalı"
    assert all(m <= 1000 for m in mesafeler)
    assert govde["noktalar"][0]["slug"] == "ankara-kalesi"


def test_yakin_dar_yaricap_daha_az(istemci):
    genis = istemci.get("/yakin?enlem=39.9417&boylam=32.8644&yaricap_m=5000").json()
    dar = istemci.get("/yakin?enlem=39.9417&boylam=32.8644&yaricap_m=200").json()
    assert dar["toplam"] <= genis["toplam"]


def test_kategoriler(istemci):
    govde = istemci.get("/kategoriler").json()
    assert len(govde) >= 5
    adlar = {k["kategori"] for k in govde}
    assert "anit" in adlar and "muze" in adlar
    assert all(k["adet"] > 0 for k in govde)


@pytest.mark.parametrize(
    "yol",
    [
        "/noktalar?limit=0",
        "/noktalar?limit=9999",
        "/noktalar?offset=-1",
        "/yakin?enlem=200&boylam=32",
        "/yakin?enlem=39.9&boylam=200",
    ],
)
def test_gecersiz_parametre_422(istemci, yol):
    assert istemci.get(yol).status_code == 422


# ── B3, B4, B5 uçları ─────────────────────────────────────────


def test_kisiler_bos_liste(istemci):
    yanit = istemci.get("/kisiler")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert "sayfalama" in govde and "kisiler" in govde
    assert govde["sayfalama"]["offset"] == 0
    assert isinstance(govde["kisiler"], list)


def test_kisi_yok_404(istemci):
    assert istemci.get("/kisiler/olmayan-kisi").status_code == 404


def test_nokta_kisileri_bos(istemci):
    yanit = istemci.get("/noktalar/ankara-kalesi/kisiler")
    assert yanit.status_code == 200
    assert yanit.json() == []


def test_nokta_kisileri_404(istemci):
    assert istemci.get("/noktalar/olmayan-nokta/kisiler").status_code == 404


def test_nokta_mimari_bos(istemci):
    yanit = istemci.get("/noktalar/ankara-kalesi/mimari")
    assert yanit.status_code == 200
    assert yanit.json() == []


def test_nokta_mimari_404(istemci):
    assert istemci.get("/noktalar/olmayan-nokta/mimari").status_code == 404


def test_nokta_medya_bos(istemci):
    """Medyası olmayan noktada medya listesi boş."""
    yanit = istemci.get("/noktalar/1-inci-derece-nirengi-pilyesi/medya")
    assert yanit.status_code == 200
    assert yanit.json() == []


def test_nokta_medya_404(istemci):
    assert istemci.get("/noktalar/olmayan-nokta/medya").status_code == 404


def test_kisi_yayinda_gorunur(istemci):
    """Yayındaki kişi listede ve detayda görünür; taslak görünmez."""
    from app.veritabani import calistir, sorgula

    calistir(
        """
        INSERT INTO kisi (slug, ad, dogum_yil, olum_yil, yayin_durumu,
                          dogrulayan, dogrulama_at)
        VALUES ('test-yayinda-kisi', 'Test Yayinda', 1850, 1900, 'yayinda',
                'editor', now())
        ON CONFLICT (slug) DO NOTHING
        """
    )
    calistir(
        """
        INSERT INTO kisi (slug, ad, yayin_durumu)
        VALUES ('test-taslak-kisi', 'Test Taslak', 'taslak')
        ON CONFLICT (slug) DO NOTHING
        """
    )
    try:
        liste = istemci.get("/kisiler?limit=500").json()
        sluglar = {k["slug"] for k in liste["kisiler"]}
        assert "test-yayinda-kisi" in sluglar
        assert "test-taslak-kisi" not in sluglar

        detay = istemci.get("/kisiler/test-yayinda-kisi")
        assert detay.status_code == 200
        govde = detay.json()
        assert govde["ad"] == "Test Yayinda"
        assert govde["dogrulayan"] == "editor"
        assert govde["noktalar"] == []
    finally:
        calistir("DELETE FROM kisi WHERE slug LIKE 'test-%-kisi'")


def test_kisi_nokta_bagi(istemci):
    """Kişi-nokta bağı iki yönden de okunur."""
    from app.veritabani import calistir, sorgula, sorgula_tek

    nokta = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = 'ankara-kalesi'")
    assert nokta is not None
    calistir(
        """
        INSERT INTO kisi (slug, ad, yayin_durumu, dogrulayan, dogrulama_at)
        VALUES ('test-bagli-kisi', 'Test Bagli', 'yayinda', 'editor', now())
        ON CONFLICT (slug) DO NOTHING
        """
    )
    kisi = sorgula_tek("SELECT id::text AS id FROM kisi WHERE slug = 'test-bagli-kisi'")
    calistir(
        """
        INSERT INTO kisi_nokta (kisi_id, nokta_id, iliski)
        VALUES (%(k)s::uuid, %(n)s::uuid, 'yasadigi')
        ON CONFLICT DO NOTHING
        """,
        {"k": kisi["id"], "n": nokta["id"]},
    )
    try:
        noktadan = istemci.get("/noktalar/ankara-kalesi/kisiler").json()
        assert any(k["slug"] == "test-bagli-kisi" for k in noktadan)
        assert any(k["iliski"] == "yasadigi" for k in noktadan)

        kisiden = istemci.get("/kisiler/test-bagli-kisi").json()
        assert any(n["slug"] == "ankara-kalesi" for n in kisiden["noktalar"])
    finally:
        calistir("DELETE FROM kisi WHERE slug = 'test-bagli-kisi'")


def test_mimari_kaydi_okunur(istemci):
    """Mimari dönüşüm eskiden yeniye sıralanır."""
    from app.veritabani import calistir, sorgula, sorgula_tek

    nokta = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = 'ankara-kalesi'")
    calistir(
        """
        INSERT INTO mimari_donusum (nokta_id, tur, yil, aciklama)
        VALUES (%(n)s::uuid, 'restorasyon', 2010, 'Test restorasyon'),
               (%(n)s::uuid, 'insa', 1200, 'Test insa')
        """,
        {"n": nokta["id"]},
    )
    try:
        yanit = istemci.get("/noktalar/ankara-kalesi/mimari")
        assert yanit.status_code == 200
        govde = yanit.json()
        assert len(govde) == 2
        assert [s["yil"] for s in govde] == [1200, 2010]
        assert govde[0]["tur"] == "insa"
    finally:
        calistir(
            "DELETE FROM mimari_donusum WHERE aciklama LIKE 'Test %'"
        )


def test_medya_lisans_okunur(istemci):
    """Medya kaydı lisans alanlarıyla döner."""
    from app.veritabani import calistir, sorgula, sorgula_tek

    nokta = sorgula_tek("SELECT id::text AS id FROM nokta WHERE slug = 'ankara-kalesi'")
    calistir(
        """
        INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans, lisans_metni, lisans_url)
        VALUES (%(n)s::uuid, 'foto', 'test/foto.jpg', 'cc_by', 'CC BY 4.0',
                'https://creativecommons.org/licenses/by/4.0/')
        """,
        {"n": nokta["id"]},
    )
    try:
        yanit = istemci.get("/noktalar/ankara-kalesi/medya")
        assert yanit.status_code == 200
        govde = yanit.json()
        # Küratörlü fotoğraflar da döner; kendi satırımızı arayarak sınıyoruz.
        kendi = [m for m in govde if m["dosya_yolu"] == "test/foto.jpg"]
        assert len(kendi) == 1
        assert kendi[0]["lisans"] == "cc_by"
        assert kendi[0]["lisans_metni"] == "CC BY 4.0"
        assert kendi[0]["tur"] == "foto"
    finally:
        calistir("DELETE FROM medya WHERE dosya_yolu = 'test/foto.jpg'")


# ── C1: Yönetim paneli ────────────────────────────────────────


def test_yonetim_listesi(istemci):
    yanit = istemci.get("/yonetim")
    assert yanit.status_code == 200
    assert "I Like History — Yönetim" in yanit.text
    assert "kayıt · sayfa" in yanit.text
    assert "/yonetim/nokta/" in yanit.text


def test_yonetim_listesi_arama(istemci):
    yanit = istemci.get("/yonetim?arama=kale")
    assert yanit.status_code == 200
    assert "ankara-kalesi" in yanit.text


def test_yonetim_detay(istemci):
    yanit = istemci.get("/yonetim/nokta/ankara-kalesi")
    assert yanit.status_code == 200
    assert "Ankara Kalesi" in yanit.text
    assert 'name="yayin_durumu"' in yanit.text


def test_yonetim_detay_404(istemci):
    assert istemci.get("/yonetim/nokta/olmayan-nokta").status_code == 404


def test_yonetim_yayinda_dogrulayansiz_reddedilir(istemci):
    """Yayına almak doğrulayan ister; form bunu önceden yakalar."""
    yanit = istemci.post(
        "/yonetim/nokta/15-temmuz-aniti",
        data={
            "ad": "15 Temmuz Anıtı",
            "kategori": "anit",
            "ilce": "Çankaya",
            "etkilesim_yari_capi_m": "150",
            "arac_yari_capi_m": "500",
            "aktif": "1",
            "baslik": "15 Temmuz Anıtı",
            "yayin_durumu": "yayinda",
            "dogrulayan": "",
        },
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]

    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        """
        SELECT i.yayin_durumu FROM icerik i JOIN nokta n ON n.id = i.nokta_id
        WHERE n.slug = '15-temmuz-aniti' AND i.dil = 'tr'
        """
    )
    assert satir["yayin_durumu"] != "yayinda"


def test_yonetim_kaydet_ve_geri_al(istemci):
    """Geçerli kayıt yazılır, API yayında görür, sonra eski hâle dönülür."""
    from app.veritabani import calistir, sorgula_tek

    yanit = istemci.post(
        "/yonetim/nokta/15-temmuz-aniti",
        data={
            "ad": "15 Temmuz Anıtı",
            "kategori": "anit",
            "ilce": "Çankaya",
            "etkilesim_yari_capi_m": "150",
            "arac_yari_capi_m": "500",
            "aktif": "1",
            "baslik": "15 Temmuz Anıtı",
            "ozet": "Test ozet",
            "aciklama": "Test aciklama",
            "yayin_durumu": "yayinda",
            "dogrulayan": "test-editor",
        },
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "kaydedildi" in yanit.headers["location"]

    try:
        detay = istemci.get("/noktalar/15-temmuz-aniti").json()
        assert detay["yayin_durumu"] == "yayinda"
        assert detay["dogrulama"] == "editor"
        assert detay["ozet"] == "Test ozet"
    finally:
        calistir(
            """
            UPDATE icerik i
            SET ozet = NULL,
                aciklama = '[Anlatım henüz yazılmadı — kaynak doğrulanmalı]',
                yayin_durumu = 'taslak',
                dogrulayan = NULL,
                dogrulama_at = NULL
            FROM nokta n
            WHERE n.id = i.nokta_id AND n.slug = '15-temmuz-aniti' AND i.dil = 'tr'
            """
        )

    satir = sorgula_tek(
        """
        SELECT i.yayin_durumu FROM icerik i JOIN nokta n ON n.id = i.nokta_id
        WHERE n.slug = '15-temmuz-aniti' AND i.dil = 'tr'
        """
    )
    assert satir["yayin_durumu"] == "taslak"


def test_nokta_detay_kaynak_kunyesi(istemci):
    """Detay ucu kaynak künyesini ve anlatım alanlarını döndürür."""
    yanit = istemci.get("/noktalar/ankara-kalesi")
    assert yanit.status_code == 200
    d = yanit.json()
    assert d["yayin_durumu"] == "yayinda"
    assert d["dogrulama"] == "editor"
    assert d["aciklama"] and len(d["aciklama"]) > 150
    assert isinstance(d["kaynaklar"], list) and len(d["kaynaklar"]) >= 1
    ilk = d["kaynaklar"][0]
    assert ilk["kurum"]
    assert ilk["baslik"]
    assert "anlatim_suresi_sn" in d
    assert "onemli_olaylar" in d


def test_nokta_detay_kaynaksiz_nokta(istemci):
    """Anlatımı yazılmamış noktada kaynaklar boş liste, özet null."""
    yanit = istemci.get("/noktalar/15-temmuz-aniti")
    assert yanit.status_code == 200
    d = yanit.json()
    assert d["kaynaklar"] == []
    assert d["ozet"] is None


def test_nokta_detay_medya(istemci):
    """Detay ucu medya kayıtlarını lisans künyesiyle döndürür."""
    yanit = istemci.get("/noktalar/ankara-kalesi")
    assert yanit.status_code == 200
    d = yanit.json()
    assert isinstance(d["medya"], list)
    assert len(d["medya"]) >= 1
    for m in d["medya"]:
        assert m["tur"] in ("foto", "ses", "video", "belge", "ar_model")
        assert m["lisans"] in (
            "cc0", "cc_by", "cc_by_sa", "cc_by_nc", "cc_by_nd",
            "kamu_mali", "kurum_izni", "telifli", "bilinmiyor",
        )
        assert (
            m["dosya_yolu"].startswith("http")
            or m["dosya_yolu"].startswith("/medya-dosya/")
            # 3B model varlık paketinden gelir (F5), sunucudan servis edilmez.
            or (m["tur"] == "ar_model" and m["dosya_yolu"].startswith("assets/models/"))
        )
        assert m["lisans_metni"]


def test_nokta_medya_ucu(istemci):
    """/noktalar/{slug}/medya ayrı uç olarak da çalışır."""
    yanit = istemci.get("/noktalar/ankara-kalesi/medya")
    assert yanit.status_code == 200
    assert len(yanit.json()) >= 1
    assert istemci.get("/noktalar/olmayan-nokta/medya").status_code == 404


def test_medya_lisans_url_zorunlu(istemci):
    """telifli/bilinmiyor dışında lisans_url boş olamaz (şema kısıtı)."""
    from app.veritabani import calistir
    import psycopg

    with psycopg.connect(
        "host=127.0.0.1 port=5433 dbname=ilikehistory user=postgres"
    ) as bag:
        with bag.cursor() as cur:
            cur.execute("SELECT id::text FROM nokta WHERE slug='ankara-kalesi'")
            nokta_id = cur.fetchone()[0]
        try:
            with bag.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans,
                                       lisans_metni, lisans_url)
                    VALUES (%s::uuid, 'foto', 'x.jpg', 'cc_by', 'CC BY 4.0', NULL)
                    """,
                    (nokta_id,),
                )
            raise AssertionError("kısıt kabul etti")
        except psycopg.errors.CheckViolation:
            bag.rollback()


# ── C2: Kaynak ve medya doğrulama ─────────────────────────────


def _bekleyen_medya_ekle() -> str:
    """Doğrulama testleri için `bekliyor` durumunda geçici medya satırı ekler.

    Kuyruk boşaltıldıktan sonra gerçek satırların hepsi `onaylandi` olduğu
    için test kendi satırını kurar; sonunda siler.
    """
    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        """
        INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans, lisans_metni,
                           lisans_url, dogrulama)
        SELECT id, 'foto', 'test/c2-gecici.jpg', 'cc_by', 'CC BY 4.0',
               'https://creativecommons.org/licenses/by/4.0/', 'bekliyor'
        FROM nokta WHERE slug = 'ankara-kalesi'
        RETURNING id::text AS id
        """
    )
    return satir["id"]


def _bekleyen_medya_sil() -> None:
    from app.veritabani import calistir

    calistir("DELETE FROM medya WHERE dosya_yolu = 'test/c2-gecici.jpg'")


@pytest.fixture()
def bekleyen_medya():
    """Her testte taze `bekliyor` satırı; test bitince silinir."""
    _bekleyen_medya_sil()
    medya_id = _bekleyen_medya_ekle()
    yield medya_id
    _bekleyen_medya_sil()


def _ilk_kaynak() -> str:
    from app.veritabani import sorgula_tek

    satir = sorgula_tek("SELECT id::text AS id FROM kaynak ORDER BY olusturma_at LIMIT 1")
    return satir["id"]


def _medya_durumu(medya_id: str) -> tuple[str, str | None, str | None]:
    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT dogrulama, dogrulayan, red_gerekcesi FROM medya WHERE id = %(id)s::uuid",
        {"id": medya_id},
    )
    return satir["dogrulama"], satir["dogrulayan"], satir["red_gerekcesi"]


def test_dogrulama_kuyrugu(istemci):
    """Kuyruk ekranı iki bölümü ve sayaçları basar."""
    yanit = istemci.get("/yonetim/dogrulama")
    assert yanit.status_code == 200
    govde = yanit.text
    assert "Medya künyeleri" in govde
    assert "Kaynak künyeleri" in govde
    assert "Bekleyen" in govde


def test_dogrulama_suzgeci(istemci):
    """durum süzgeci yalnız o durumdaki satırları getirir."""
    yanit = istemci.get("/yonetim/dogrulama?durum=bekliyor")
    assert yanit.status_code == 200
    assert "Bekleyen" in yanit.text
    assert istemci.get("/yonetim/dogrulama?durum=olabilir").status_code == 200


def test_dogrulama_arama(istemci):
    """Arama nokta adına göre daraltır."""
    yanit = istemci.get("/yonetim/dogrulama?arama=ankara-kalesi")
    assert yanit.status_code == 200
    assert "Ankara Kalesi" in yanit.text


def test_medya_onayla_ve_geri_al(istemci, bekleyen_medya):
    """Onay dogrulayan ve zaman yazar; geri alma hepsini temizler."""
    medya_id = bekleyen_medya
    assert _medya_durumu(medya_id)[0] == "bekliyor"

    yanit = istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "onaylandi", "dogrulayan": "test", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    durum, dogrulayan, gerekce = _medya_durumu(medya_id)
    assert durum == "onaylandi"
    assert dogrulayan == "test"
    assert gerekce is None

    yanit = istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "bekliyor", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    durum, dogrulayan, gerekce = _medya_durumu(medya_id)
    assert (durum, dogrulayan, gerekce) == ("bekliyor", None, None)


def test_medya_ret_gerekcesiz_reddedilir(istemci, bekleyen_medya):
    """Ret gerekçesiz yazılmaz; satır bekliyor kalır."""
    medya_id = bekleyen_medya
    yanit = istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "reddedildi", "dogrulayan": "test", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]
    assert _medya_durumu(medya_id)[0] == "bekliyor"


def test_medya_ret_gerekceli_yazilir(istemci, bekleyen_medya):
    """Gerekçeli ret yazılır, sonra geri alınır."""
    medya_id = bekleyen_medya
    yanit = istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={
            "durum": "reddedildi",
            "dogrulayan": "test",
            "gerekce": "Lisans uyusmuyor",
            "donus": "/yonetim/dogrulama",
        },
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    durum, dogrulayan, gerekce = _medya_durumu(medya_id)
    assert (durum, dogrulayan, gerekce) == ("reddedildi", "test", "Lisans uyusmuyor")

    istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "bekliyor", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert _medya_durumu(medya_id)[0] == "bekliyor"


def test_medya_onay_dogrulayansiz_reddedilir(istemci, bekleyen_medya):
    """Onay doğrulayan olmadan yazılmaz."""
    medya_id = bekleyen_medya
    yanit = istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "onaylandi", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]
    assert _medya_durumu(medya_id)[0] == "bekliyor"


def test_kaynak_onayla_ve_geri_al(istemci):
    """Kaynak künyesi de aynı yoldan onaylanır ve geri alınır.

    Test, seçtiği satırın **önceki** durumunu saklar ve sonunda geri koyar;
    böylece gerçek veri `bekliyor` durumuna düşürülmez.
    """
    from app.veritabani import sorgula_tek

    kaynak_id = _ilk_kaynak()
    onceki = sorgula_tek(
        "SELECT dogrulama, dogrulayan FROM kaynak WHERE id = %(id)s::uuid",
        {"id": kaynak_id},
    )
    yanit = istemci.post(
        f"/yonetim/dogrulama/kaynak/{kaynak_id}",
        data={"durum": "onaylandi", "dogrulayan": "test", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    satir = sorgula_tek(
        "SELECT dogrulama, dogrulayan FROM kaynak WHERE id = %(id)s::uuid",
        {"id": kaynak_id},
    )
    assert satir["dogrulama"] == "onaylandi"
    assert satir["dogrulayan"] == "test"

    istemci.post(
        f"/yonetim/dogrulama/kaynak/{kaynak_id}",
        data={"durum": "bekliyor", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    satir = sorgula_tek(
        "SELECT dogrulama, dogrulayan FROM kaynak WHERE id = %(id)s::uuid",
        {"id": kaynak_id},
    )
    assert (satir["dogrulama"], satir["dogrulayan"]) == ("bekliyor", None)

    # Gerçek veriyi testin bulduğu hâle döndür.
    if onceki["dogrulama"] == "onaylandi":
        istemci.post(
            f"/yonetim/dogrulama/kaynak/{kaynak_id}",
            data={
                "durum": "onaylandi",
                "dogrulayan": onceki["dogrulayan"] or "kivanc",
                "donus": "/yonetim/dogrulama",
            },
            follow_redirects=False,
        )
        son = sorgula_tek(
            "SELECT dogrulama FROM kaynak WHERE id = %(id)s::uuid",
            {"id": kaynak_id},
        )
        assert son["dogrulama"] == "onaylandi"


def test_dogrulama_gecersiz_durum(istemci, bekleyen_medya):
    """Kapalı küme dışındaki durum yazılmaz."""
    medya_id = bekleyen_medya
    yanit = istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "olabilir", "dogrulayan": "test", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]
    assert _medya_durumu(medya_id)[0] == "bekliyor"


def test_dogrulama_donus_adresi_sorgu_ekler(istemci, bekleyen_medya):
    """Dönüş adresinde zaten ? varsa & ile eklenir."""
    medya_id = bekleyen_medya
    yanit = istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "onaylandi", "dogrulayan": "test", "donus": "/yonetim/dogrulama?durum=bekliyor"},
        follow_redirects=False,
    )
    konum = yanit.headers["location"]
    assert konum.count("?") == 1
    assert "&mesaj=" in konum
    istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "bekliyor", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )


# ── C3: Tarihî kişi yönetimi ──────────────────────────────────

_TEST_SLUG = "c3-test-kisi"


def _kisi_temizle() -> None:
    """Test kişisini ve bağlarını siler (yalnız kendi ürettiği satır)."""
    from app.veritabani import calistir

    calistir("DELETE FROM kisi WHERE slug = %(slug)s", {"slug": _TEST_SLUG})


@pytest.fixture()
def kisi_istemci(istemci):
    _kisi_temizle()
    yield istemci
    _kisi_temizle()


def test_kisi_listesi_bos_ya_dolu(kisi_istemci):
    """Kişi listesi açılır; sayaçlar basılır."""
    yanit = kisi_istemci.get("/yonetim/kisiler")
    assert yanit.status_code == 200
    assert "Hepsi" in yanit.text
    assert "Yeni kişi" in yanit.text


def test_kisi_yeni_formu(kisi_istemci):
    """Boş kişi formu açılır; slug ve doğum/ölüm alanları gelir."""
    yanit = kisi_istemci.get("/yonetim/kisi/yeni")
    assert yanit.status_code == 200
    for alan in ('name="ad"', 'name="slug"', 'name="dogum_yil"', 'name="yayin_durumu"'):
        assert alan in yanit.text


def test_kisi_detay_iliski_secenekleri(kisi_istemci):
    """Kişi detayında nokta bağlama ilişki seçenekleri gelir."""
    kisi_istemci.post(
        "/yonetim/kisi/yeni",
        data={"ad": "Ç3 Test Kişi", "yayin_durumu": "taslak"},
        follow_redirects=False,
    )
    yanit = kisi_istemci.get(f"/yonetim/kisi/{_TEST_SLUG}")
    assert yanit.status_code == 200
    for iliski in ("dogdu", "yasadigi", "yaptirdigi", "defnedildigi"):
        assert iliski in yanit.text


def test_kisi_ekle_slug_uretir(kisi_istemci):
    """Slug boş bırakılınca addan üretilir; Türkçe harfler ASCII'ye döner."""
    yanit = kisi_istemci.post(
        "/yonetim/kisi/yeni",
        data={
            "ad": "Ç3 Test Kişi",
            "dogum_yil": "1881",
            "olum_yil": "1938",
            "biyografi": "Deneme.",
            "yayin_durumu": "taslak",
        },
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert _TEST_SLUG in yanit.headers["location"]

    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT ad, dogum_yil, olum_yil, yayin_durumu, dogrulayan, dogrulama_at "
        "FROM kisi WHERE slug = %(slug)s",
        {"slug": _TEST_SLUG},
    )
    assert satir["ad"] == "Ç3 Test Kişi"
    assert satir["dogum_yil"] == 1881
    assert satir["olum_yil"] == 1938
    assert satir["yayin_durumu"] == "taslak"
    assert satir["dogrulayan"] is None
    assert satir["dogrulama_at"] is None


def test_kisi_ayni_slug_reddedilir(kisi_istemci):
    """Var olan slug ikinci kez eklenmez."""
    veri = {"ad": "Ç3 Test Kişi", "yayin_durumu": "taslak"}
    kisi_istemci.post("/yonetim/kisi/yeni", data=veri, follow_redirects=False)
    yanit = kisi_istemci.post("/yonetim/kisi/yeni", data=veri, follow_redirects=False)
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]
    assert "zaten" in yanit.headers["location"]


def test_kisi_yayinda_dogrulayansiz_reddedilir(kisi_istemci):
    """Yayına almak doğrulayan ister."""
    yanit = kisi_istemci.post(
        "/yonetim/kisi/yeni",
        data={"ad": "Ç3 Test Kişi", "yayin_durumu": "yayinda"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]

    from app.veritabani import sorgula_tek

    assert sorgula_tek(
        "SELECT 1 AS v FROM kisi WHERE slug = %(slug)s", {"slug": _TEST_SLUG}
    ) is None


def test_kisi_yayinda_dogrulayanla_yazilir(kisi_istemci):
    """Doğrulayan verilince yayına alınır ve dogrulama_at dolar."""
    kisi_istemci.post(
        "/yonetim/kisi/yeni",
        data={"ad": "Ç3 Test Kişi", "yayin_durumu": "taslak"},
        follow_redirects=False,
    )
    yanit = kisi_istemci.post(
        f"/yonetim/kisi/{_TEST_SLUG}",
        data={
            "ad": "Ç3 Test Kişi",
            "dogum_yil": "1881",
            "olum_yil": "1938",
            "biyografi": "Deneme.",
            "yayin_durumu": "yayinda",
            "dogrulayan": "test",
        },
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]

    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT yayin_durumu, dogrulayan, dogrulama_at FROM kisi WHERE slug = %(slug)s",
        {"slug": _TEST_SLUG},
    )
    assert satir["yayin_durumu"] == "yayinda"
    assert satir["dogrulayan"] == "test"
    assert satir["dogrulama_at"] is not None


def test_kisi_nokta_bagla_ve_kaldir(kisi_istemci):
    """Nokta bağlanır, tekrar bağlanmaz, sonra kaldırılır."""
    kisi_istemci.post(
        "/yonetim/kisi/yeni",
        data={"ad": "Ç3 Test Kişi", "yayin_durumu": "taslak"},
        follow_redirects=False,
    )
    bag = {"nokta_slug": "ankara-kalesi", "iliski": "yasadigi"}

    yanit = kisi_istemci.post(
        f"/yonetim/kisi/{_TEST_SLUG}/nokta", data=bag, follow_redirects=False
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]

    yanit = kisi_istemci.post(
        f"/yonetim/kisi/{_TEST_SLUG}/nokta", data=bag, follow_redirects=False
    )
    assert "hata=" in yanit.headers["location"]

    from app.veritabani import sorgula_tek

    assert sorgula_tek(
        """
        SELECT 1 AS v FROM kisi_nokta kn
        JOIN kisi k ON k.id = kn.kisi_id
        WHERE k.slug = %(slug)s
        """,
        {"slug": _TEST_SLUG},
    ) is not None

    yanit = kisi_istemci.post(
        f"/yonetim/kisi/{_TEST_SLUG}/nokta/sil", data=bag, follow_redirects=False
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]
    assert sorgula_tek(
        """
        SELECT 1 AS v FROM kisi_nokta kn
        JOIN kisi k ON k.id = kn.kisi_id
        WHERE k.slug = %(slug)s
        """,
        {"slug": _TEST_SLUG},
    ) is None


def test_kisi_gecersiz_iliski(kisi_istemci):
    """Kapalı küme dışındaki ilişki yazılmaz."""
    kisi_istemci.post(
        "/yonetim/kisi/yeni",
        data={"ad": "Ç3 Test Kişi", "yayin_durumu": "taslak"},
        follow_redirects=False,
    )
    yanit = kisi_istemci.post(
        f"/yonetim/kisi/{_TEST_SLUG}/nokta",
        data={"nokta_slug": "ankara-kalesi", "iliski": "olabilir"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]


def test_kisi_olmayan_nokta(kisi_istemci):
    """Olmayan nokta bağlanmaz."""
    kisi_istemci.post(
        "/yonetim/kisi/yeni",
        data={"ad": "Ç3 Test Kişi", "yayin_durumu": "taslak"},
        follow_redirects=False,
    )
    yanit = kisi_istemci.post(
        f"/yonetim/kisi/{_TEST_SLUG}/nokta",
        data={"nokta_slug": "olmayan-nokta", "iliski": "dogdu"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]


def test_kisi_detay_404(kisi_istemci):
    """Olmayan kişi 404 döner."""
    assert kisi_istemci.get("/yonetim/kisi/olmayan-kisi").status_code == 404


def test_kisi_durum_suzgeci(kisi_istemci):
    """Durum süzgeci sayfayı daraltır."""
    yanit = kisi_istemci.get("/yonetim/kisiler?durum=yayinda")
    assert yanit.status_code == 200
    assert "Yayında" in yanit.text
    assert kisi_istemci.get("/yonetim/kisiler?durum=olabilir").status_code == 200


def test_rozet_sayfaya_gore_degisir(istemci):
    """Üst rozet her bölümde kendi kodunu yazar."""
    beklenen = {
        "/yonetim": "C1 · nokta yönetimi",
        "/yonetim/dogrulama": "C2 · kaynak doğrulama",
        "/yonetim/kisiler": "C3 · tarihî kişi yönetimi",
        "/yonetim/kisi/yeni": "C3 · tarihî kişi yönetimi",
    }
    for adres, rozet in beklenen.items():
        yanit = istemci.get(adres)
        assert yanit.status_code == 200
        assert rozet in yanit.text, adres


def test_ust_sayac_bos_kalmaz(istemci):
    """Üst sağdaki sayaç her listede sayı yazar."""
    for adres in ("/yonetim", "/yonetim/dogrulama", "/yonetim/kisiler"):
        govde = istemci.get(adres).text
        assert "opacity:.75" in govde
        parca = govde.split('opacity:.75">', 1)[1].split("<", 1)[0]
        assert parca.strip().endswith("kayıt"), (adres, parca)
        assert parca.strip()[0].isdigit(), (adres, parca)


# ── C4: Medya yükleme ────────────────────────────────────────

_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\xdac\xfc\xcf"
    b"\xc0P\x0f\x00\x04\x85\x01\x80\x84\xa9\x8c!\x00\x00\x00\x00IEND\xaeB`\x82"
)


def _c4_temizle() -> None:
    """Testin ürettiği medya satırlarını ve dosyalarını siler."""
    from app.main import _yukleme_dizini
    from app.veritabani import calistir, sorgula

    satirlar = sorgula(
        "SELECT id::text AS id, dosya_yolu FROM medya WHERE yukleyen = %(y)s",
        {"y": "c4-test"},
    )
    for s in satirlar:
        calistir("DELETE FROM medya WHERE id = %(id)s::uuid", {"id": s["id"]})
        if s["dosya_yolu"].startswith("/medya-dosya/"):
            dosya = _yukleme_dizini() / s["dosya_yolu"].rsplit("/", 1)[-1]
            if dosya.is_file():
                dosya.unlink()


@pytest.fixture()
def medya_istemci(istemci):
    _c4_temizle()
    yield istemci
    _c4_temizle()


def test_medya_ekrani(medya_istemci):
    """Yükleme ekranı açılır; tür ve lisans seçenekleri gelir."""
    yanit = medya_istemci.get("/yonetim/medya")
    assert yanit.status_code == 200
    assert "C4 · medya yükleme" in yanit.text
    for tur in ("foto", "ses", "video", "belge", "ar_model"):
        assert f'value="{tur}"' in yanit.text
    assert 'enctype="multipart/form-data"' in yanit.text


def test_medya_dosya_yukle(medya_istemci):
    """Gerçek dosya diske yazılır, satır bekliyor durumunda açılır."""
    yanit = medya_istemci.post(
        "/yonetim/medya",
        data={
            "nokta_slug": "ankara-kalesi",
            "tur": "foto",
            "lisans": "cc_by_sa",
            "lisans_surum": "4.0",
            "yukleyen": "c4-test",
            "kaynak_url": "https://commons.wikimedia.org/wiki/File:Test.jpg",
        },
        files={"dosya": ("deneme.png", _PNG, "image/png")},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]

    from app.main import _yukleme_dizini
    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT dosya_yolu, lisans, lisans_metni, lisans_url, dogrulama "
        "FROM medya WHERE yukleyen = %(y)s",
        {"y": "c4-test"},
    )
    assert satir["dogrulama"] == "bekliyor"
    assert satir["lisans"] == "cc_by_sa"
    assert satir["lisans_metni"] == "CC BY-SA 4.0"
    assert satir["lisans_url"].startswith("https://creativecommons.org/licenses/by-sa/")
    assert satir["dosya_yolu"].startswith("/medya-dosya/")

    dosya = _yukleme_dizini() / satir["dosya_yolu"].rsplit("/", 1)[-1]
    assert dosya.is_file()
    assert dosya.read_bytes() == _PNG


def test_medya_dosya_servisi(medya_istemci):
    """Yüklenen dosya HTTP üzerinden okunur, yol kaçışı 404 verir."""
    medya_istemci.post(
        "/yonetim/medya",
        data={"nokta_slug": "ankara-kalesi", "tur": "foto", "lisans": "cc_by",
              "yukleyen": "c4-test"},
        files={"dosya": ("deneme.png", _PNG, "image/png")},
        follow_redirects=False,
    )
    from app.veritabani import sorgula_tek

    yol = sorgula_tek(
        "SELECT dosya_yolu FROM medya WHERE yukleyen = %(y)s", {"y": "c4-test"}
    )["dosya_yolu"]
    yanit = medya_istemci.get(yol)
    assert yanit.status_code == 200
    assert yanit.content == _PNG
    assert medya_istemci.get("/medya-dosya/..%2F..%2Fapp%2Fmain.py").status_code == 404
    assert medya_istemci.get("/medya-dosya/yok.png").status_code == 404


def test_medya_uzak_adres(medya_istemci):
    """Dosya seçilmezse uzak adres yazılır."""
    yanit = medya_istemci.post(
        "/yonetim/medya",
        data={
            "nokta_slug": "ankara-kalesi",
            "tur": "ses",
            "lisans": "kamu_mali",
            "dosya_url": "https://ornek.test/ses.mp3",
            "yukleyen": "c4-test",
            "kamera_yonu": "135,5",
        },
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT dosya_yolu, kamera_yonu, tur FROM medya WHERE yukleyen = %(y)s",
        {"y": "c4-test"},
    )
    assert satir["dosya_yolu"] == "https://ornek.test/ses.mp3"
    assert satir["tur"] == "ses"
    assert float(satir["kamera_yonu"]) == 135.5


@pytest.mark.parametrize(
    "veri, beklenen",
    [
        ({"tur": "olabilir", "lisans": "cc_by", "dosya_url": "https://x/y.jpg"}, "Gecersiz+tur"),
        ({"tur": "foto", "lisans": "olabilir", "dosya_url": "https://x/y.jpg"}, "Gecersiz+lisans"),
        ({"tur": "foto", "lisans": "cc_by"}, "Dosya+ya+da+adres"),
        ({"tur": "foto", "lisans": "cc_by", "dosya_url": "https://x/y.jpg",
          "kamera_yonu": "400"}, "Kamera+yonu+0-360"),
        ({"tur": "foto", "lisans": "cc_by", "dosya_url": "https://x/y.jpg",
          "kamera_yonu": "abc"}, "Kamera+yonu+sayi"),
    ],
)
def test_medya_gecersiz_girdi(medya_istemci, veri, beklenen):
    """Geçersiz tür, lisans, eksik dosya ve kamera yönü reddedilir."""
    govde = {"nokta_slug": "ankara-kalesi", "yukleyen": "c4-test", **veri}
    yanit = medya_istemci.post("/yonetim/medya", data=govde, follow_redirects=False)
    assert yanit.status_code == 303
    assert beklenen in yanit.headers["location"]

    from app.veritabani import sorgula_tek

    assert sorgula_tek(
        "SELECT 1 AS v FROM medya WHERE yukleyen = %(y)s", {"y": "c4-test"}
    ) is None


def test_medya_yanlis_uzanti(medya_istemci):
    """Tür ile uzantı eşleşmezse dosya yazılmaz."""
    yanit = medya_istemci.post(
        "/yonetim/medya",
        data={"nokta_slug": "ankara-kalesi", "tur": "foto", "lisans": "cc_by",
              "yukleyen": "c4-test"},
        files={"dosya": ("deneme.txt", b"x", "text/plain")},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "uzanti+uygun+degil" in yanit.headers["location"]


def test_medya_olmayan_nokta(medya_istemci):
    """Olmayan noktaya medya eklenmez."""
    yanit = medya_istemci.post(
        "/yonetim/medya",
        data={"nokta_slug": "olmayan-nokta", "tur": "foto", "lisans": "cc_by",
              "dosya_url": "https://x/y.jpg", "yukleyen": "c4-test"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "Nokta+bulunamadi" in yanit.headers["location"]


def test_medya_sil(medya_istemci):
    """Silme satırı ve dosyayı kaldırır; ikinci silme hata verir."""
    medya_istemci.post(
        "/yonetim/medya",
        data={"nokta_slug": "ankara-kalesi", "tur": "foto", "lisans": "cc_by",
              "yukleyen": "c4-test"},
        files={"dosya": ("deneme.png", _PNG, "image/png")},
        follow_redirects=False,
    )
    from app.main import _yukleme_dizini
    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT id::text AS id, dosya_yolu FROM medya WHERE yukleyen = %(y)s",
        {"y": "c4-test"},
    )
    dosya = _yukleme_dizini() / satir["dosya_yolu"].rsplit("/", 1)[-1]
    assert dosya.is_file()

    yanit = medya_istemci.post(
        f"/yonetim/medya/{satir['id']}/sil", follow_redirects=False
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]
    assert not dosya.is_file()
    assert sorgula_tek(
        "SELECT 1 AS v FROM medya WHERE yukleyen = %(y)s", {"y": "c4-test"}
    ) is None

    yanit = medya_istemci.post(
        f"/yonetim/medya/{satir['id']}/sil", follow_redirects=False
    )
    assert "hata=" in yanit.headers["location"]


# ── C6: Yayın ve arşiv kontrolü ──────────────────────────────

_C6_SLUG = "15-temmuz-aniti"


def _c6_durum(slug: str) -> str:
    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT i.yayin_durumu FROM icerik i JOIN nokta n ON n.id = i.nokta_id "
        "WHERE n.slug = %(s)s",
        {"s": slug},
    )
    return satir["yayin_durumu"]


@pytest.fixture()
def yayin_istemci(istemci):
    """Test noktasını taslak + doğrulayansız bırakır, sonra eski hâline döndürür."""
    from app.veritabani import calistir, sorgula_tek

    onceki = sorgula_tek(
        "SELECT i.yayin_durumu, i.dogrulayan FROM icerik i "
        "JOIN nokta n ON n.id = i.nokta_id WHERE n.slug = %(s)s",
        {"s": _C6_SLUG},
    )
    calistir(
        "UPDATE icerik i SET yayin_durumu = 'taslak', dogrulayan = NULL, "
        "dogrulama_at = NULL FROM nokta n "
        "WHERE i.nokta_id = n.id AND n.slug = %(s)s",
        {"s": _C6_SLUG},
    )
    yield istemci
    calistir(
        "UPDATE icerik i SET yayin_durumu = %(d)s, dogrulayan = %(g)s FROM nokta n "
        "WHERE i.nokta_id = n.id AND n.slug = %(s)s",
        {"s": _C6_SLUG, "d": onceki["yayin_durumu"], "g": onceki["dogrulayan"]},
    )


def test_yayin_panosu(yayin_istemci):
    """Pano açılır; dört durum sayacı ve süzgeç düğmeleri gelir."""
    yanit = yayin_istemci.get("/yonetim/yayin")
    assert yanit.status_code == 200
    assert "C6 · yayın ve arşiv" in yanit.text
    for etiket in ("Taslak", "Doğrulama", "Yayında", "Arşiv"):
        assert etiket in yanit.text
    assert "Tümünü seç" in yanit.text


def test_yayin_suzgec_ve_arama(yayin_istemci):
    """Durum süzgeci ve arama sayıyı daraltır."""
    hepsi = yayin_istemci.get("/yonetim/yayin").text
    assert "150 kayıt" in hepsi

    arsiv = yayin_istemci.get("/yonetim/yayin?durum=arsiv").text
    assert "Bu süzgeçte nokta yok" in arsiv or "kayıt" in arsiv

    arama = yayin_istemci.get("/yonetim/yayin?arama=kale").text
    assert "kale" in arama.lower()
    assert "150 kayıt" not in arama


def test_yayin_tekli_degistir(yayin_istemci):
    """Tek nokta arşive alınır ve taslağa geri döner."""
    yanit = yayin_istemci.post(
        f"/yonetim/yayin/{_C6_SLUG}",
        data={"durum": "arsiv", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]
    assert _c6_durum(_C6_SLUG) == "arsiv"

    yanit = yayin_istemci.post(
        f"/yonetim/yayin/{_C6_SLUG}",
        data={"durum": "taslak", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert _c6_durum(_C6_SLUG) == "taslak"


def test_yayin_dogrulayansiz_reddedilir(yayin_istemci):
    """Yayına almak doğrulayan ister; durum değişmez."""
    yanit = yayin_istemci.post(
        f"/yonetim/yayin/{_C6_SLUG}",
        data={"durum": "yayinda", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "dogrulayan" in yanit.headers["location"]
    assert _c6_durum(_C6_SLUG) == "taslak"


def test_yayin_dogrulayanla_yayina(yayin_istemci):
    """Doğrulayan verilince yayına alınır, damga yazılır."""
    yanit = yayin_istemci.post(
        f"/yonetim/yayin/{_C6_SLUG}",
        data={"durum": "yayinda", "dogrulayan": "c6-test", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert _c6_durum(_C6_SLUG) == "yayinda"

    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        "SELECT i.dogrulayan, i.dogrulama_at FROM icerik i "
        "JOIN nokta n ON n.id = i.nokta_id WHERE n.slug = %(s)s",
        {"s": _C6_SLUG},
    )
    assert satir["dogrulayan"] == "c6-test"
    assert satir["dogrulama_at"] is not None


def test_yayin_gecersiz_durum(yayin_istemci):
    """Kapalı küme dışındaki durum reddedilir."""
    yanit = yayin_istemci.post(
        f"/yonetim/yayin/{_C6_SLUG}",
        data={"durum": "olabilir", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "Gecersiz" in yanit.headers["location"]


def test_yayin_olmayan_slug(yayin_istemci):
    """Olmayan nokta değişmez."""
    yanit = yayin_istemci.post(
        "/yonetim/yayin/olmayan-nokta",
        data={"durum": "arsiv", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "hata=" in yanit.headers["location"]


def test_yayin_toplu(yayin_istemci):
    """Toplu değişim seçili noktaları etkiler, seçim yoksa reddeder."""
    bos = yayin_istemci.post(
        "/yonetim/yayin/toplu",
        data={"durum": "arsiv", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert bos.status_code == 303
    assert "secilmedi" in bos.headers["location"]

    yanit = yayin_istemci.post(
        "/yonetim/yayin/toplu",
        data={"sluglar": [_C6_SLUG], "durum": "arsiv", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]
    assert _c6_durum(_C6_SLUG) == "arsiv"

    geri = yayin_istemci.post(
        "/yonetim/yayin/toplu",
        data={
            "sluglar": [_C6_SLUG],
            "durum": "yayinda",
            "dogrulayan": "c6-test",
            "donus": "/yonetim/yayin",
        },
        follow_redirects=False,
    )
    assert geri.status_code == 303
    assert _c6_durum(_C6_SLUG) == "yayinda"


def test_yayin_toplu_dogrulayansiz(yayin_istemci):
    """Toplu yayına alma da doğrulayan ister."""
    yanit = yayin_istemci.post(
        "/yonetim/yayin/toplu",
        data={"sluglar": [_C6_SLUG], "durum": "yayinda", "donus": "/yonetim/yayin"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "dogrulayan" in yanit.headers["location"]
    assert _c6_durum(_C6_SLUG) == "taslak"


# ── C5: Sesli anlatım yönetimi ───────────────────────────────


def _ses_ekle(slug: str, durum: str = "bekliyor") -> str:
    """Test için ses satırı ekler, kimliğini döndürür."""
    from app.veritabani import sorgula_tek

    satir = sorgula_tek(
        """
        INSERT INTO medya (nokta_id, tur, dosya_yolu, lisans, lisans_metni,
                           lisans_url, dogrulama, dogrulayan)
        SELECT id, 'ses', '/medya-dosya/c5-test.mp3', 'kamu_mali', 'Kamu malı',
               'https://creativecommons.org/publicdomain/mark/1.0/',
               %(durum)s, CASE WHEN %(durum)s = 'bekliyor' THEN NULL ELSE 'c5-test' END
        FROM nokta WHERE slug = %(slug)s
        RETURNING id::text AS id
        """,
        {"slug": slug, "durum": durum},
    )
    return satir["id"]


def _ses_temizle() -> None:
    from app.veritabani import calistir

    calistir("DELETE FROM medya WHERE tur = 'ses' AND dosya_yolu LIKE '/medya-dosya/c5-%'")


@pytest.fixture()
def ses_istemci(istemci):
    _ses_temizle()
    yield istemci
    _ses_temizle()


def test_ses_panosu(ses_istemci):
    """Ses panosu açılır; beş süzgeç ve sayaçlar gelir."""
    yanit = ses_istemci.get("/yonetim/ses")
    assert yanit.status_code == 200
    assert "C5 · sesli anlatım" in yanit.text
    for etiket in ("Sesi olan", "Sesi olmayan", "Onay bekleyen", "Onaylı", "Reddedilen"):
        assert etiket in yanit.text
    assert "ses kaydı" in yanit.text


def _sayi(html: str) -> int:
    """Sayfadaki "N kayıt" sayısını okur."""
    import re

    bulunan = re.search(r"(\d+) kayıt", html)
    assert bulunan, "sayfada kayıt sayacı yok"
    return int(bulunan.group(1))


def _db_ses_sayisi(durum: str | None = None) -> int:
    """Veritabanından sesli nokta sayısı; süzgeçle aynı tanım."""
    from app.veritabani import sorgula_tek

    if durum == "sesli":
        kosul = "EXISTS (SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'ses')"
    elif durum == "sessiz":
        kosul = "NOT EXISTS (SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'ses')"
    else:
        kosul = (
            "EXISTS (SELECT 1 FROM medya m WHERE m.nokta_id = n.id AND m.tur = 'ses' "
            f"AND m.dogrulama = '{durum}')"
        )
    satir = sorgula_tek(f"SELECT count(*) AS toplam FROM nokta n WHERE {kosul}")
    return int(satir["toplam"]) if satir else 0


def test_ses_suzgecleri(ses_istemci):
    """Sesli/sessiz süzgeci ses satırı eklenince değişir.

    Sayılar veritabanından okunur: bölümlü ses üretimi satır ekledikçe sabit
    sayıya bağlı test kırılıyordu (120 bölüm sesi `bekliyor` olarak girdi).
    """
    sessiz_once = _sayi(ses_istemci.get("/yonetim/ses?durum=sessiz").text)
    assert sessiz_once == _db_ses_sayisi("sessiz")
    sesli_once = _db_ses_sayisi("sesli")

    # Sesli noktaya ikinci ses satırı: nokta sayıları değişmez.
    _ses_ekle("ankara-kalesi")
    try:
        for durum in ("sesli", "sessiz", "bekliyor", "onaylandi"):
            sayfa = ses_istemci.get(f"/yonetim/ses?durum={durum}").text
            assert _sayi(sayfa) == _db_ses_sayisi(durum), durum
        assert "bekliyor" in ses_istemci.get("/yonetim/ses?durum=sesli").text
    finally:
        _ses_temizle()

    # Sessiz noktaya ses satırı: sessiz bir azalır, sesli bir artar.
    from app.veritabani import sorgula_tek

    bos = sorgula_tek(
        """
        SELECT n.slug FROM nokta n
        WHERE NOT EXISTS (SELECT 1 FROM medya m
                          WHERE m.nokta_id = n.id AND m.tur = 'ses')
        ORDER BY n.slug LIMIT 1
        """
    )
    assert bos, "sessiz nokta kalmadı"
    _ses_ekle(bos["slug"])
    try:
        assert _sayi(ses_istemci.get("/yonetim/ses?durum=sessiz").text) == sessiz_once - 1
        assert _sayi(ses_istemci.get("/yonetim/ses?durum=sesli").text) == sesli_once + 1
        assert _sayi(ses_istemci.get("/yonetim/ses?durum=bekliyor").text) == _db_ses_sayisi("bekliyor")
    finally:
        _ses_temizle()


def test_ses_sure_yaz(ses_istemci):
    """Süre yazılır, sayfada dk:sn olarak görünür, boş bırakılınca silinir."""
    from app.veritabani import calistir, sorgula_tek

    # Test gerçek veriyi eziyor: ölçülmüş süreyi sakla, sonunda geri koy.
    eski = sorgula_tek(
        "SELECT i.anlatim_suresi_sn FROM icerik i JOIN nokta n ON n.id = i.nokta_id "
        "WHERE n.slug = %(s)s AND i.dil = 'tr'",
        {"s": "ankara-kalesi"},
    )["anlatim_suresi_sn"]

    yanit = ses_istemci.post(
        "/yonetim/ses/ankara-kalesi/sure",
        data={"anlatim_suresi_sn": "145", "donus": "/yonetim/ses"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "mesaj=" in yanit.headers["location"]

    satir = sorgula_tek(
        "SELECT i.anlatim_suresi_sn FROM icerik i JOIN nokta n ON n.id = i.nokta_id "
        "WHERE n.slug = %(s)s",
        {"s": "ankara-kalesi"},
    )
    assert satir["anlatim_suresi_sn"] == 145

    sayfa = ses_istemci.get("/yonetim/ses?arama=ankara-kalesi").text
    assert "2:25" in sayfa

    bos = ses_istemci.post(
        "/yonetim/ses/ankara-kalesi/sure",
        data={"anlatim_suresi_sn": "", "donus": "/yonetim/ses"},
        follow_redirects=False,
    )
    assert bos.status_code == 303
    satir = sorgula_tek(
        "SELECT i.anlatim_suresi_sn FROM icerik i JOIN nokta n ON n.id = i.nokta_id "
        "WHERE n.slug = %(s)s",
        {"s": "ankara-kalesi"},
    )
    assert satir["anlatim_suresi_sn"] is None
    calistir(
        "UPDATE icerik i SET anlatim_suresi_sn = %(v)s FROM nokta n "
        "WHERE i.nokta_id = n.id AND n.slug = %(s)s AND i.dil = 'tr'",
        {"s": "ankara-kalesi", "v": eski},
    )


@pytest.mark.parametrize(
    "deger, beklenen",
    [
        ("abc", "tam sayi"),
        ("5000", "1-3600"),
        ("0", "1-3600"),
    ],
)
def test_ses_sure_gecersiz(ses_istemci, deger, beklenen):
    """Sayı olmayan ve aralık dışı süre reddedilir."""
    yanit = ses_istemci.post(
        "/yonetim/ses/ankara-kalesi/sure",
        data={"anlatim_suresi_sn": deger, "donus": "/yonetim/ses"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    from urllib.parse import unquote

    assert beklenen in unquote(yanit.headers["location"])


def test_ses_sure_olmayan_nokta(ses_istemci):
    """Olmayan noktaya süre yazılmaz."""
    yanit = ses_istemci.post(
        "/yonetim/ses/olmayan-nokta/sure",
        data={"anlatim_suresi_sn": "100", "donus": "/yonetim/ses"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "bulunamadi" in yanit.headers["location"]


def test_dogrulama_medya_mesaji(ses_istemci):
    """Medya doğrulama mesajı tür belirtir, fotoğraf demez."""
    medya_id = _ses_ekle("ankara-kalesi")
    yanit = ses_istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "onaylandi", "dogrulayan": "c5-test",
              "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert yanit.status_code == 303
    assert "medya+onaylandi" in yanit.headers["location"]

    yanit = ses_istemci.post(
        f"/yonetim/dogrulama/medya/{medya_id}",
        data={"durum": "bekliyor", "donus": "/yonetim/dogrulama"},
        follow_redirects=False,
    )
    assert "medya+bekliyor" in yanit.headers["location"]


# ── 7. paket: uygulamanın toplu veri ucu ──────────────────────


def test_veri_seti_150_nokta(istemci):
    """Uygulama veri seti tek yanıtta 150 nokta taşır."""
    yanit = istemci.get("/veri-seti")
    assert yanit.status_code == 200
    veri = yanit.json()
    assert veri["sehir"] == "Ankara"
    assert len(veri["noktalar"]) == 150
    assert veri["surum"] > 150


def test_veri_seti_nokta_alanlari(istemci):
    """Her nokta uygulamanın okuduğu alanları taşır."""
    veri = istemci.get("/veri-seti").json()
    n = veri["noktalar"][0]
    for alan in ("id", "slug", "ad", "enlem", "boylam", "kategori",
                 "kaynaklar", "medya", "yayin_durumu"):
        assert alan in n, alan
    assert isinstance(n["kaynaklar"], list)
    assert isinstance(n["medya"], list)


def test_veri_seti_kunye_ve_medya(istemci):
    """Künye ve medya noktaya bağlı gelir."""
    veri = istemci.get("/veri-seti").json()
    kale = [n for n in veri["noktalar"] if n["slug"] == "ankara-kalesi"][0]
    assert len(kale["kaynaklar"]) >= 1
    assert len(kale["medya"]) >= 1
    assert kale["medya"][0]["dogrulama"] in ("bekliyor", "onaylandi", "reddedildi")


def test_veri_seti_surum_satir_sayisi(istemci):
    """surum = nokta + künye + medya + video + dış içerik satır sayısı."""
    veri = istemci.get("/veri-seti").json()
    beklenen = sum(
        1
        + len(n["kaynaklar"])
        + len(n["medya"])
        + len(n.get("youtube") or [])
        + len(n.get("dis_icerik") or [])
        for n in veri["noktalar"]
    )
    assert veri["surum"] == beklenen


def test_veri_seti_medya_dogrulama_kapali_kume(istemci):
    """Medya doğrulama alanı kapalı kümeden gelir."""
    veri = istemci.get("/veri-seti").json()
    for n in veri["noktalar"]:
        for m in n["medya"]:
            assert m["dogrulama"] in ("bekliyor", "onaylandi", "reddedildi")


def test_osm_kimlik_liste_ve_detayda(istemci):
    """osm_kimlik hem listede hem detayda döner."""
    liste = istemci.get("/noktalar?limit=5").json()
    dolu = [n for n in liste["noktalar"] if n["osm_kimlik"]]
    assert dolu, "en az bir noktada osm_kimlik olmalı"
    detay = istemci.get("/noktalar/anadolu-medeniyetleri-muzesi").json()
    assert detay["osm_kimlik"] == "way/363095473"


# ── Dış içerik: haber, belgesel, araştırma, etkinlik, arşiv ────


def test_dis_icerik_bos(istemci):
    """Dış içeriği olmayan noktada liste boş döner."""
    yanit = istemci.get("/noktalar/15-temmuz-aniti/dis-icerik")
    assert yanit.status_code == 200
    assert yanit.json() == []


def test_dis_icerik_404(istemci):
    assert istemci.get("/noktalar/olmayan-nokta/dis-icerik").status_code == 404


def test_dis_icerik_yalniz_onayli_doner(istemci):
    """Onaysız dış içerik uygulamaya gitmez; onaylı satır gider."""
    from app.veritabani import calistir

    calistir(
        """
        INSERT INTO dis_icerik (nokta_id, tur, baslik, kaynak_ad, url,
                                yayin_at, dogrulama, dogrulayan, dogrulama_at)
        SELECT id, 'haber', 'Test Onayli Haber', 'Test Gazetesi',
               'https://ornek.test/onayli-haber', now() - INTERVAL '2 day',
               'onaylandi', 'editor', now()
        FROM nokta WHERE slug = 'ankara-kalesi'
        ON CONFLICT (nokta_id, url) DO NOTHING
        """
    )
    calistir(
        """
        INSERT INTO dis_icerik (nokta_id, tur, baslik, kaynak_ad, url, dogrulama)
        SELECT id, 'haber', 'Test Bekleyen Haber', 'Test Gazetesi',
               'https://ornek.test/bekleyen-haber', 'bekliyor'
        FROM nokta WHERE slug = 'ankara-kalesi'
        ON CONFLICT (nokta_id, url) DO NOTHING
        """
    )
    try:
        govde = istemci.get("/noktalar/ankara-kalesi/dis-icerik").json()
        basliklar = {s["baslik"] for s in govde}
        assert "Test Onayli Haber" in basliklar
        assert "Test Bekleyen Haber" not in basliklar
        satir = next(s for s in govde if s["baslik"] == "Test Onayli Haber")
        assert satir["tur"] == "haber"
        assert satir["kaynak_ad"] == "Test Gazetesi"
        assert satir["dogrulama"] == "onaylandi"
        assert satir["dil"] == "tr"
        assert satir["yayin_at"] is not None
    finally:
        calistir("DELETE FROM dis_icerik WHERE url LIKE 'https://ornek.test/%'")


def test_dis_icerik_tur_suzgeci(istemci):
    """`?tur=` yalnız istenen türü döndürür."""
    from app.veritabani import calistir

    for tur, adres in (("haber", "haber-1"), ("belgesel", "belgesel-1")):
        calistir(
            """
            INSERT INTO dis_icerik (nokta_id, tur, baslik, kaynak_ad, url,
                                    dogrulama, dogrulayan, dogrulama_at)
            SELECT id, %(tur)s, %(baslik)s, 'Test Kaynak',
                   %(url)s, 'onaylandi', 'editor', now()
            FROM nokta WHERE slug = 'ankara-kalesi'
            ON CONFLICT (nokta_id, url) DO NOTHING
            """,
            {"tur": tur, "baslik": f"Test {tur}", "url": f"https://ornek.test/{adres}"},
        )
    try:
        govde = istemci.get("/noktalar/ankara-kalesi/dis-icerik?tur=belgesel").json()
        assert [s["tur"] for s in govde] == ["belgesel"]
        assert govde[0]["baslik"] == "Test belgesel"
    finally:
        calistir("DELETE FROM dis_icerik WHERE url LIKE 'https://ornek.test/%'")


# ── YouTube referansları ──────────────────────────────────────


def test_youtube_ref_dolu(istemci):
    """ankara-kalesi'nin doğrulanmış videoları detayda görünür."""
    govde = istemci.get("/noktalar/ankara-kalesi").json()
    assert govde["youtube_ref"] is not None
    assert len(govde["youtube_ref"]["video_id"]) == 11
    assert govde["youtube_ref"]["dogrulandi"] is True
    assert len(govde["youtube"] or []) >= 1
    kimlikler = {v["video_id"] for v in govde["youtube"]}
    assert govde["youtube_ref"]["video_id"] in kimlikler


def test_youtube_ref_olmayan_nokta(istemci):
    """Videosu olmayan noktada youtube_ref None, liste boş."""
    govde = istemci.get("/noktalar/1-inci-derece-nirengi-pilyesi").json()
    assert govde["youtube_ref"] is None
    assert govde["youtube"] == []


def test_youtube_dogrulanmamis_gelmez(istemci):
    """`dogrulandi = false` video detay listesine girmez."""
    from app.veritabani import calistir

    calistir(
        """
        INSERT INTO youtube_ref (nokta_id, video_id, baslik, kanal, dogrulandi)
        SELECT id, 'AAAAAAAAAAA', 'Test Dogrulanmamis', 'Test Kanal', false
        FROM nokta WHERE slug = 'ankara-kalesi'
        ON CONFLICT (nokta_id, video_id) DO NOTHING
        """
    )
    try:
        govde = istemci.get("/noktalar/ankara-kalesi").json()
        kimlikler = {v["video_id"] for v in govde["youtube"]}
        assert "AAAAAAAAAAA" not in kimlikler
        assert govde["youtube_ref"]["video_id"] != "AAAAAAAAAAA"
    finally:
        calistir("DELETE FROM youtube_ref WHERE video_id = 'AAAAAAAAAAA'")


# ── Bölümlü anlatım (1+2+3) ───────────────────────────────────


def test_detay_bolumler(istemci):
    """ankara-kalesi dört bölüm taşır; birleşim açıklamaya eşittir."""
    govde = istemci.get("/noktalar/ankara-kalesi").json()
    bolumler = govde["bolumler"]
    assert bolumler and len(bolumler) == 4
    assert all(b["baslik"] and b["metin"] for b in bolumler)
    birlesim = " ".join(b["metin"].strip() for b in bolumler)
    assert birlesim == (govde["aciklama"] or "").strip()


def test_detay_bolum_sesleri(istemci):
    """Bölüm sesleri sıra ve süreyle gelir; sıra 0'dan başlar."""
    govde = istemci.get("/noktalar/ankara-kalesi").json()
    sesler = [m for m in govde["medya"] if m["tur"] == "ses"]
    bolumlu = [m for m in sesler if m["bolum_sira"] is not None]
    assert len(bolumlu) == 4
    assert [m["bolum_sira"] for m in bolumlu] == [0, 1, 2, 3]
    for m in bolumlu:
        assert m["bolum_baslik"]
        assert m["sure_sn"] and 0 < m["sure_sn"] <= 3600
    # Tek parça ses satırları silindi (1 Ocak 2027 kararı): yalnız bölüm sesi var.
    assert len(sesler) == 4
    assert all(m["bolum_sira"] is not None for m in sesler)


def test_detay_bolum_suresi_toplami(istemci):
    """Bölüm süreleri toplamı anlatım süresine eşit."""
    govde = istemci.get("/noktalar/ankara-kalesi").json()
    toplam = sum(
        m["sure_sn"] for m in govde["medya"]
        if m["tur"] == "ses" and m["bolum_sira"] is not None
    )
    assert toplam == govde["anlatim_suresi_sn"]


def test_bolumsuz_nokta(istemci):
    """Bölümü olmayan noktada bolumler None döner."""
    govde = istemci.get("/noktalar/15-temmuz-aniti").json()
    assert govde["bolumler"] is None


def test_veri_seti_bolumler(istemci):
    """Veri setinde bölümler ve bölüm ses alanları taşınır."""
    veri = istemci.get("/veri-seti").json()
    dolu = [n for n in veri["noktalar"] if n.get("bolumler")]
    assert len(dolu) == 30
    for n in dolu:
        assert len(n["bolumler"]) == 4
        bolumlu = [
            m for m in n["medya"]
            if m["tur"] == "ses" and m.get("bolum_sira") is not None
        ]
        assert len(bolumlu) == 4, n["id"]
        assert all(m.get("sure_sn") for m in bolumlu)


def test_yonetim_kapisi(istemci):
    """ILH_YONETIM=0 iken yönetim uçları 404 döner, okuma uçları açık kalır."""
    from app.ayarlar import ayarlar

    eski = ayarlar().yonetim
    try:
        ayarlar().yonetim = False
        assert istemci.get("/yonetim").status_code == 404
        assert istemci.get("/yonetim/dogrulama").status_code == 404
        assert istemci.get("/yonetim/yayin").status_code == 404
        assert istemci.get("/yonetim/ses").status_code == 404
        # Okuma uçları ve ses dosyaları kapanmaz.
        assert istemci.get("/saglik").status_code == 200
        assert istemci.get("/veri-seti").status_code == 200
    finally:
        ayarlar().yonetim = eski


def test_yonetim_acikken_200(istemci):
    """Varsayılan ayarda panel açık; kapı yanlışlıkla kapatmıyor."""
    from app.ayarlar import ayarlar

    eski = ayarlar().yonetim
    try:
        ayarlar().yonetim = True
        assert istemci.get("/yonetim").status_code == 200
    finally:
        ayarlar().yonetim = eski
