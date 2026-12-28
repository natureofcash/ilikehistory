import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';

import '../modeller/nokta.dart';
import '../tema.dart';
import 'paylasim_platform_yok.dart'
    if (dart.library.js_interop) 'paylasim_platform_web.dart' as platform;

/// E4 — Paylaşım şablonu.
///
/// Plan belgesi (satır 183): "Tarih, yer adı, kaynak ve I Like History markası
/// bulunan paylaşım şablonları." Kart 1080×1080 px üretilir; Instagram kare
/// gönderisi ve WhatsApp durumu için yeterli.
///
/// Doğruluk kuralı (plan satır 187): aynı açıdan çekilmemiş eski ve yeni
/// fotoğraf gerçek zaman karşılaştırması gibi sunulmaz. Bu yüzden kartta
/// "karşılaştırma" değil, seçilen tek fotoğraf ve **kendi** çekim yılı yazar;
/// arşiv fotoğrafıysa künyesinde "arşiv" ibaresi durur.
class PaylasimKarti extends StatelessWidget {
  const PaylasimKarti({
    super.key,
    required this.nokta,
    required this.medya,
    this.anahtar,
  });

  final Nokta nokta;

  /// Kartta gösterilecek fotoğraf; `null` ise fotoğrafsız şablon çizilir.
  final Medya? medya;

  /// Yakalama için `RepaintBoundary` anahtarı.
  final GlobalKey? anahtar;

  static const double boyut = 1080;

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final m = medya;
    final yil = m?.cekimYili;
    final arsiv = m?.arsiv ?? false;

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
            // Fotoğraf.
            Expanded(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(56, 40, 56, 0),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(18),
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      if (m != null)
                        Image.network(
                          m.kucukAdres,
                          fit: BoxFit.cover,
                          errorBuilder: (_, __, ___) =>
                              Container(color: r.yuzey),
                        )
                      else
                        Container(
                          color: r.yuzey,
                          alignment: Alignment.center,
                          child: Icon(Icons.photo_outlined,
                              size: 96, color: r.cizgi),
                        ),
                      if (arsiv)
                        Positioned(
                          left: 20,
                          top: 20,
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                                horizontal: 18, vertical: 8),
                            decoration: BoxDecoration(
                              color: r.kehribar,
                              borderRadius: BorderRadius.circular(30),
                            ),
                            child: Text(
                              yil == null ? 'Arşiv' : 'Arşiv · $yil',
                              style: TextStyle(
                                fontFamily: mvGovdeFont,
                                fontSize: 22,
                                fontWeight: FontWeight.w700,
                                color: r.kehribarUstu,
                              ),
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
              ),
            ),
            // Alt blok: yer adı, tarih, kaynak.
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
                    _altSatir(nokta, m),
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
                    _kaynakSatiri(m),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontFamily: mvGovdeFont,
                      fontSize: 19,
                      height: 1.35,
                      color: r.soluk,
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

  /// "Altındağ · kale · 1893" gibi tek satır; boş alanlar atlanır.
  static String _altSatir(Nokta n, Medya? m) {
    final parcalar = <String>[
      if ((n.ilce ?? '').isNotEmpty) n.ilce!,
      n.kategori,
      if (m?.cekimYili != null) '${m!.cekimYili}',
    ];
    return parcalar.join(' · ');
  }

  /// Lisansın istediği atıf: sanatçı · lisans. Yoksa "kaynak belirtilmemiş".
  static String _kaynakSatiri(Medya? m) {
    if (m == null) return 'Fotoğraf: yok · I Like History';
    final kunye = m.kunye;
    return kunye.isEmpty ? 'Kaynak: I Like History' : 'Fotoğraf: $kunye';
  }
}

/// Kartı PNG'ye çevirir ve paylaşır.
///
/// Web'de Web Share API varsa dosya olarak paylaşılır; yoksa indirilir.
/// Diğer platformlarda indirme yolu yok: çağıran taraf `paylasilamaz`
/// sonucunu görür ve kullanıcıya yazar.
Future<String> kartiPaylas(
  GlobalKey anahtar, {
  required String dosyaAdi,
  required String baslik,
  required String metin,
}) async {
  final nesne = anahtar.currentContext?.findRenderObject();
  if (nesne is! RenderRepaintBoundary) return 'hazir-degil';
  final goruntu = await nesne.toImage(pixelRatio: 1);
  final veri = await goruntu.toByteData(format: ui.ImageByteFormat.png);
  if (veri == null) return 'uretim-basarisiz';
  final bayt = Uint8List.view(veri.buffer);
  return platform.paylasBayt(bayt, dosyaAdi, baslik, metin);
}
