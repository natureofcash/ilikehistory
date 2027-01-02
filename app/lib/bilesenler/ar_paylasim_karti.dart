import 'dart:typed_data';

import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../tema.dart';
import 'paylasim_karti.dart' show kartiPaylas;

/// Madde 3 — AR karesi paylaşım kartı.
///
/// Kullanıcının o an çektiği kare ile arşiv fotoğrafı tek karede durur.
/// Kare 1080×1080 px; Instagram kare gönderisi ve WhatsApp durumu için
/// yeterli.
///
/// **Doğruluk kuralı (plan satır 187):** iki fotoğraf aynı açıdan
/// çekilmediği için kart "karşılaştırma" iddiası taşımaz; alt şerit bunu
/// açıkça yazar. Kullanıcının kendi karesi ile arşiv görseli etiketle
/// ayrılır.
///
/// Kareye **EXIF yazılmaz**: konum sızdırmasın. `toImage` zaten yalnız
/// pikselleri üretir, metaveri taşımaz.
class ArPaylasimKarti extends StatelessWidget {
  const ArPaylasimKarti({
    super.key,
    required this.nokta,
    required this.opaklik,
    this.canli,
    this.anahtar,
  });

  final Nokta nokta;

  /// Kullanıcının o an çektiği kare (JPEG baytları). `null` ise zemin
  /// olarak arşiv fotoğrafı tek başına kullanılır.
  final Uint8List? canli;

  /// Arşiv katmanının opaklığı, 0–1. Ekrandaki kaydırıcının değeri.
  final double opaklik;

  /// Yakalama için `RepaintBoundary` anahtarı.
  final GlobalKey? anahtar;

  static const double boyut = 1080;

  /// En eski arşiv fotoğrafı; yoksa `null`.
  Medya? get arsiv {
    final liste = nokta.arsivFotograflari;
    return liste.isEmpty ? null : liste.first;
  }

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final a = arsiv;
    final yil = a?.cekimYili;
    final canliVar = canli != null;

    return RepaintBoundary(
      key: anahtar,
      child: Container(
        width: boyut,
        height: boyut,
        color: r.kagit,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Üst şerit: marka.
            Container(
              width: boyut,
              padding: const EdgeInsets.fromLTRB(56, 40, 56, 34),
              color: r.orman,
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.end,
                children: [
                  Flexible(
                    child: Text(
                      'I Like History',
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                        fontFamily: mvLogoFont,
                        fontSize: 46,
                        height: 1,
                        color: mvAcik.kagit,
                      ),
                    ),
                  ),
                  const SizedBox(width: 16),
                  Flexible(
                    child: Padding(
                      padding: const EdgeInsets.only(bottom: 4),
                      child: Text(
                        'Geçtiğin her yerin bir hikâyesi var',
                        maxLines: 1,
                        textAlign: TextAlign.right,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          fontFamily: mvGovdeFont,
                          fontSize: 20,
                          color: mvAcik.kagitSoluk,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            // Kare: canlı çekim + arşiv katmanı.
            Expanded(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(56, 40, 56, 0),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(18),
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      _zemin(r, a, canliVar),
                      if (canliVar && a != null)
                        Opacity(
                          opacity: opaklik.clamp(0.0, 1.0),
                          child: _arsivGorseli(a, r),
                        ),
                      if (canliVar)
                        Positioned(
                          right: 20,
                          bottom: 20,
                          child: _Etiket(
                            metin: 'Benim karem',
                            zemin: r.orman,
                            yazi: mvAcik.kagit,
                          ),
                        ),
                      if (a != null)
                        Positioned(
                          left: 20,
                          top: 20,
                          child: _Etiket(
                            metin: yil == null ? 'Arşiv' : 'Arşiv · $yil',
                            zemin: r.kehribar,
                            yazi: r.kehribarUstu,
                          ),
                        ),
                    ],
                  ),
                ),
              ),
            ),
            // Alt blok: yer adı, yıl geçişi, künye, uyarı.
            Padding(
              padding: const EdgeInsets.fromLTRB(56, 30, 56, 44),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    nokta.ad,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontFamily: mvBaslikFont,
                      fontSize: 52,
                      height: 1.1,
                      fontWeight: FontWeight.w700,
                      color: r.baslik,
                    ),
                  ),
                  const SizedBox(height: 10),
                  Text(
                    _altSatir(nokta, a),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontFamily: mvGovdeFont,
                      fontSize: 24,
                      color: r.yosun,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    _kaynakSatiri(a),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontFamily: mvGovdeFont,
                      fontSize: 19,
                      height: 1.35,
                      color: r.soluk,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Birebir hizalama değildir: iki fotoğraf aynı açıdan '
                    'çekilmemiştir.',
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontFamily: mvGovdeFont,
                      fontSize: 17,
                      height: 1.35,
                      color: r.kiremit,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// Alt katman: canlı kare varsa o, yoksa arşiv, o da yoksa yer tutucu.
  Widget _zemin(MvRenkler r, Medya? a, bool canliVar) {
    if (canliVar) {
      return Image.memory(
        canli!,
        fit: BoxFit.cover,
        errorBuilder: (_, __, ___) => Container(color: r.yuzey),
      );
    }
    if (a != null) return _arsivGorseli(a, r);
    return Container(
      color: r.yuzey,
      alignment: Alignment.center,
      child: Icon(Icons.photo_outlined, size: 96, color: r.cizgi),
    );
  }

  Widget _arsivGorseli(Medya a, MvRenkler r) {
    return Image.network(
      a.kucukAdres,
      fit: BoxFit.cover,
      errorBuilder: (_, __, ___) => Container(color: r.yuzey),
    );
  }

  /// "Altındağ · kale · 1893 → bugün" gibi tek satır.
  static String _altSatir(Nokta n, Medya? m) {
    final parcalar = <String>[
      if ((n.ilce ?? '').isNotEmpty) n.ilce!,
      n.kategori,
    ];
    final yil = m?.cekimYili;
    if (yil != null) parcalar.add('$yil → bugün');
    return parcalar.join(' · ');
  }

  /// Lisansın istediği atıf: sanatçı · lisans.
  static String _kaynakSatiri(Medya? m) {
    if (m == null) return 'Arşiv fotoğrafı yok · I Like History';
    final kunye = m.kunye;
    return kunye.isEmpty
        ? 'Arşiv: I Like History'
        : 'Arşiv: $kunye';
  }
}

class _Etiket extends StatelessWidget {
  const _Etiket({required this.metin, required this.zemin, required this.yazi});

  final String metin;
  final Color zemin;
  final Color yazi;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 8),
      decoration: BoxDecoration(
        color: zemin,
        borderRadius: BorderRadius.circular(30),
      ),
      child: Text(
        metin,
        style: TextStyle(
          fontFamily: mvGovdeFont,
          fontSize: 22,
          fontWeight: FontWeight.w700,
          color: yazi,
        ),
      ),
    );
  }
}

