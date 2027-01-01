"""API şemaları (Pydantic). Veritabanı satırları bu modellerle dışarı verilir."""

from __future__ import annotations

from datetime import datetime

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
    osm_kimlik: str | None = Field(
        default=None, description="OpenStreetMap kimliği, örn. way/363095473"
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


class KaynakKaydi(BaseModel):
    """İçeriğin dayandığı kaynak künyesi."""

    tur: str | None = None
    kurum: str | None = None
    baslik: str | None = None
    yil: int | None = None
    url: str | None = None
    sayfa: str | None = None
    bagimsiz: bool | None = None


class BolumKaydi(BaseModel):
    """Anlatımın başlıklı bir dilimi (`icerik.bolumler`)."""

    baslik: str
    metin: str


class NoktaDetay(NoktaOzet):
    aciklama: str | None = None
    icerik_baslik: str | None = None
    onemli_olaylar: list[str] | None = None
    anlatim_suresi_sn: int | None = None
    kaynaklar: list[KaynakKaydi] = []
    medya: list[MedyaKaydi] = []
    youtube_ref: YoutubeRef | None = None
    youtube: list[YoutubeRef] = Field(
        default_factory=list,
        description="Noktanın tüm doğrulanmış videoları; youtube_ref ilkini taşır",
    )
    dis_icerik: list[DisIcerikKaydi] = Field(
        default_factory=list,
        description="Noktaya bağlı onaylı dış içerik; onaysız satır dönmez",
    )
    bolumler: list[BolumKaydi] | None = Field(
        default=None,
        description=(
            "Anlatımın başlıklı dilimleri; birleşimi `aciklama`ya eşittir. "
            "Yoksa null (tek parça metin)."
        ),
    )


class SosyalPaylasim(BaseModel):
    """E6 — bir noktanın sosyal medya paylaşım bilgileri."""

    slug: str
    baslik: str = Field(description="Kart ve paylaşım başlığı")
    metin: str = Field(description="Gövde metni; karşılaştırma iddiası taşımaz")
    kunye: str = Field(description="Lisansın istediği atıf satırı")
    gorsel: str | None = Field(default=None, description="Paylaşılacak fotoğraf")
    video: str | None = Field(default=None, description="Varsa 9:16 kısa video")
    baglantilar: dict[str, str] = Field(
        default={}, description="Kanal adı → paylaşım adresi"
    )
    onizleme: dict[str, str] = Field(
        default={}, description="Open Graph / Twitter Card etiketleri"
    )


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


# ── B3: Tarihî kişi ────────────────────────────────────────────


class KisiOzet(BaseModel):
    """Liste yanıtlarında dönen hafif kişi."""

    id: str
    slug: str
    ad: str
    dogum_yil: int | None = None
    olum_yil: int | None = None
    biyografi: str | None = None


class KisiNoktasi(BaseModel):
    """Kişinin bağlı olduğu nokta ve ilişki türü."""

    slug: str
    ad: str
    kategori: str | None = None
    iliski: str


class KisiDetay(KisiOzet):
    yayin_durumu: str | None = None
    dogrulayan: str | None = None
    noktalar: list[KisiNoktasi] = []


class KisiListesi(BaseModel):
    sayfalama: Sayfalama
    kisiler: list[KisiOzet]


class NoktaKisisi(BaseModel):
    """Bir noktaya bağlı kişi."""

    slug: str
    ad: str
    dogum_yil: int | None = None
    olum_yil: int | None = None
    iliski: str


# ── B4: Mimari dönüşüm ────────────────────────────────────────


class MimariDonusum(BaseModel):
    id: str
    tur: str = Field(description="insa, ekleme, yikim, restorasyon, kullanim_degisikligi")
    yil: int | None = None
    aciklama: str
    kaynak_id: str | None = None
    medya_id: str | None = None


# ── B5: Medya ─────────────────────────────────────────────────


class DisIcerikKaydi(BaseModel):
    """Bir noktaya bağlı dış içerik: haber, belgesel, araştırma, etkinlik, arşiv, podcast."""

    id: str
    tur: str = Field(description="haber, belgesel, arastirma, etkinlik, arsiv, podcast")
    baslik: str
    kaynak_ad: str = Field(description="Yayıncı, kanal veya kurum adı")
    url: str
    yayin_at: datetime | None = Field(
        default=None, description="Yayın tarihi; arşivde bilinmeyebilir"
    )
    dil: str = Field(default="tr", description="İki harfli ISO dil kodu")
    dogrulama: str = Field(
        default="bekliyor",
        description="bekliyor, onaylandi, reddedildi — onaysız dış içerik yayına gitmez",
    )


class MedyaKaydi(BaseModel):
    id: str
    tur: str = Field(description="foto, ses, video, belge, ar_model")
    dosya_yolu: str
    lisans: str = Field(
        description=(
            "cc0, cc_by, cc_by_sa, cc_by_nc, cc_by_nd, kamu_mali, "
            "kurum_izni, telifli, bilinmiyor"
        )
    )
    lisans_surum: str | None = None
    lisans_metni: str
    lisans_url: str | None = None
    kaynak_url: str | None = None
    yukleyen: str | None = None
    cekim_at: datetime | None = Field(
        default=None,
        description="Çekim tarihi; arşiv fotoğrafında dolu (E1/E2)",
    )
    arsiv_turu: str | None = Field(
        default=None,
        description="None = güncel fotoğraf, 'arsiv' = tarihî arşiv görseli",
    )
    bolum_sira: int | None = Field(
        default=None,
        description="Ses kaydının bölüm sırası (0 tabanlı); tek parça seste null",
    )
    bolum_baslik: str | None = Field(
        default=None, description="Ses kaydının bölüm başlığı"
    )
    sure_sn: int | None = Field(
        default=None, description="Ses kaydının ölçülmüş süresi, saniye"
    )
    kamera_yonu: float | None = Field(
        default=None,
        description="Kameranın baktığı yön, 0–360 derece; E2 açı eşleşmesi",
    )
    dogrulama: str = Field(
        default="bekliyor",
        description="bekliyor, onaylandi, reddedildi — C2 doğrulama kuyruğu",
    )


class VeriSeti(BaseModel):
    """Uygulamanın çevrimdışı veri seti; `noktalar.json` ile aynı biçim."""

    surum: int = Field(description="Nokta + künye + medya satır sayısı")
    sehir: str = "Ankara"
    noktalar: list[NoktaDetay] = []
