/// Tarihî nokta modeli. Sunucudan gelen JSON ile birebir eşleşir.
///
/// Alan adları `docs/veri-modeli.md` şemasındaki `nokta` + `icerik` tablolarıyla
/// aynıdır; uygulama yeniden adlandırma yapmaz.
class Nokta {
  final String id;
  final String ad;
  final double enlem;
  final double boylam;
  final String kategori;
  final String? donem;
  final String sehir;
  final int yuruyusYariCapiM;
  final int aracYariCapiM;
  final String? ozet;
  final String? aciklama;

  /// `docs/veri-modeli.md` ile aynı: taslak | dogrulama | yayinda | arsiv
  final String yayinDurumu;
  final List<String> onemliOlaylar;
  final List<Kaynak> kaynaklar;

  const Nokta({
    required this.id,
    required this.ad,
    required this.enlem,
    required this.boylam,
    required this.kategori,
    required this.sehir,
    this.donem,
    this.yuruyusYariCapiM = 150,
    this.aracYariCapiM = 500,
    this.ozet,
    this.aciklama,
    this.yayinDurumu = 'taslak',
    this.onemliOlaylar = const [],
    this.kaynaklar = const [],
  });

  factory Nokta.fromJson(Map<String, dynamic> j) {
    return Nokta(
      id: j['id'] as String,
      ad: j['ad'] as String,
      enlem: (j['enlem'] as num).toDouble(),
      boylam: (j['boylam'] as num).toDouble(),
      kategori: (j['kategori'] as String?) ?? 'diger',
      donem: j['donem'] as String?,
      sehir: (j['sehir'] as String?) ?? 'Ankara',
      yuruyusYariCapiM: (j['etkilesim_yari_capi_m'] as num?)?.toInt() ?? 150,
      aracYariCapiM: (j['arac_yari_capi_m'] as num?)?.toInt() ?? 500,
      ozet: j['ozet'] as String?,
      aciklama: j['aciklama'] as String?,
      yayinDurumu: (j['yayin_durumu'] as String?) ?? 'taslak',
      onemliOlaylar: (j['onemli_olaylar'] as List?)
              ?.map((e) => e.toString())
              .toList() ??
          const [],
      kaynaklar: (j['kaynaklar'] as List?)
              ?.whereType<Map>()
              .map((e) => Kaynak.fromJson(Map<String, dynamic>.from(e)))
              .toList() ??
          const [],
    );
  }

  /// İçerik yayına çıkabilir mi: durum `yayinda` VE metin dolu olmalı.
  bool get yayinaHazir =>
      yayinDurumu == 'yayinda' && ozet != null && aciklama != null;

  /// Metin var ama uzman onayı yok: gösterilir, "onay bekliyor" rozetiyle.
  bool get onayBekliyor =>
      yayinDurumu == 'dogrulama' && ozet != null && aciklama != null;

  /// Hiç içerik yok: yalnız "kaynak doğrulanmalı" kutusu çıkar.
  bool get icerikYok => !yayinaHazir && !onayBekliyor;
}

/// İçerik kaynağı. `docs/veri-modeli.md` `kaynak` tablosuyla aynı alanlar.
class Kaynak {
  final String tur;
  final String kurum;
  final String baslik;
  final int? yil;
  final String? url;

  const Kaynak({
    required this.tur,
    required this.kurum,
    required this.baslik,
    this.yil,
    this.url,
  });

  factory Kaynak.fromJson(Map<String, dynamic> j) => Kaynak(
        tur: (j['tur'] as String?) ?? 'website',
        kurum: (j['kurum'] as String?) ?? '',
        baslik: (j['baslik'] as String?) ?? '',
        yil: (j['yil'] as num?)?.toInt(),
        url: j['url'] as String?,
      );
}
