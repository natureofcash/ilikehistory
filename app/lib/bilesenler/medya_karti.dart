import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Noktanın fotoğraflarını yatay şeritte gösterir; her fotoğrafın altında
/// lisans künyesi yazar.
///
/// Kural: lisansı okunamayan (`bilinmiyor`) veya adresi olmayan kayıt
/// gösterilmez — künyesiz fotoğraf yayımlanmaz. Künye satırına dokununca
/// kaynak sayfası (Commons) tarayıcıda açılır: lisansın gerektirdiği atıf
/// tek dokunuşla erişilebilir olmalı.
class MedyaKarti extends StatelessWidget {
  const MedyaKarti({super.key, required this.medya});

  final List<Medya> medya;

  List<Medya> get _fotograflar => medya.where((m) => m.fotograf).toList();

  Future<void> _ac(BuildContext context, Medya m) async {
    final adres = m.kaynakUrl ?? m.lisansUrl;
    if (adres == null || adres.isEmpty) return;
    final uri = Uri.tryParse(adres);
    if (uri == null) return;
    final ok = await launchUrl(uri, mode: LaunchMode.externalApplication);
    if (!ok && context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Bağlantı açılamadı')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final foto = _fotograflar;
    if (foto.isEmpty) return const SizedBox.shrink();

    return MvKart(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.photo_library_outlined, color: mvAltin, size: 18),
              const SizedBox(width: 8),
              const Text('Fotoğraflar',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700)),
              const Spacer(),
              Text('${foto.length}',
                  style: const TextStyle(fontSize: 11, color: mvMetinSoluk)),
            ],
          ),
          const SizedBox(height: 10),
          SizedBox(
            height: 148,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              itemCount: foto.length,
              separatorBuilder: (_, __) => const SizedBox(width: 10),
              itemBuilder: (context, i) {
                final m = foto[i];
                final acilir = (m.kaynakUrl ?? m.lisansUrl)?.isNotEmpty == true;
                return SizedBox(
                  width: 168,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      ClipRRect(
                        borderRadius: BorderRadius.circular(8),
                        child: Image.network(
                          m.dosyaYolu,
                          height: 92,
                          width: 168,
                          fit: BoxFit.cover,
                          errorBuilder: (_, __, ___) => Container(
                            height: 92,
                            width: 168,
                            color: mvLacivertAcik,
                            alignment: Alignment.center,
                            child: const Icon(Icons.broken_image_outlined,
                                color: mvMetinSoluk, size: 20),
                          ),
                        ),
                      ),
                      const SizedBox(height: 5),
                      InkWell(
                        onTap: acilir ? () => _ac(context, m) : null,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              m.kunye,
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(
                                  fontSize: 9.5,
                                  height: 1.25,
                                  color: mvMetinSoluk),
                            ),
                            if (acilir)
                              const Padding(
                                padding: EdgeInsets.only(top: 1),
                                child: Text('kaynağı aç ↗',
                                    style: TextStyle(
                                        fontSize: 9,
                                        height: 1.2,
                                        color: mvAltin)),
                              ),
                          ],
                        ),
                      ),
                    ],
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
