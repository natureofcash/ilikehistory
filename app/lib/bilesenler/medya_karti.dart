import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Noktanın fotoğraflarını yatay şeritte gösterir; her fotoğrafın altında
/// lisans künyesi yazar.
///
/// Kural: lisansı okunamayan (`bilinmiyor`) veya adresi olmayan kayıt
/// gösterilmez — künyesiz fotoğraf yayımlanmaz.
class MedyaKarti extends StatelessWidget {
  const MedyaKarti({super.key, required this.medya});

  final List<Medya> medya;

  List<Medya> get _fotograflar => medya.where((m) => m.fotograf).toList();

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
            height: 132,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              itemCount: foto.length,
              separatorBuilder: (_, __) => const SizedBox(width: 10),
              itemBuilder: (context, i) {
                final m = foto[i];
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
                      Text(
                        m.kunye,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                            fontSize: 9.5, height: 1.25, color: mvMetinSoluk),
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
