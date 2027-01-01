import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Noktanın tüm doğrulanmış videoları: ilki gömülü oynatıcıyla, kalanı
/// liste olarak.
///
/// Kural: yalnız gömme. İndirme, önbellek veya çevrimdışı paket yok
/// (YouTube Developer Policies). Künye (kanal · dönem) her satırda görünür,
/// böylece video yüklenemese de kaynak okunur.
class YoutubeListesiKarti extends StatelessWidget {
  const YoutubeListesiKarti({
    super.key,
    required this.videolar,
    required this.gomulu,
  });

  /// Tüm doğrulanmış videolar; boşsa kart çizilmez.
  final List<YoutubeRef> videolar;

  /// İlk videoyu gömülü oynatıcıyla gösteren widget (F: `YoutubeKarti`).
  final Widget gomulu;

  @override
  Widget build(BuildContext context) {
    final gecerli = videolar.where((v) => v.gecerli).toList(growable: false);
    if (gecerli.isEmpty) return const SizedBox.shrink();

    final r = context.r;
    final kalan = gecerli.skip(1).toList(growable: false);

    return MvKart(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            MvKartBasligi(
              ikon: Icons.ondemand_video_outlined,
              baslik: 'Videolar',
              sag: '${gecerli.length} video',
            ),
            const SizedBox(height: 10),
            gomulu,
            if (kalan.isNotEmpty) ...[
              const SizedBox(height: 10),
              for (var i = 0; i < kalan.length; i++) ...[
                if (i > 0) const SizedBox(height: 6),
                _VideoSatiri(video: kalan[i]),
              ],
            ],
          ],
        ),
      ),
    );
  }
}

class _VideoSatiri extends StatelessWidget {
  const _VideoSatiri({required this.video});
  final YoutubeRef video;

  Future<void> _ac(BuildContext context) async {
    final adres = Uri.tryParse(video.izlemeAdresi);
    if (adres == null) return;
    final ok = await launchUrl(adres, mode: LaunchMode.externalApplication);
    if (!ok && context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('YouTube bağlantısı açılamadı.')),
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
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
        decoration: BoxDecoration(
          color: r.kagit,
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: r.cizgi),
        ),
        child: Row(
          children: [
            Icon(Icons.play_circle_outline, size: 18, color: r.yosun),
            const SizedBox(width: 8),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    video.baslik,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      fontSize: 12.5,
                      height: 1.3,
                      fontWeight: FontWeight.w600,
                      color: r.baslik,
                    ),
                  ),
                  if (video.kunye.isNotEmpty) ...[
                    const SizedBox(height: 2),
                    Text(
                      video.kunye,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(fontSize: 11, color: r.soluk),
                    ),
                  ],
                ],
              ),
            ),
            Icon(Icons.open_in_new, size: 14, color: r.soluk),
          ],
        ),
      ),
    );
  }
}
