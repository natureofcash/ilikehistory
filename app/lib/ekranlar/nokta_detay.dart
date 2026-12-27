import 'package:flutter/material.dart';

import '../bilesenler/youtube_karti.dart';
import '../modeller/nokta.dart';
import '../tema.dart';

/// Nokta detay ekranı. İçerik doğrulanmadıysa bunu açıkça yazar; uydurma
/// tarihî metin göstermez.
class NoktaDetay extends StatelessWidget {
  const NoktaDetay({super.key, required this.nokta});
  final Nokta nokta;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(nokta.ad, maxLines: 1)),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
        children: [
          MvKart(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(
                          color: mvAltin.withOpacity(0.16),
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: Text(nokta.donem ?? 'Dönem belirtilmemiş',
                            style: const TextStyle(
                                fontSize: 11,
                                color: mvAltin,
                                fontWeight: FontWeight.w600)),
                      ),
                      const Spacer(),
                      Text(nokta.kategori,
                          style: const TextStyle(
                              fontSize: 11, color: mvMetinSoluk)),
                    ],
                  ),
                  const SizedBox(height: 14),
                  if (nokta.yayinaHazir) ...[
                    Text(nokta.ozet!,
                        style: const TextStyle(
                            fontSize: 15, fontWeight: FontWeight.w600)),
                    const SizedBox(height: 10),
                    Text(nokta.aciklama!,
                        style: const TextStyle(fontSize: 13, height: 1.5)),
                  ] else
                    const _Dogrulanmadi(),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          MvKart(
            child: ListTile(
              leading: const Icon(Icons.my_location),
              title: const Text('Konum'),
              subtitle: Text(
                '${nokta.enlem.toStringAsFixed(5)}, ${nokta.boylam.toStringAsFixed(5)}'
                '\nYürüyüş yarıçapı ${nokta.yuruyusYariCapiM} m · '
                'Araç ${nokta.aracYariCapiM} m',
                style: const TextStyle(fontSize: 12),
              ),
            ),
          ),
          const SizedBox(height: 12),
          if (nokta.youtubeRef != null) ...[
            YoutubeKarti(ref: nokta.youtubeRef!),
            const SizedBox(height: 12),
          ],
          MvKart(
            child: ListTile(
              leading: const Icon(Icons.volume_up_outlined),
              title: const Text('Sesli anlatım'),
              subtitle: const Text(
                'Pilot yalnız Türkçe ve standart anlatım (2–3 dk). '
                'Ses dosyası içerik doğrulandıktan sonra eklenir.',
                style: TextStyle(fontSize: 12),
              ),
              enabled: false,
            ),
          ),
        ],
      ),
    );
  }
}

class _Dogrulanmadi extends StatelessWidget {
  const _Dogrulanmadi();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFF3A2E1A),
        borderRadius: BorderRadius.circular(10),
      ),
      child: const Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.verified_outlined, color: mvAltin, size: 20),
          SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Kaynak doğrulanmalı',
                    style: TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                        color: mvAltin)),
                SizedBox(height: 4),
                Text(
                  'Bu noktanın anlatımı henüz iki bağımsız kaynakla '
                  'doğrulanmadı. Doğrulanmadan tarihî metin yayımlanmaz.',
                  style: TextStyle(fontSize: 12, color: mvMetin),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
