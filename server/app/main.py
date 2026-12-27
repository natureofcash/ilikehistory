"""I Like History API — FastAPI giriş noktası."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import sorgular
from .ayarlar import ayarlar
from .semalar import (
    KisiDetay,
    KisiListesi,
    MedyaKaydi,
    MimariDonusum,
    NoktaDetay,
    NoktaKisisi,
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


# ── B3: Tarihî kişi ────────────────────────────────────────────


@app.get("/kisiler", response_model=KisiListesi, tags=["kisi"])
def kisiler(
    limit: int = Query(default=None, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    arama: str | None = Query(default=None, description="Ad içinde metin araması"),
) -> KisiListesi:
    """Yayındaki tarihî kişiler, sayfalanmış."""
    ayar = ayarlar()
    gercek_limit = min(limit or ayar.varsayilan_limit, ayar.en_yuksek_limit)
    satirlar, toplam = sorgular.kisi_listesi(gercek_limit, offset, arama)
    return KisiListesi(
        sayfalama=Sayfalama(toplam=toplam, limit=gercek_limit, offset=offset),
        kisiler=satirlar,
    )


@app.get("/kisiler/{slug}", response_model=KisiDetay, tags=["kisi"])
def kisi_detay(slug: str) -> KisiDetay:
    """Tek kişi ve bağlı olduğu noktalar."""
    kayit = sorgular.kisi_detay(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"kisi bulunamadi: {slug}")
    return KisiDetay(**kayit)


@app.get("/noktalar/{slug}/kisiler", response_model=list[NoktaKisisi], tags=["kisi"])
def nokta_kisileri(slug: str) -> list[NoktaKisisi]:
    """Bir noktaya bağlı kişiler."""
    kayit = sorgular.nokta_kisileri(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")
    return [NoktaKisisi(**s) for s in kayit]


# ── B4: Mimari dönüşüm ────────────────────────────────────────


@app.get("/noktalar/{slug}/mimari", response_model=list[MimariDonusum], tags=["nokta"])
def nokta_mimari(slug: str) -> list[MimariDonusum]:
    """Bir noktanın mimari dönüşüm geçmişi."""
    kayit = sorgular.nokta_mimari(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")
    return [MimariDonusum(**s) for s in kayit]


# ── B5: Medya ─────────────────────────────────────────────────


@app.get("/noktalar/{slug}/medya", response_model=list[MedyaKaydi], tags=["nokta"])
def nokta_medya(slug: str) -> list[MedyaKaydi]:
    """Bir noktanın medya ve lisans kayıtları."""
    kayit = sorgular.nokta_medya(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")
    return [MedyaKaydi(**s) for s in kayit]


# ── C1: Yönetim paneli (sunucu tarafı HTML) ───────────────────

_SABLON_DIZINI = Path(__file__).parent / "sablonlar"
_sablonlar = Jinja2Templates(directory=str(_SABLON_DIZINI))

_YONETIM_LIMIT = 25


def _sayfa_adresi(offset: int, limit: int, arama: str | None) -> str:
    adres = f"/yonetim?offset={offset}&limit={limit}"
    if arama:
        adres += f"&arama={arama}"
    return adres


@app.get("/yonetim", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_listesi(
    request: Request,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=_YONETIM_LIMIT, ge=1, le=200),
    arama: str | None = Query(default=None),
    mesaj: str | None = Query(default=None),
):
    """Nokta listesi: yayın durumu ve doğrulama tek bakışta."""
    satirlar, toplam = sorgular.yonetim_noktalari(limit, offset, arama)
    son = min(offset + limit, toplam)
    return _sablonlar.TemplateResponse(
        request,
        "yonetim_liste.html",
        {
            "noktalar": satirlar,
            "toplam": toplam,
            "offset": offset,
            "limit": limit,
            "arama": arama,
            "sayfa": (offset // limit) + 1,
            "onceki_var": offset > 0,
            "sonraki_var": offset + limit < toplam,
            "onceki_adres": _sayfa_adresi(max(offset - limit, 0), limit, arama),
            "sonraki_adres": _sayfa_adresi(offset + limit, limit, arama),
            "aralik": f"{offset + 1}–{son} / {toplam}" if toplam else "0 kayıt",
            "mesaj": mesaj,
        },
    )


def _durumlar(secili: str | None) -> list[dict]:
    return [
        {"deger": d, "secili": d == (secili or "taslak")}
        for d in ("taslak", "dogrulama", "yayinda", "arsiv")
    ]


@app.get("/yonetim/nokta/{slug}", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_detay(
    request: Request,
    slug: str,
    mesaj: str | None = Query(default=None),
    hata: str | None = Query(default=None),
):
    """Tek noktanın düzenleme formu."""
    kayit = sorgular.yonetim_nokta(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")
    return _sablonlar.TemplateResponse(
        request,
        "yonetim_detay.html",
        {
            "n": kayit,
            "durumlar": _durumlar(kayit.get("yayin_durumu")),
            "mesaj": mesaj,
            "hata": hata,
        },
    )


def _sayi(metin: str | None, varsayilan: int | None) -> int | None:
    """Boş ya da sayı olmayan metni varsayılana düşürür."""
    if metin is None or not metin.strip():
        return varsayilan
    try:
        return int(metin.strip())
    except ValueError:
        return varsayilan


@app.post("/yonetim/nokta/{slug}", tags=["yonetim"])
def yonetim_kaydet(
    slug: str,
    ad: str = Form(...),
    kategori: str = Form(default=""),
    donem: str = Form(default=""),
    ilce: str = Form(default=""),
    etkilesim_yari_capi_m: str = Form(default=""),
    arac_yari_capi_m: str = Form(default=""),
    aktif: str | None = Form(default=None),
    baslik: str = Form(default=""),
    ozet: str = Form(default=""),
    aciklama: str = Form(default=""),
    yayin_durumu: str = Form(default="taslak"),
    dogrulayan: str = Form(default=""),
):
    """Nokta ve Türkçe içerik satırını kaydeder, listeye döner."""
    kayit = sorgular.yonetim_nokta(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")

    # Veritabanı kısıtı yayında doğrulayan ister; burada önceden yakalanır.
    dogrulayan_temiz = dogrulayan.strip() or None
    if yayin_durumu == "yayinda" and dogrulayan_temiz is None:
        return RedirectResponse(
            f"/yonetim/nokta/{slug}?hata=Yayina+almak+icin+dogrulayan+zorunlu",
            status_code=303,
        )

    sorgular.nokta_guncelle(
        slug,
        {
            "ad": ad.strip(),
            "kategori": kategori.strip() or None,
            "donem": donem.strip() or None,
            "ilce": ilce.strip() or None,
            "etkilesim_yari_capi_m": _sayi(etkilesim_yari_capi_m, 150),
            "arac_yari_capi_m": _sayi(arac_yari_capi_m, 500),
            "aktif": aktif == "1",
        },
    )
    sorgular.icerik_guncelle(
        kayit["id"],
        {
            "baslik": baslik.strip() or ad.strip(),
            "ozet": ozet.strip() or None,
            "aciklama": aciklama.strip() or "[Anlatım henüz yazılmadı — kaynak doğrulanmalı]",
            "yayin_durumu": yayin_durumu,
            "dogrulayan": dogrulayan_temiz,
            "dogrulama_at": "now()" if dogrulayan_temiz else None,
        },
    )
    return RedirectResponse(
        f"/yonetim?mesaj={slug}+kaydedildi", status_code=303
    )


# ── C2: Kaynak ve medya doğrulama ekranı ──────────────────────


def _dogrulama_adresi(offset: int, limit: int, durum: str | None, arama: str | None) -> str:
    adres = f"/yonetim/dogrulama?offset={offset}&limit={limit}"
    if durum:
        adres += f"&durum={durum}"
    if arama:
        adres += f"&arama={arama}"
    return adres


@app.get("/yonetim/dogrulama", response_class=HTMLResponse, tags=["yonetim"])
def dogrulama_kuyrugu(
    request: Request,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=_YONETIM_LIMIT, ge=1, le=200),
    durum: str | None = Query(default=None),
    arama: str | None = Query(default=None),
    mesaj: str | None = Query(default=None),
    hata: str | None = Query(default=None),
):
    """Doğrulama kuyruğu: fotoğraf künyeleri ve kaynak künyeleri."""
    medya, medya_toplam = sorgular.medya_kuyrugu(limit, offset, durum, arama)
    kaynaklar, kaynak_toplam = sorgular.kaynak_kuyrugu(limit, offset, durum, arama)
    toplam = max(medya_toplam, kaynak_toplam)
    son = min(offset + limit, toplam)
    return _sablonlar.TemplateResponse(
        request,
        "dogrulama.html",
        {
            "medya": medya,
            "kaynaklar": kaynaklar,
            "sayilar": sorgular.dogrulama_sayilari(),
            "durum": durum,
            "arama": arama,
            "offset": offset,
            "limit": limit,
            "onceki_var": offset > 0,
            "sonraki_var": offset + limit < toplam,
            "onceki_adres": _dogrulama_adresi(max(offset - limit, 0), limit, durum, arama),
            "sonraki_adres": _dogrulama_adresi(offset + limit, limit, durum, arama),
            "aralik": f"{offset + 1}–{son} / {toplam}" if toplam else "0 kayıt",
            "donus": _dogrulama_adresi(offset, limit, durum, arama),
            "varsayilan_dogrulayan": "kivanc",
            "mesaj": mesaj,
            "hata": hata,
        },
    )


def _dogrulama_sonucu(durum: str, dogrulayan: str, gerekce: str | None) -> str | None:
    """Form doğrulaması: hata metni ya da None."""
    if durum not in ("onaylandi", "reddedildi", "bekliyor"):
        return "Gecersiz durum"
    if durum != "bekliyor" and not dogrulayan.strip():
        return "Onay ve ret icin dogrulayan zorunlu"
    if durum == "reddedildi" and not (gerekce or "").strip():
        return "Ret icin gerekce zorunlu"
    return None


def _donus_adresi(donus: str, anahtar: str, deger: str) -> str:
    """Dönüş adresine sorgu parametresi ekler; ayırıcıyı doğru seçer."""
    ayirici = "&" if "?" in donus else "?"
    return f"{donus}{ayirici}{anahtar}={deger}"


@app.post("/yonetim/dogrulama/medya/{medya_id}", tags=["yonetim"])
def medya_dogrula_kaydet(
    medya_id: str,
    durum: str = Form(...),
    dogrulayan: str = Form(default=""),
    gerekce: str = Form(default=""),
    donus: str = Form(default="/yonetim/dogrulama"),
):
    """Tek fotoğraf künyesinin durumunu yazar."""
    hata = _dogrulama_sonucu(durum, dogrulayan, gerekce)
    if hata:
        return RedirectResponse(_donus_adresi(donus, "hata", hata), status_code=303)
    sorgular.medya_dogrula(medya_id, durum, dogrulayan.strip(), gerekce.strip() or None)
    return RedirectResponse(
        _donus_adresi(donus, "mesaj", f"fotograf+{durum}"), status_code=303
    )


@app.post("/yonetim/dogrulama/kaynak/{kaynak_id}", tags=["yonetim"])
def kaynak_dogrula_kaydet(
    kaynak_id: str,
    durum: str = Form(...),
    dogrulayan: str = Form(default=""),
    gerekce: str = Form(default=""),
    donus: str = Form(default="/yonetim/dogrulama"),
):
    """Tek kaynak künyesinin durumunu yazar."""
    hata = _dogrulama_sonucu(durum, dogrulayan, gerekce)
    if hata:
        return RedirectResponse(_donus_adresi(donus, "hata", hata), status_code=303)
    sorgular.kaynak_dogrula(kaynak_id, durum, dogrulayan.strip(), gerekce.strip() or None)
    return RedirectResponse(
        _donus_adresi(donus, "mesaj", f"kaynak+{durum}"), status_code=303
    )
