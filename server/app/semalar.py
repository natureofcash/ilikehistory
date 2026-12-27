"""API şemaları (Pydantic). Veritabanı satırları bu modellerle dışarı verilir."""

from __future__ import annotations

from pydantic import BaseModel, Field, computed_field


class NoktaOzet(BaseModel):
    """Liste ve yakınlık yanıtlarında dönen hafif nokta."""

    id: str
    slug: str
    ad: str
    enlem: float
    boylam: float
    kategori: str | None = None
    donem: str | None = None
    ilce: str | None = None
    sehir: str | None = None
    ozet: str | None = None
    yayin_durumu: str | None = None
    dogrulama: str | None = Field(
        default=None, description="editor ya da kaynak_dogrulanmali"
    )
    mesafe_m: float | None = Field(
        default=None, description="Yakınlık sorgusunda merkeze uzaklık (metre)"
    )


class YoutubeRef(BaseModel):
    video_id: str
    baslik: str | None = None
    kanal: str | None = None
    yil: int | None = None
    donem: str | None = None
    dogrulandi: bool = False

    @computed_field  # type: ignore[prop-decorator]
    @property
    def gomme_adresi(self) -> str:
        """Gömme adresi; youtube-nocookie kullanılır (gizlilik dostu)."""
        return f"https://www.youtube-nocookie.com/embed/{self.video_id}"


class NoktaDetay(NoktaOzet):
    aciklama: str | None = None
    icerik_baslik: str | None = None
    osm_kimlik: str | None = None
    youtube_ref: YoutubeRef | None = None


class Sayfalama(BaseModel):
    toplam: int
    limit: int
    offset: int


class NoktaListesi(BaseModel):
    sayfalama: Sayfalama
    noktalar: list[NoktaOzet]


class YakinListesi(BaseModel):
    merkez: dict
    yaricap_m: int
    toplam: int
    noktalar: list[NoktaOzet]


class Saglik(BaseModel):
    durum: str
    veritabani: str
    postgis: str
    nokta_sayisi: int
