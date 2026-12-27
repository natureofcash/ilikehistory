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
    assert govde["sayfalama"]["toplam"] == 40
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
