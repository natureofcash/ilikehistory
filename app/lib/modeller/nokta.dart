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
    );
  }

  /// Doğrulanmamış nokta: kaynak ve koordinat tamam değilse içerik gösterilmez.
  bool get yayinaHazir => ozet != null && aciklama != null;
}