/// AR karesini önizler ve paylaşır.
///
/// Kart ekranda gerçekten çizilir (küçültülmüş), `RepaintBoundary` ile
/// 1080×1080 PNG üretilir. Kart görünür olmadan yakalanamaz: `toImage`
/// çizilmiş katman ister.
class ArPaylasimSayfasi extends StatefulWidget {
  const ArPaylasimSayfasi({
    super.key,
    required this.nokta,
    required this.opaklik,
    this.canli,
  });

  final Nokta nokta;
  final double opaklik;
  final Uint8List? canli;

  static Future<void> ac(
    BuildContext context,
    Nokta nokta, {
    double opaklik = 0.45,
    Uint8List? canli,
  }) {
    return Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => ArPaylasimSayfasi(
          nokta: nokta,
          opaklik: opaklik,
          canli: canli,
        ),
      ),
    );
  }

  @override
  State<ArPaylasimSayfasi> createState() => _ArPaylasimSayfasiState();
}

class _ArPaylasimSayfasiState extends State<ArPaylasimSayfasi> {
  final GlobalKey _kartAnahtari = GlobalKey();
  bool _calisiyor = false;
  String? _sonuc;

  Future<void> _paylas() async {
    setState(() {
      _calisiyor = true;
      _sonuc = null;
    });
    final slug = widget.nokta.slug.isEmpty ? widget.nokta.id : widget.nokta.slug;
    final sonuc = await kartiPaylas(
      _kartAnahtari,
      dosyaAdi: 'ilikehistory-$slug-ar.png',
      baslik: widget.nokta.ad,
      metin: '${widget.nokta.ad} · I Like History',
    );
    if (!mounted) return;
    setState(() {
      _calisiyor = false;
      _sonuc = switch (sonuc) {
        'paylasildi' => 'Paylaşım sayfası açıldı.',
        'indirildi' => 'Kart PNG olarak indirildi.',
        'hazir-degil' => 'Kart henüz çizilmedi; bir saniye sonra tekrar dene.',
        'uretim-basarisiz' => 'Kart üretilemedi.',
        'paylasilamaz' => 'Bu platformda paylaşım yolu yok; kart hazır ama '
            'dışa aktarılamıyor.',
        _ => 'Paylaşım tamamlanmadı: $sonuc',
      };
    });
  }

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    return Scaffold(
      backgroundColor: r.kagit,
      appBar: AppBar(title: const Text('AR karesi')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
        children: [
          Center(
            child: SizedBox(
              width: 320,
              height: 320,
              child: FittedBox(
                child: ArPaylasimKarti(
                  anahtar: _kartAnahtari,
                  nokta: widget.nokta,
                  opaklik: widget.opaklik,
                  canli: widget.canli,
                ),
              ),
            ),
          ),
          const SizedBox(height: 16),
          Text(
            widget.canli == null
                ? 'Kamera karesi alınamadı; kart yalnız arşiv fotoğrafıyla '
                    'hazırlandı.'
                : 'Kendi karen ile arşiv fotoğrafı tek karede. Kareye konum '
                    'bilgisi (EXIF) yazılmaz.',
            style: TextStyle(fontSize: 11.5, color: r.soluk, height: 1.45),
          ),
          const SizedBox(height: 14),
          FilledButton.icon(
            onPressed: _calisiyor ? null : _paylas,
            icon: _calisiyor
                ? const SizedBox(
                    width: 16,
                    height: 16,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Icon(Icons.ios_share, size: 18),
            label: Text(_calisiyor ? 'Hazırlanıyor…' : 'Paylaş'),
          ),
          if (_sonuc != null) ...[
            const SizedBox(height: 10),
            Text(_sonuc!, style: TextStyle(fontSize: 11.5, color: r.yosun)),
          ],
        ],
      ),
    );
  }
}
