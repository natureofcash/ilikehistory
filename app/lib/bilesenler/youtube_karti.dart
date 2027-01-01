import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:youtube_player_iframe/youtube_player_iframe.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Nokta detayındaki YouTube kartı.
///
/// Yalnız gömme oynatıcı kullanılır; indirme, önbellek veya çevrimdışı paket
/// yoktur (YouTube Developer Policies). Künye her zaman görünür, böylece
/// video yüklenemese de kaynağı okunur.
class YoutubeKarti extends StatefulWidget {
  const YoutubeKarti({super.key, required this.ref, this.kart = true});
  final YoutubeRef ref;

  /// `false` iken kart kabı ve başlık satırı çizilmez; liste kartının içine
  /// gömülürken kullanılır (çift çerçeve olmasın diye).
  final bool kart;

  @override
  State<YoutubeKarti> createState() => _YoutubeKartiState();
}

class _YoutubeKartiState extends State<YoutubeKarti> {
  YoutubePlayerController? _denetleyici;

  @override
  void initState() {
    super.initState();
    if (widget.ref.gecerli) {
      _denetleyici = YoutubePlayerController.fromVideoId(
        videoId: widget.ref.videoId,
        autoPlay: false,
        params: const YoutubePlayerParams(
          showFullscreenButton: true,
          showVideoAnnotations: false,
          strictRelatedVideos: true,
        ),
      );
    }
  }

  @override
  void dispose() {
    _denetleyici?.close();
    super.dispose();
  }

  Future<void> _tarayicidaAc() async {
    final adres = Uri.parse(widget.ref.izlemeAdresi);
    final ok = await launchUrl(adres, mode: LaunchMode.externalApplication);
    if (!ok && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('YouTube bağlantısı açılamadı.')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final r = widget.ref;
    final govde = Padding(
      padding: EdgeInsets.all(widget.kart ? 14 : 0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (widget.kart)
            Row(
              children: [
                Icon(Icons.play_circle_outline,
                    size: 18, color: context.r.yosun),
                const SizedBox(width: 8),
                const Text('Video',
                    style: TextStyle(
                        fontSize: 13, fontWeight: FontWeight.w700)),
                const Spacer(),
                Text('gömülü · YouTube',
                    style: TextStyle(fontSize: 10, color: context.r.soluk)),
              ],
            ),
          if (widget.kart) const SizedBox(height: 10),
            if (_denetleyici != null)
              ClipRRect(
                borderRadius: BorderRadius.circular(10),
                child: AspectRatio(
                  aspectRatio: 16 / 9,
                  child: YoutubePlayer(
                    controller: _denetleyici!,
                    aspectRatio: 16 / 9,
                  ),
                ),
              )
            else
              Container(
                height: 120,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  color: context.r.kagit,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(
                  'Video künyesi eksik, oynatıcı açılmadı.',
                  style: TextStyle(fontSize: 12, color: context.r.soluk),
                ),
              ),
            const SizedBox(height: 10),
            Text(r.baslik,
                style: const TextStyle(
                    fontSize: 13, fontWeight: FontWeight.w600)),
            if (r.kunye.isNotEmpty) ...[
              const SizedBox(height: 3),
              Text(r.kunye,
                  style:
                      TextStyle(fontSize: 11, color: context.r.soluk)),
            ],
            const SizedBox(height: 6),
            Align(
              alignment: Alignment.centerRight,
              child: TextButton.icon(
                onPressed: _tarayicidaAc,
                icon: const Icon(Icons.open_in_new, size: 16),
                label: const Text('YouTube\'da aç'),
              ),
            ),
          ],
        ),
      );

    return widget.kart ? MvKart(child: govde) : govde;
  }
}
