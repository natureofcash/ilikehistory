import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Nokta detayındaki "Çevremde" kartı: noktaya bağlı haber, belgesel,
/// araştırma, etkinlik, arşiv ve podcast kayıtları.
///
/// Kural: yalnız onaydan geçmiş dış içerik gelir. Onaysız satır JSON'a hiç
/// yazılmaz (`db/dis_icerik_json.py`), modelde de `gecerli` kapısı var.
/// Haber ile tarihî anlatım karıştırılmaz: her satır tür rozeti ve yayın
/// tarihi taşır.
class DisIcerikKarti extends StatelessWidget {
  const DisIcerikKarti({super.key, required this.nokta});
  final Nokta nokta;

  @override
  Widget build(BuildContext context) {
    final kayitlar =
        nokta.disIcerik.where((d) => d.gecerli).toList(growable: false);
    if (kayitlar.isEmpty) return const SizedBox.shrink();

    final r = context.r;
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            MvKartBasligi(
              ikon: Icons.newspaper_outlined,
              baslik: 'Çevremde',
              sag: '${kayitlar.length} içerik',
            ),
            const SizedBox(height: 4),
            Text(
              'Bu noktayla ilgili haber, belgesel ve araştırmalar. '
              'Her satır kendi kaynağını ve yayın tarihini taşır.',
              style: TextStyle(fontSize: 12, color: r.soluk),
            ),
            const SizedBox(height: 10),
            for (var i = 0; i < kayitlar.length; i++) ...[
              if (i > 0) const SizedBox(height: 8),
              _Satir(kayit: kayitlar[i]),
            ],
          ],
        ),
      ),
    );
  }
}

class _Satir extends StatelessWidget {
  const _Satir({required this.kayit});
  final DisIcerik kayit;

  Future<void> _ac(BuildContext context) async {
    final adres = Uri.tryParse(kayit.url);
    if (adres == null) return;
    final ok = await launchUrl(adres, mode: LaunchMode.externalApplication);
    if (!ok && context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Bağlantı açılamadı.')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    return InkWell(
      onTap: () => _ac(context),
      borderRadius: BorderRadius.circular(8),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 9),
        decoration: BoxDecoration(
          color: r.kagit,
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: r.cizgi),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                  decoration: BoxDecoration(
                    color: r.yosun,
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    kayit.turEtiketi,
                    style: TextStyle(
                      fontSize: 10,
                      fontWeight: FontWeight.w700,
                      color: r.kagit,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    kayit.kunye,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(fontSize: 11, color: r.soluk),
                  ),
                ),
                Icon(Icons.open_in_new, size: 14, color: r.soluk),
              ],
            ),
            const SizedBox(height: 5),
            Text(
              kayit.baslik,
              style: TextStyle(
                fontSize: 13,
                height: 1.35,
                fontWeight: FontWeight.w600,
                color: r.baslik,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
