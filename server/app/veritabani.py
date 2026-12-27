"""PostgreSQL bağlantı havuzu ve sorgu yardımcıları."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .ayarlar import ayarlar

_havuz: ConnectionPool | None = None


def havuz() -> ConnectionPool:
    """Tekil bağlantı havuzu; ilk çağrıda açılır."""
    global _havuz
    if _havuz is None:
        _havuz = ConnectionPool(
            conninfo=ayarlar().dsn,
            min_size=1,
            max_size=ayarlar().db_havuz_boyu,
            kwargs={"row_factory": dict_row},
            open=True,
        )
    return _havuz


def havuzu_kapat() -> None:
    global _havuz
    if _havuz is not None:
        _havuz.close()
        _havuz = None


@contextmanager
def baglanti() -> Iterator[Any]:
    with havuz().connection() as conn:
        yield conn


def sorgula(sql: str, parametreler: tuple | dict | None = None) -> list[dict]:
    with baglanti() as conn, conn.cursor() as cur:
        cur.execute(sql, parametreler)
        return cur.fetchall()


def sorgula_tek(sql: str, parametreler: tuple | dict | None = None) -> dict | None:
    with baglanti() as conn, conn.cursor() as cur:
        cur.execute(sql, parametreler)
        return cur.fetchone()


def saglik_kontrolu() -> dict:
    """Veritabanı ve PostGIS sürümünü döndürür."""
    with baglanti() as conn, conn.cursor() as cur:
        cur.execute("SELECT current_database() AS veritabani, postgis_version() AS postgis")
        return cur.fetchone()


def calistir(sql: str, parametreler: tuple | dict | None = None) -> int:
    """Sonuç döndürmeyen yazma işlemleri (INSERT/UPDATE/DELETE).

    `sorgula` her zaman satır okumaya çalışır; yazma için bu yardımcı kullanılır.
    Etkilenen satır sayısını döndürür.
    """
    with baglanti() as conn, conn.cursor() as cur:
        cur.execute(sql, parametreler)
        return cur.rowcount
