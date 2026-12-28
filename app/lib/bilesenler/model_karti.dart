import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:model_viewer_plus/model_viewer_plus.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// F5 — 3B model altyapısı.
///
/// `medya.tur = 'ar_model'` satırı olan noktalarda detay ekranında bu kart
/// görünür. Model GLB dosyasıdır; `model_viewer_plus` (Android'de WebView +
/// `<model-viewer>`) ile döndürülerek gösterilir.
///
/// Model yoksa kart hiç çizilmez: boş bir 3B alan göstermek yanıltıcı olur.
class ModelKarti extends StatelessWidget {
  const ModelKarti({super.key, required this.nokta});

  final Nokta nokta;

  /// `ar_model` türündeki ilk onaylı medya satırı.
  Medya? get _model {
    for (final m in nokta.medya) {
      if (m.tur == 'ar_model' && m.dogrulama == 'onaylandi') return m;
    }
    return null;
  }

  /// Varlık yolu: Flutter web derlemesi dosyaları `assets/assets/...` altına
  /// kopyalar, Android'de `assets/...` varlık paketinden okunur.
  String _kaynak(String yol) => kIsWeb ? 'assets/$yol' : yol;

  @override
  Widget build(BuildContext context) {
    final m = _model;
    if (m == null) return const SizedBox.shrink();
    final r = context.r;
    return MvKart(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          MvKartBasligi(
            ikon: Icons.view_in_ar_outlined,
            baslik: '3B model',
            sag: 'GLB',
          ),
          const SizedBox(height: 10),
          ClipRRect(
            borderRadius: BorderRadius.circular(10),
            child: SizedBox(
              height: 220,
              child: ModelViewer(
                src: _kaynak(m.dosyaYolu),
                alt: '${nokta.ad} 3B modeli',
                ar: false,
                autoRotate: true,
                cameraControls: true,
                backgroundColor: r.kagit,
              ),
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'Model dosyası: ${m.dosyaYolu.split('/').last} · ${m.lisansMetni}',
            style: TextStyle(fontSize: 10.5, color: r.soluk),
          ),
          const SizedBox(height: 4),
          Text(
            'Parmakla döndür, iki parmakla yakınlaştır. Model ölçekli değil, '
            'siluet amaçlıdır.',
            style: TextStyle(fontSize: 10.5, color: r.soluk, height: 1.4),
          ),
        ],
      ),
    );
  }
}
