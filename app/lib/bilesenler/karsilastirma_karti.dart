import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// E3 — Geçmiş–bugün karşılaştırması.
///
/// Aynı noktanın arşiv fotoğrafı ile güncel fotoğrafı üst üste durur; alttaki
/// kaydırıcı ikisinin arasını açar. İki fotoğrafın en-boy oranı aynı olmadığı
/// için `BoxFit.cover` kullanılır: kırpma olur, ama karşılaştırma için
/// hizalama bozulmaz.
///
/// Arşiv fotoğrafı ya da güncel fotoğraf yoksa kart çizilmez; `Nokta.
/// karsilastirilabilir` bunu söyler.
class KarsilastirmaKarti extends StatefulWidget {
  const KarsilastirmaKarti({super.key, required this.nokta});

  final Nokta nokta;

  @override
  State<KarsilastirmaKarti> createState() => _KarsilastirmaKartiState();
}

class _KarsilastirmaKartiState extends State<KarsilastirmaKarti> {
  /// 0.0 = tamamen arşiv, 1.0 = tamamen bugün.
  double _oran = 0.5;

  /// Seçili arşiv fotoğrafı; birden fazla varsa aralarında geçilir.
  int _arsivSira = 0;

  @override
  Widget build(BuildContext context) {
    final arsivler = widget.nokta.arsivFotograflari;
    final gunceller = widget.nokta.guncelFotograflar;
    if (arsivler.isEmpty || gunceller.isEmpty) {
      return const SizedBox.shrink();
    }
    final arsiv = arsivler[_arsivSira.clamp(0, arsivler.length - 1)];
    final guncel = gunceller.first;
    final yil = arsiv.cekimYili;

    return MvKart(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(14, 12, 14, 0),
            child: MvKartBasligi(
              ikon: Icons.compare_outlined,
              baslik: 'Geçmiş ve bugün',
              sag: yil == null ? null : '$yil → bugün',
            ),
          ),
          const SizedBox(height: 10),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 14),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(10),
              child: AspectRatio(
                aspectRatio: 4 / 3,
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    // Altta güncel fotoğraf; üstteki arşiv soldan sağa açılır.
                    _foto(guncel, context),
                    ClipRect(
                      clipper: _SoldanKirp(_oran),
                      child: _foto(arsiv, context),
                    ),
                    // Ayırıcı çizgi ve tutamak.
                    Positioned(
                      left: 0,
                      right: 0,
                      top: 0,
                      bottom: 0,
                      child: FractionallySizedBox(
                        alignment: Alignment.centerLeft,
                        widthFactor: _oran.clamp(0.0, 1.0),
                        child: Align(
                          alignment: Alignment.centerRight,
                          child: Container(
                            width: 2,
                            color: context.r.kehribar,
                          ),
                        ),
                      ),
                    ),
                    Positioned(
                      top: 8,
                      left: 8,
                      child: _Etiket(
                        metin: yil == null ? 'Geçmiş' : '$yil',
                        zemin: context.r.kehribar,
                        yazi: context.r.kehribarUstu,
                      ),
                    ),
                    Positioned(
                      top: 8,
                      right: 8,
                      child: _Etiket(
                        metin: 'Bugün',
                        zemin: context.r.orman,
                        yazi: mvAcik.kagit,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(6, 4, 6, 0),
            child: Slider(
              value: _oran,
              onChanged: (d) => setState(() => _oran = d),
              semanticFormatterCallback: (d) =>
                  d < 0.5 ? 'Geçmiş ağırlıklı' : 'Bugün ağırlıklı',
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(14, 0, 14, 12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Kaydırıcıyı sola çekince geçmiş, sağa çekince bugün görünür.',
                  style: TextStyle(fontSize: 11, color: context.r.soluk),
                ),
                const SizedBox(height: 6),
                Text('Geçmiş: ${arsiv.kunye}',
                    style: TextStyle(fontSize: 10.5, color: context.r.soluk)),
                const SizedBox(height: 2),
                Text('Bugün: ${guncel.kunye}',
                    style: TextStyle(fontSize: 10.5, color: context.r.soluk)),
                if (arsivler.length > 1) ...[
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 6,
                    children: [
                      for (var i = 0; i < arsivler.length; i++)
                        ChoiceChip(
                          label: Text(
                            arsivler[i].cekimYili?.toString() ?? 'Arşiv',
                            style: const TextStyle(fontSize: 11),
                          ),
                          selected: i == _arsivSira,
                          onSelected: (_) => setState(() => _arsivSira = i),
                        ),
                    ],
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _foto(Medya medya, BuildContext context) {
    return Image.network(
      medya.kucukAdres,
      fit: BoxFit.cover,
      // Görsel yüklenemezse kart boş kalmasın: nedeni yazılır.
      errorBuilder: (_, __, ___) => Container(
        color: context.r.kagit,
        alignment: Alignment.center,
        child: Text('Fotoğraf yüklenemedi',
            style: TextStyle(fontSize: 11, color: context.r.soluk)),
      ),
      loadingBuilder: (_, child, ilerleme) => ilerleme == null
          ? child
          : Container(color: context.r.kagit),
    );
  }
}

/// Soldan `oran` kadarını gösteren kırpıcı.
class _SoldanKirp extends CustomClipper<Rect> {
  const _SoldanKirp(this.oran);
  final double oran;

  @override
  Rect getClip(Size size) =>
      Rect.fromLTWH(0, 0, size.width * oran.clamp(0.0, 1.0), size.height);

  @override
  bool shouldReclip(_SoldanKirp oldClipper) => oldClipper.oran != oran;
}

class _Etiket extends StatelessWidget {
  const _Etiket({required this.metin, required this.zemin, required this.yazi});
  final String metin;
  final Color zemin;
  final Color yazi;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
      decoration: BoxDecoration(
        color: zemin,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Text(
        metin,
        style: TextStyle(
            fontSize: 10.5, fontWeight: FontWeight.w700, color: yazi),
      ),
    );
  }
}
