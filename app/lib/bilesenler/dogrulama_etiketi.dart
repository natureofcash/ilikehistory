import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Belge bölüm 5 — doğrulama etiketi.
///
/// Üç durum, üç renk: doğrulanmış yeşil, inceleniyor sarı, doğrulanmamış
/// kırmızı. Etiket tek başına renkle bırakılmaz: yanında kısa açıklama da
/// yazılır, böylece renk körlüğünde de okunur.
class DogrulamaEtiketi extends StatelessWidget {
  const DogrulamaEtiketi({
    super.key,
    required this.seviye,
    this.aciklamaGoster = true,
  });

  final DogrulamaSeviyesi seviye;

  /// Altındaki tek satırlık açıklama gösterilsin mi.
  final bool aciklamaGoster;

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final (Color zemin, Color yazi, IconData ikon) = switch (seviye) {
      DogrulamaSeviyesi.dogrulanmis => (
          r.yosun,
          mvAcik.kagit,
          Icons.verified_outlined
        ),
      DogrulamaSeviyesi.inceleniyor => (
          r.kehribar,
          r.kehribarUstu,
          Icons.hourglass_empty
        ),
      DogrulamaSeviyesi.dogrulanmamis => (
          r.kiremit,
          mvAcik.kagit,
          Icons.help_outline
        ),
    };

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
          decoration: BoxDecoration(
            color: zemin,
            borderRadius: BorderRadius.circular(20),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(ikon, size: 12, color: yazi),
              const SizedBox(width: 4),
              Text(
                seviye.etiket,
                style: TextStyle(
                  fontSize: 10.5,
                  fontWeight: FontWeight.w700,
                  color: yazi,
                ),
              ),
            ],
          ),
        ),
        if (aciklamaGoster) ...[
          const SizedBox(height: 5),
          Text(
            seviye.aciklama,
            style: TextStyle(fontSize: 10.5, color: r.soluk, height: 1.4),
          ),
        ],
      ],
    );
  }
}
