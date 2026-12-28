"""Ortak test altyapısı: canlı veritabanına bağlı istemci.

`test_api.py` kendi fixture'ını taşıyor; yeni test dosyaları buradan alır.
Veritabanı yoksa testler atlanır.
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


@pytest.fixture(scope="module")
def istemci():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module", autouse=True)
def _veritabani_kapisi():
    if not _db_var():
        pytest.skip("PostgreSQL/PostGIS ayakta değil (port 5433)")
