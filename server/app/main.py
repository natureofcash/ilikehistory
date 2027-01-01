"""I Like History API — FastAPI giriş noktası."""

from __future__ import annotations

import uuid
from urllib.parse import quote
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    PlainTextResponse,
    RedirectResponse,
)
from fastapi.templating import Jinja2Templates

from . import sorgular, sosyal
from .ayarlar import ayarlar
from .semalar import (
    DisIcerikKaydi,
    KisiDetay,
    KisiListesi,
    MedyaKaydi,
    MimariDonusum,
    NoktaDetay,
    NoktaKisisi,
    NoktaListesi,
    Saglik,
    Sayfalama,
    SosyalPaylasim,
    VeriSeti,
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


# Yönetim paneli uçlarında kimlik doğrulama yok (localhost varsayımı). Saha
# sunucusunda `ILH_YONETIM=0` ile bu uçlar kapanır; istek 404 alır.
# `/medya-dosya` ve `/medya-video` kapanmaz: ses oynatma ve paylaşım önizlemesi
# bu uçları kullanır.
_YONETIM_YOLU = "/yonetim"


@app.middleware("http")
async def yonetim_kapisi(request: Request, call_next):
    if not ayarlar().yonetim and request.url.path.startswith(_YONETIM_YOLU):
        return PlainTextResponse("Not Found", status_code=404)
    return await call_next(request)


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


@app.get("/veri-seti", response_model=VeriSeti, tags=["nokta"])
def veri_seti() -> VeriSeti:
    """Uygulamanın çevrimdışı veri seti: 150 nokta, içerik, künye ve medya.

    `NoktaDeposu.yukle()` bu ucu bir kez çağırır. `surum` alanı nokta, içerik,
    künye ve medya satırlarının toplamından türetilir; herhangi biri değişince
    artar ve cihaz önbelleği yenilenir.
    """
    noktalar = sorgular.toplu_noktalar()
    surum = sum(
        1
        + len(n.get("kaynaklar") or [])
        + len(n.get("medya") or [])
        + len(n.get("youtube") or [])
        + len(n.get("dis_icerik") or [])
        for n in noktalar
    )
    return VeriSeti(surum=surum, sehir="Ankara", noktalar=noktalar)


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


@app.get(
    "/noktalar/{slug}/dis-icerik",
    response_model=list[DisIcerikKaydi],
    tags=["nokta"],
)
def nokta_dis_icerik(slug: str, tur: str | None = None) -> list[DisIcerikKaydi]:
    """Bir noktanın onaylı dış içeriği (haber, belgesel, araştırma, etkinlik, arşiv).

    Yalnız onaydan geçmiş satırlar döner.
    """
    kayit = sorgular.nokta_dis_icerik(slug, tur)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")
    return [DisIcerikKaydi(**s) for s in kayit]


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
            "rozet": "C1 · nokta yönetimi",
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
            "rozet": "C1 · nokta yönetimi",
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
            "rozet": "C2 · kaynak doğrulama",
            "toplam": toplam,
            "sayac": medya_toplam + kaynak_toplam,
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
        _donus_adresi(donus, "mesaj", f"medya+{durum}"), status_code=303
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


# ── C3: Tarihî kişi yönetimi ──────────────────────────────────

_ILISKILER = ("dogdu", "yasadigi", "yaptirdigi", "defnedildigi", "eser_biraktigi", "ad_verdigi")
_KISI_DURUMLARI = ("taslak", "dogrulama", "yayinda", "arsiv")


def _sluglastir(metin: str) -> str:
    """Türkçe karakterleri ASCII'ye çevirip slug üretir."""
    esleme = {"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
              "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c"}
    for kaynak, hedef in esleme.items():
        metin = metin.replace(kaynak, hedef)
    metin = metin.lower()
    parcalar = [p for p in "".join(c if c.isalnum() else " " for c in metin).split() if p]
    return "-".join(parcalar) or "kisi"


def _kisi_adresi(slug: str, anahtar: str, deger: str) -> str:
    return f"/yonetim/kisi/{slug}?{anahtar}={deger}"


@app.get("/yonetim/kisiler", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_kisi_listesi(
    request: Request,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=_YONETIM_LIMIT, ge=1, le=200),
    arama: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    mesaj: str | None = Query(default=None),
    hata: str | None = Query(default=None),
):
    """Kişi listesi: yayın durumu ve bağlı nokta sayısı."""
    satirlar, toplam = sorgular.yonetim_kisileri(limit, offset, arama, durum)
    son = min(offset + limit, toplam)
    adres = f"/yonetim/kisiler?offset={offset}&limit={limit}"
    if durum:
        adres += f"&durum={durum}"
    if arama:
        adres += f"&arama={arama}"
    return _sablonlar.TemplateResponse(
        request,
        "kisi_liste.html",
        {
            "kisiler": satirlar,
            "sayilar": sorgular.kisi_sayilari(),
            "toplam": toplam,
            "offset": offset,
            "limit": limit,
            "arama": arama,
            "durum": durum,
            "onceki_var": offset > 0,
            "sonraki_var": offset + limit < toplam,
            "onceki_adres": f"/yonetim/kisiler?offset={max(offset - limit, 0)}&limit={limit}"
            + (f"&durum={durum}" if durum else "")
            + (f"&arama={arama}" if arama else ""),
            "sonraki_adres": f"/yonetim/kisiler?offset={offset + limit}&limit={limit}"
            + (f"&durum={durum}" if durum else "")
            + (f"&arama={arama}" if arama else ""),
            "aralik": f"{offset + 1}–{son} / {toplam}" if toplam else "0 kayıt",
            "rozet": "C3 · tarihî kişi yönetimi",
            "mesaj": mesaj,
            "hata": hata,
        },
    )


def _kisi_formu(kayit: dict | None, durumlar: list[dict], noktalar: list[dict]) -> dict:
    return {
        "k": kayit or {},
        "durumlar": durumlar,
        "noktalar": noktalar,
        "ilisikler": _ILISKILER,
    }


@app.get("/yonetim/kisi/yeni", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_kisi_yeni(request: Request, hata: str | None = Query(default=None)):
    """Boş kişi formu."""
    return _sablonlar.TemplateResponse(
        request,
        "kisi_detay.html",
        {
            **_kisi_formu(
                None,
                [{"deger": d, "secili": d == "taslak"} for d in _KISI_DURUMLARI],
                sorgular.nokta_secenekleri(),
            ),
            "yeni": True,
            "rozet": "C3 · tarihî kişi yönetimi",
            "mesaj": None,
            "hata": hata,
        },
    )


@app.post("/yonetim/kisi/yeni", tags=["yonetim"])
def yonetim_kisi_ekle(
    ad: str = Form(...),
    slug: str = Form(default=""),
    dogum_yil: str = Form(default=""),
    olum_yil: str = Form(default=""),
    biyografi: str = Form(default=""),
    yayin_durumu: str = Form(default="taslak"),
    dogrulayan: str = Form(default=""),
):
    """Yeni kişi ekler; slug boşsa addan üretilir."""
    ad_temiz = ad.strip()
    if not ad_temiz:
        return RedirectResponse("/yonetim/kisi/yeni?hata=Ad+zorunlu", status_code=303)
    slug_temiz = _sluglastir(slug.strip() or ad_temiz)
    dogrulayan_temiz = dogrulayan.strip() or None
    if yayin_durumu == "yayinda" and dogrulayan_temiz is None:
        return RedirectResponse(
            "/yonetim/kisi/yeni?hata=Yayina+almak+icin+dogrulayan+zorunlu", status_code=303
        )
    if sorgular.yonetim_kisi(slug_temiz) is not None:
        return RedirectResponse(
            f"/yonetim/kisi/yeni?hata=Bu+slug+zaten+var:+{slug_temiz}", status_code=303
        )
    sorgular.kisi_ekle(
        {
            "slug": slug_temiz,
            "ad": ad_temiz,
            "dogum_yil": _sayi(dogum_yil, None),
            "olum_yil": _sayi(olum_yil, None),
            "biyografi": biyografi.strip() or None,
            "yayin_durumu": yayin_durumu if yayin_durumu in _KISI_DURUMLARI else "taslak",
            "dogrulayan": dogrulayan_temiz,
        }
    )
    return RedirectResponse(f"/yonetim/kisiler?mesaj={slug_temiz}+eklendi", status_code=303)


@app.get("/yonetim/kisi/{slug}", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_kisi_detay(
    request: Request,
    slug: str,
    mesaj: str | None = Query(default=None),
    hata: str | None = Query(default=None),
):
    """Tek kişinin düzenleme formu ve bağlı noktaları."""
    kayit = sorgular.yonetim_kisi(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"kisi bulunamadi: {slug}")
    return _sablonlar.TemplateResponse(
        request,
        "kisi_detay.html",
        {
            **_kisi_formu(
                kayit,
                [{"deger": d, "secili": d == kayit.get("yayin_durumu")} for d in _KISI_DURUMLARI],
                sorgular.nokta_secenekleri(),
            ),
            "yeni": False,
            "rozet": "C3 · tarihî kişi yönetimi",
            "sayac": len(kayit.get("noktalar") or []),
            "mesaj": mesaj,
            "hata": hata,
        },
    )


@app.post("/yonetim/kisi/{slug}", tags=["yonetim"])
def yonetim_kisi_kaydet(
    slug: str,
    ad: str = Form(...),
    dogum_yil: str = Form(default=""),
    olum_yil: str = Form(default=""),
    biyografi: str = Form(default=""),
    yayin_durumu: str = Form(default="taslak"),
    dogrulayan: str = Form(default=""),
):
    """Kişi satırını kaydeder."""
    kayit = sorgular.yonetim_kisi(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"kisi bulunamadi: {slug}")

    dogrulayan_temiz = dogrulayan.strip() or None
    if yayin_durumu == "yayinda" and dogrulayan_temiz is None:
        return RedirectResponse(
            _kisi_adresi(slug, "hata", "Yayina+almak+icin+dogrulayan+zorunlu"), status_code=303
        )
    sorgular.kisi_guncelle(
        slug,
        {
            "ad": ad.strip(),
            "dogum_yil": _sayi(dogum_yil, None),
            "olum_yil": _sayi(olum_yil, None),
            "biyografi": biyografi.strip() or None,
            "yayin_durumu": yayin_durumu if yayin_durumu in _KISI_DURUMLARI else "taslak",
            "dogrulayan": dogrulayan_temiz,
        },
    )
    return RedirectResponse(_kisi_adresi(slug, "mesaj", "kaydedildi"), status_code=303)


@app.post("/yonetim/kisi/{slug}/nokta", tags=["yonetim"])
def yonetim_kisi_nokta_ekle(
    slug: str,
    nokta_slug: str = Form(...),
    iliski: str = Form(...),
):
    """Kişiyi bir noktaya bağlar."""
    kayit = sorgular.yonetim_kisi(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"kisi bulunamadi: {slug}")
    if iliski not in _ILISKILER:
        return RedirectResponse(_kisi_adresi(slug, "hata", "Gecersiz+iliski"), status_code=303)
    yazilan = sorgular.kisi_nokta_ekle(kayit["id"], nokta_slug.strip(), iliski)
    if yazilan == 0:
        return RedirectResponse(
            _kisi_adresi(slug, "hata", "Nokta+bulunamadi+ya+da+bag+zaten+var"), status_code=303
        )
    return RedirectResponse(_kisi_adresi(slug, "mesaj", "nokta+baglandi"), status_code=303)


@app.post("/yonetim/kisi/{slug}/nokta/sil", tags=["yonetim"])
def yonetim_kisi_nokta_sil(
    slug: str,
    nokta_slug: str = Form(...),
    iliski: str = Form(...),
):
    """Kişi–nokta bağını kaldırır."""
    kayit = sorgular.yonetim_kisi(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"kisi bulunamadi: {slug}")
    silinen = sorgular.kisi_nokta_sil(kayit["id"], nokta_slug.strip(), iliski)
    if silinen == 0:
        return RedirectResponse(_kisi_adresi(slug, "hata", "Bag+bulunamadi"), status_code=303)
    return RedirectResponse(_kisi_adresi(slug, "mesaj", "bag+kaldirildi"), status_code=303)


# ── C4: Medya yükleme ─────────────────────────────────────────

_MEDYA_TURLERI = ("foto", "ses", "video", "belge", "ar_model")
_LISANSLAR = (
    "cc0", "cc_by", "cc_by_sa", "cc_by_nc", "cc_by_nd",
    "kamu_mali", "kurum_izni", "telifli", "bilinmiyor",
)
_LISANS_METINLERI = {
    "cc0": "CC0 1.0 (kamu malı)",
    "cc_by": "CC BY 4.0",
    "cc_by_sa": "CC BY-SA 4.0",
    "cc_by_nc": "CC BY-NC 4.0",
    "cc_by_nd": "CC BY-ND 4.0",
    "kamu_mali": "Kamu malı",
    "kurum_izni": "Kurum izniyle",
    "telifli": "Telifli — izinli kullanım",
    "bilinmiyor": "Lisans bilinmiyor",
}
_LISANS_ADRESLERI = {
    "cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "cc_by": "https://creativecommons.org/licenses/by/4.0/",
    "cc_by_sa": "https://creativecommons.org/licenses/by-sa/4.0/",
    "cc_by_nc": "https://creativecommons.org/licenses/by-nc/4.0/",
    "cc_by_nd": "https://creativecommons.org/licenses/by-nd/4.0/",
    "kamu_mali": "https://creativecommons.org/publicdomain/mark/1.0/",
}
_UZANTILAR = {
    "foto": {".jpg", ".jpeg", ".png", ".webp"},
    "ses": {".mp3", ".m4a", ".ogg", ".wav"},
    "video": {".mp4", ".webm"},
    "belge": {".pdf"},
    "ar_model": {".glb", ".gltf", ".usdz"},
}


def _yukleme_dizini() -> Path:
    """Yükleme dizinini oluşturur ve yolunu döndürür."""
    dizin = Path(ayarlar().yukleme_dizini)
    if not dizin.is_absolute():
        dizin = Path(__file__).parent.parent / dizin
    dizin.mkdir(parents=True, exist_ok=True)
    return dizin


def _guvenli_ad(ad: str) -> str:
    """Dosya adını yol karakterlerinden arındırır."""
    temiz = "".join(c if (c.isalnum() or c in "._-") else "-" for c in ad)
    return temiz.strip("-.") or "dosya"


@app.get("/yonetim/medya", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_medya(
    request: Request,
    mesaj: str | None = Query(default=None),
    hata: str | None = Query(default=None),
):
    """Medya yükleme ekranı: nokta seç, dosya yükle, lisans künyesi gir."""
    return _sablonlar.TemplateResponse(
        request,
        "medya_yukle.html",
        {
            "noktalar": sorgular.nokta_secenekleri(limit=500),
            "tasarruf": _MEDYA_TURLERI,
            "lisanslar": _LISANSLAR,
            "lisans_metinleri": _LISANS_METINLERI,
            "ozet": sorgular.medya_ozeti(),
            "son_medya": sorgular.medya_kuyrugu(20, 0, None, None)[0],
            "rozet": "C4 · medya yükleme",
            "sayac": sorgular.medya_ozeti()["toplam"],
            "mesaj": mesaj,
            "hata": hata,
        },
    )


@app.post("/yonetim/medya", tags=["yonetim"])
async def yonetim_medya_yukle(
    nokta_slug: str = Form(...),
    tur: str = Form(...),
    lisans: str = Form(...),
    lisans_surum: str = Form(default=""),
    kaynak_url: str = Form(default=""),
    yukleyen: str = Form(default=""),
    kamera_yonu: str = Form(default=""),
    cekim_at: str = Form(default=""),
    dosya: UploadFile | None = File(default=None),
    dosya_url: str = Form(default=""),
):
    """Dosyayı diske yazar, medya satırını `bekliyor` durumunda ekler."""
    if tur not in _MEDYA_TURLERI:
        return RedirectResponse("/yonetim/medya?hata=Gecersiz+tur", status_code=303)
    if lisans not in _LISANSLAR:
        return RedirectResponse("/yonetim/medya?hata=Gecersiz+lisans", status_code=303)

    adres = dosya_url.strip()
    if dosya is not None and dosya.filename:
        uzanti = Path(dosya.filename).suffix.lower()
        if uzanti not in _UZANTILAR[tur]:
            return RedirectResponse(
                f"/yonetim/medya?hata=Bu+tur+icin+uzanti+uygun+degil:+{uzanti or 'yok'}",
                status_code=303,
            )
        icerik = await dosya.read()
        sinir = ayarlar().en_yuksek_dosya_mb * 1024 * 1024
        if len(icerik) > sinir:
            return RedirectResponse(
                f"/yonetim/medya?hata=Dosya+{ayarlar().en_yuksek_dosya_mb}MB+sinirini+asiyor",
                status_code=303,
            )
        hedef_ad = f"{uuid.uuid4().hex}-{_guvenli_ad(dosya.filename)}"
        hedef = _yukleme_dizini() / hedef_ad
        hedef.write_bytes(icerik)
        adres = f"/medya-dosya/{hedef_ad}"
    elif not adres:
        return RedirectResponse("/yonetim/medya?hata=Dosya+ya+da+adres+zorunlu", status_code=303)

    lisans_url = _LISANS_ADRESLERI.get(lisans)
    if lisans_url is None and lisans not in ("telifli", "bilinmiyor"):
        lisans_url = kaynak_url.strip() or None
    if lisans not in ("telifli", "bilinmiyor") and not lisans_url:
        return RedirectResponse(
            "/yonetim/medya?hata=Bu+lisans+icin+lisans+adresi+zorunlu", status_code=303
        )

    yon = None
    if kamera_yonu.strip():
        try:
            yon = float(kamera_yonu.strip().replace(",", "."))
        except ValueError:
            return RedirectResponse("/yonetim/medya?hata=Kamera+yonu+sayi+olmali", status_code=303)
        if not 0 <= yon <= 360:
            return RedirectResponse(
                "/yonetim/medya?hata=Kamera+yonu+0-360+araliginda+olmali", status_code=303
            )

    yeni = sorgular.medya_ekle(
        {
            "nokta_slug": nokta_slug.strip(),
            "tur": tur,
            "dosya_yolu": adres,
            "lisans": lisans,
            "lisans_surum": lisans_surum.strip() or None,
            "lisans_metni": _LISANS_METINLERI[lisans],
            "lisans_url": lisans_url,
            "kaynak_url": kaynak_url.strip() or None,
            "yukleyen": yukleyen.strip() or None,
            "cekim_at": cekim_at.strip() or None,
            "kamera_yonu": yon,
        }
    )
    if yeni is None:
        return RedirectResponse(
            f"/yonetim/medya?hata=Nokta+bulunamadi:+{nokta_slug}", status_code=303
        )
    return RedirectResponse(
        f"/yonetim/medya?mesaj={tur}+eklendi+({nokta_slug})", status_code=303
    )


@app.get("/medya-dosya/{ad}", tags=["yonetim"])
def medya_dosya(ad: str):
    """Yüklenen dosyayı servis eder."""
    guvenli = _guvenli_ad(ad)
    if guvenli != ad:
        raise HTTPException(status_code=404, detail="dosya bulunamadi")
    yol = _yukleme_dizini() / guvenli
    if not yol.is_file():
        raise HTTPException(status_code=404, detail="dosya bulunamadi")
    return FileResponse(yol)


@app.get("/medya-video/{ad}", tags=["sosyal"])
def medya_video(ad: str):
    """E5 çıktısı kısa videoyu servis eder (`server/yuklemeler/video/`)."""
    guvenli = _guvenli_ad(ad)
    if guvenli != ad or not guvenli.endswith(".mp4"):
        raise HTTPException(status_code=404, detail="dosya bulunamadi")
    yol = _yukleme_dizini() / "video" / guvenli
    if not yol.is_file():
        raise HTTPException(status_code=404, detail="dosya bulunamadi")
    return FileResponse(yol, media_type="video/mp4")


@app.post("/yonetim/medya/{medya_id}/sil", tags=["yonetim"])
def yonetim_medya_sil(medya_id: str):
    """Medya satırını ve diskteki dosyasını siler."""
    yol = sorgular.medya_sil(medya_id)
    if yol is None:
        return RedirectResponse("/yonetim/medya?hata=Medya+bulunamadi", status_code=303)
    if yol.startswith("/medya-dosya/"):
        dosya = _yukleme_dizini() / _guvenli_ad(yol.rsplit("/", 1)[-1])
        if dosya.is_file():
            dosya.unlink()
    return RedirectResponse("/yonetim/medya?mesaj=medya+silindi", status_code=303)


# ── C6: Yayın ve arşiv kontrolü ───────────────────────────────

_YAYIN_DURUMLARI = ("taslak", "dogrulama", "yayinda", "arsiv")
_YAYIN_ETIKETLERI = {
    "taslak": "Taslak",
    "dogrulama": "Doğrulama",
    "yayinda": "Yayında",
    "arsiv": "Arşiv",
}


@app.get("/yonetim/yayin", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_yayin(
    request: Request,
    durum: str | None = Query(default=None),
    arama: str | None = Query(default=None),
    sayfa: int = Query(default=1, ge=1),
    mesaj: str | None = Query(default=None),
    hata: str | None = Query(default=None),
):
    """Yayın panosu: dört durum, süzgeç, arama, tekli ve toplu durum değişimi."""
    satirlar, toplam = sorgular.yayin_panosu(
        durum=durum,
        arama=arama,
        limit=_YONETIM_LIMIT,
        offset=(sayfa - 1) * _YONETIM_LIMIT,
    )
    return _sablonlar.TemplateResponse(
        request,
        "yayin_panosu.html",
        {
            "satirlar": satirlar,
            "toplam": toplam,
            "sayfa": sayfa,
            "sayfa_sayisi": max(1, -(-toplam // _YONETIM_LIMIT)),
            "durum": durum if durum in _YAYIN_DURUMLARI else None,
            "arama": arama or "",
            "sayilar": sorgular.yayin_sayilari(),
            "durumlar": _YAYIN_DURUMLARI,
            "etiketler": _YAYIN_ETIKETLERI,
            "sayfa_adresi": _yayin_adresi,
            "onceki_adres": (
                _yayin_adresi(durum=durum, arama=arama, sayfa=sayfa - 1) if sayfa > 1 else None
            ),
            "sonraki_adres": (
                _yayin_adresi(durum=durum, arama=arama, sayfa=sayfa + 1)
                if sayfa < max(1, -(-toplam // _YONETIM_LIMIT))
                else None
            ),
            "rozet": "C6 · yayın ve arşiv",
            "sayac": toplam,
            "mesaj": mesaj,
            "hata": hata,
        },
    )


def _yayin_adresi(
    durum: str | None = None,
    arama: str | None = None,
    sayfa: int | None = None,
    anahtar: str | None = None,
    deger: str | None = None,
) -> str:
    """Yayın panosu adresini parametrelerle kurar."""
    parcalar: list[str] = []
    if durum:
        parcalar.append(f"durum={quote(durum)}")
    if arama:
        parcalar.append(f"arama={quote(arama)}")
    if sayfa and sayfa > 1:
        parcalar.append(f"sayfa={sayfa}")
    if anahtar and deger:
        parcalar.append(f"{anahtar}={quote(deger)}")
    return "/yonetim/yayin" + (f"?{'&'.join(parcalar)}" if parcalar else "")


@app.post("/yonetim/yayin/toplu", tags=["yonetim"])
def yonetim_yayin_toplu(
    sluglar: list[str] = Form(default=[]),
    durum: str = Form(...),
    dogrulayan: str = Form(default=""),
    donus: str = Form(default="/yonetim/yayin"),
):
    """Seçili noktaların yayın durumunu topluca değiştirir."""
    if durum not in _YAYIN_DURUMLARI:
        return RedirectResponse(_donus_adresi(donus, "hata", "Gecersiz durum"), status_code=303)
    if not sluglar:
        return RedirectResponse(
            _donus_adresi(donus, "hata", "Hic nokta secilmedi"), status_code=303
        )
    dogrulayan_temiz = dogrulayan.strip() or None
    if durum == "yayinda" and dogrulayan_temiz is None:
        return RedirectResponse(
            _donus_adresi(donus, "hata", "Yayina almak icin dogrulayan zorunlu"),
            status_code=303,
        )
    etkilenen = sorgular.yayin_toplu(sluglar, durum, dogrulayan_temiz)
    if etkilenen == 0:
        return RedirectResponse(
            _donus_adresi(donus, "hata", "Hicbir satir degismedi"), status_code=303
        )
    return RedirectResponse(
        _donus_adresi(donus, "mesaj", f"{etkilenen} nokta -> {durum}"), status_code=303
    )


@app.post("/yonetim/yayin/{slug}", tags=["yonetim"])
def yonetim_yayin_degistir(
    slug: str,
    durum: str = Form(...),
    dogrulayan: str = Form(default=""),
    donus: str = Form(default="/yonetim/yayin"),
):
    """Tek noktanın yayın durumunu değiştirir."""
    if durum not in _YAYIN_DURUMLARI:
        return RedirectResponse(_donus_adresi(donus, "hata", "Gecersiz durum"), status_code=303)
    dogrulayan_temiz = dogrulayan.strip() or None
    if durum == "yayinda" and dogrulayan_temiz is None:
        return RedirectResponse(
            _donus_adresi(donus, "hata", "Yayina almak icin dogrulayan zorunlu"),
            status_code=303,
        )
    etkilenen = sorgular.yayin_degistir(slug, durum, dogrulayan_temiz)
    if etkilenen == 0:
        return RedirectResponse(
            _donus_adresi(donus, "hata", f"Degisiklik yapilmadi: {slug}"), status_code=303
        )
    return RedirectResponse(
        _donus_adresi(donus, "mesaj", f"{slug} -> {durum}"), status_code=303
    )


# ── C5: Sesli anlatım yönetimi ────────────────────────────────

_SES_DURUMLARI = ("sesli", "sessiz", "bekliyor", "onaylandi", "reddedildi")
_SES_ETIKETLERI = {
    "sesli": "Sesi olan",
    "sessiz": "Sesi olmayan",
    "bekliyor": "Onay bekleyen",
    "onaylandi": "Onaylı",
    "reddedildi": "Reddedilen",
}


def _ses_adresi(
    durum: str | None = None,
    arama: str | None = None,
    sayfa: int | None = None,
    anahtar: str | None = None,
    deger: str | None = None,
) -> str:
    """Ses panosu adresini parametrelerle kurar."""
    parcalar: list[str] = []
    if durum:
        parcalar.append(f"durum={quote(durum)}")
    if arama:
        parcalar.append(f"arama={quote(arama)}")
    if sayfa and sayfa > 1:
        parcalar.append(f"sayfa={sayfa}")
    if anahtar and deger:
        parcalar.append(f"{anahtar}={quote(deger)}")
    return "/yonetim/ses" + (f"?{'&'.join(parcalar)}" if parcalar else "")


@app.get("/yonetim/ses", response_class=HTMLResponse, tags=["yonetim"])
def yonetim_ses(
    request: Request,
    durum: str | None = Query(default=None),
    arama: str | None = Query(default=None),
    sayfa: int = Query(default=1, ge=1),
    mesaj: str | None = Query(default=None),
    hata: str | None = Query(default=None),
):
    """Sesli anlatım panosu: ses kayıtları, süre ve metin uzunluğu."""
    satirlar, toplam = sorgular.ses_kuyrugu(
        durum=durum if durum in _SES_DURUMLARI else None,
        arama=arama,
        limit=_YONETIM_LIMIT,
        offset=(sayfa - 1) * _YONETIM_LIMIT,
    )
    sayfa_sayisi = max(1, -(-toplam // _YONETIM_LIMIT))
    return _sablonlar.TemplateResponse(
        request,
        "ses_panosu.html",
        {
            "satirlar": satirlar,
            "toplam": toplam,
            "sayfa": sayfa,
            "sayfa_sayisi": sayfa_sayisi,
            "durum": durum if durum in _SES_DURUMLARI else None,
            "arama": arama or "",
            "sayilar": sorgular.ses_sayilari(),
            "durumlar": _SES_DURUMLARI,
            "etiketler": _SES_ETIKETLERI,
            "sayfa_adresi": _ses_adresi,
            "onceki_adres": (
                _ses_adresi(durum=durum, arama=arama, sayfa=sayfa - 1) if sayfa > 1 else None
            ),
            "sonraki_adres": (
                _ses_adresi(durum=durum, arama=arama, sayfa=sayfa + 1)
                if sayfa < sayfa_sayisi
                else None
            ),
            "rozet": "C5 · sesli anlatım",
            "sayac": toplam,
            "mesaj": mesaj,
            "hata": hata,
        },
    )


@app.post("/yonetim/ses/{slug}/sure", tags=["yonetim"])
def yonetim_ses_sure(
    slug: str,
    anlatim_suresi_sn: str = Form(default=""),
    donus: str = Form(default="/yonetim/ses"),
):
    """Anlatım süresini saniye olarak yazar; boş bırakılırsa temizler."""
    ham = anlatim_suresi_sn.strip()
    saniye: int | None = None
    if ham:
        try:
            saniye = int(ham)
        except ValueError:
            return RedirectResponse(
                _donus_adresi(donus, "hata", "Sure tam sayi olmali"), status_code=303
            )
        if not 1 <= saniye <= 3600:
            return RedirectResponse(
                _donus_adresi(donus, "hata", "Sure 1-3600 saniye araliginda olmali"),
                status_code=303,
            )
    etkilenen = sorgular.anlatim_suresi_guncelle(slug, saniye)
    if etkilenen == 0:
        return RedirectResponse(
            _donus_adresi(donus, "hata", f"Nokta bulunamadi: {slug}"), status_code=303
        )
    return RedirectResponse(
        _donus_adresi(donus, "mesaj", f"{slug} suresi guncellendi"), status_code=303
    )


# --- E6: sosyal medya paylaşımı -------------------------------------------------


def _sosyal_kayit(slug: str) -> dict:
    """Noktanın paylaşım için gereken alanları; yoksa 404."""
    kayit = sorgular.detay(slug)
    if kayit is None:
        raise HTTPException(status_code=404, detail=f"nokta bulunamadi: {slug}")
    return kayit


def _paylasim_medyasi(kayit: dict) -> dict | None:
    """Paylaşılacak fotoğraf: önce en eski arşiv (yılıyla), yoksa ilk onaylı fotoğraf.

    Arşiv satırlarının `olusturma_at` değeri aynı olduğu için liste sırası
    belirsizdi; seçim `cekim_at`a göre en eskiden yapılır.
    """
    fotolar = [
        m
        for m in (kayit.get("medya") or [])
        if m.get("tur") == "foto" and m.get("dogrulama") == "onaylandi"
    ]
    arsiv = [m for m in fotolar if m.get("arsiv_turu") == "arsiv"]
    arsiv.sort(key=lambda m: str(m.get("cekim_at") or "9999"))
    return (arsiv or fotolar or [None])[0]


def _paylasim_videosu(slug: str) -> str | None:
    """`db/video_uret.py` çıktısı varsa adresi."""
    ad = f"{_guvenli_ad(slug)}.mp4"
    yol = _yukleme_dizini() / "video" / ad
    return f"/medya-video/{ad}" if yol.is_file() else None


@app.get("/noktalar/{slug}/sosyal", response_model=SosyalPaylasim, tags=["sosyal"])
def nokta_sosyal(slug: str) -> SosyalPaylasim:
    """E6 — paylaşım başlığı, metni, künyesi, kanal bağlantıları."""
    kayit = _sosyal_kayit(slug)
    medya = _paylasim_medyasi(kayit)
    yil = None
    if medya and medya.get("cekim_at"):
        yil = int(str(medya["cekim_at"])[:4])
    arsiv = bool(medya and medya.get("arsiv_turu") == "arsiv")
    adres = f"{ayarlar().web_taban.rstrip('/')}/?nokta={slug}"
    baslik = sosyal.baslik_metni(kayit["ad"], kayit.get("ilce"), yil)
    metin = sosyal.paylasim_metni(kayit["ad"], kayit.get("ilce"), yil, arsiv)
    kunye = sosyal.kunye_metni(
        (medya or {}).get("yukleyen"),
        (medya or {}).get("lisans_metni"),
        (medya or {}).get("lisans_url"),
    )
    gorsel = (medya or {}).get("dosya_yolu")
    video = _paylasim_videosu(slug)
    return SosyalPaylasim(
        slug=slug,
        baslik=baslik,
        metin=metin,
        kunye=kunye,
        gorsel=gorsel,
        video=video,
        baglantilar=sosyal.baglantilar(adres, baslik, metin, gorsel, video),
        onizleme=sosyal.onizleme_etiketi(baslik, metin, gorsel, adres),
    )


# --- E7: paylaşım önizleme sayfası (Open Graph) ---------------------------------


@app.get("/paylas/{slug}", response_class=HTMLResponse, tags=["sosyal"])
def paylas_sayfasi(request: Request, slug: str):
    """E7 — sosyal medyanın önizleme çekebileceği herkese açık sayfa.

    Sayfa tek noktayı gösterir; `og:` etiketleri kartın başlığını, metnini ve
    fotoğrafını taşır. Fotoğraf arşivse yılı yazılır, "karşılaştırma" denmez.
    """
    kayit = _sosyal_kayit(slug)
    medya = _paylasim_medyasi(kayit)
    yil = int(str(medya["cekim_at"])[:4]) if medya and medya.get("cekim_at") else None
    arsiv = bool(medya and medya.get("arsiv_turu") == "arsiv")
    adres = f"{ayarlar().web_taban.rstrip('/')}/?nokta={slug}"
    baslik = sosyal.baslik_metni(kayit["ad"], kayit.get("ilce"), yil)
    metin = sosyal.paylasim_metni(kayit["ad"], kayit.get("ilce"), yil, arsiv)
    kunye = sosyal.kunye_metni(
        (medya or {}).get("yukleyen"),
        (medya or {}).get("lisans_metni"),
        (medya or {}).get("lisans_url"),
    )
    return _sablonlar.TemplateResponse(
        request,
        "paylas.html",
        {
            "nokta": kayit,
            "baslik": baslik,
            "metin": metin,
            "kunye": kunye,
            "gorsel": (medya or {}).get("dosya_yolu"),
            "yil": yil,
            "arsiv": arsiv,
            "adres": adres,
            "onizleme": sosyal.onizleme_etiketi(
                baslik, metin, (medya or {}).get("dosya_yolu"), adres
            ),
            "baglantilar": sosyal.baglantilar(
                adres, baslik, metin, (medya or {}).get("dosya_yolu"),
                _paylasim_videosu(slug),
            ),
        },
    )
