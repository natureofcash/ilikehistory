"""I Like History API — FastAPI giriş noktası."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from . import sorgular
from .ayarlar import ayarlar
from .semalar import (
    NoktaDetay,
    NoktaListesi,
    Saglik,
    Sayfalama,
    YakinListesi,
)
from .veritabani import havuz, havuzu_kapat, saglik_kontrolu


@asynccontextmanager
async def yasam(app: FastAPI):
    havuz()  # bağlantı havuzunu aç
    yield
    havuzu_kapat()


app = FastAPI(
    title=ayarlar().api_basligi,
    version=ayarlar().api_surumu,
    description=(
        "Konum tabanlı tarih ve kültür keşif platformu için okuma API'si. "
        "Veri PostgreSQL + PostGIS üzerinde tutulur."
    ),
    lifespan=yasam,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/saglik", response_model=Saglik, tags=["sistem"])
def saglik() -> Saglik:
    """Servisin ve veritabanının ayakta olduğunu bildirir."""
    try:
        bilgi = saglik_kontrolu()
    except Exception as hata:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"veritabanina ulasilamadi: {hata}")
    return Saglik(
        durum="ayakta",
        veritabani=bilgi["veritabani"],
        postgis=bilgi["postgis"],
        nokta_sayisi=sorgular.sayi(),
    )


@app.get("/noktalar", response_model=NoktaListesi, tags=["nokta"])
def noktalar(
    limit: int = Query(default=None, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    kategori: str | None = Query(default=None, description="Örn. cami, han, anit"),
    ilce: str | None = Query(default=None, description="Örn. Çankaya, Altındağ"),
    sehir: str | None = Query(default=None, description="Örn. Ankara"),
    arama: str | None = Query(default=None, description="Ad ve özette metin araması"),
) -> NoktaListesi:
    """Süzgeçli, sayfalanmış nokta listesi."""
    ayar = ayarlar()
    gercek_limit = min(limit or ayar.varsayilan_limit, ayar.en_yuksek_limit)
    satirlar, toplam = sorgular.liste(
        limit=gercek_limit,
        offset=offset,
        kategori=kategori,
        ilce=ilce,
        sehir=sehir,
        arama=arama,
    )
    return NoktaListesi(
        sayfalama=Sayfalama(toplam=toplam, limit=gercek_limit, offset=offset),
        noktalar=satirlar,
    )


@app.get("/noktalar/{slug}", response_model=NoktaDetay, tags=["nokta"])
def nokta_detay(slug: str) -> NoktaDetay:
    """Tek noktanın ayrıntısı ve varsa YouTube referansı."""
    kayit = sorgular.detay(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")
    return NoktaDetay(**kayit)


@app.get("/yakin", response_model=YakinListesi, tags=["nokta"])
def yakin(
    enlem: float = Query(ge=-90, le=90),
    boylam: float = Query(ge=-180, le=180),
    yaricap_m: int = Query(default=None, ge=1, le=100_000),
    limit: int = Query(default=None, ge=1, le=500),
) -> YakinListesi:
    """Merkeze yarıçap içindeki noktalar, yakından uzağa."""
    ayar = ayarlar()
    yaricap = min(yaricap_m or ayar.varsayilan_yaricap_m, ayar.en_yuksek_yaricap_m)
    gercek_limit = min(limit or ayar.varsayilan_limit, ayar.en_yuksek_limit)
    satirlar = sorgular.yakin(enlem, boylam, yaricap, gercek_limit)
    return YakinListesi(
        merkez={"enlem": enlem, "boylam": boylam},
        yaricap_m=yaricap,
        toplam=len(satirlar),
        noktalar=satirlar,
    )


@app.get("/kategoriler", tags=["nokta"])
def kategoriler() -> list[dict]:
    """Kategori listesi ve her kategorideki nokta sayısı."""
    return sorgular.kategoriler()
