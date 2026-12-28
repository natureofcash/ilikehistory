import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_compass/flutter_compass.dart';

import '../modeller/nokta.dart';
import '../servisler/yon.dart';
import '../tema.dart';

/// F1/F2 — pusula kartı: baktığın yönü ve o yöndeki noktaları gösterir.
///
/// Sensör yoksa (masaüstü, emülatör, web) kart bunu yazar ve yön göstermez;
/// uydurma bir açıyla "12 yönünde" demez.
class PusulaKarti extends StatefulWidget {
  const PusulaKarti({
    super.key,
    required this.noktalar,
    required this.enlem,
    required this.boylam,
    this.menzilM = 3000,
    this.gorusAcisi = 60,
    this.baslik = 'Pusula',
    this.sabitYon,
    this.onNokta,
  });

  final List<Nokta> noktalar;
  final double enlem;
  final double boylam;
  final double menzilM;
  final double gorusAcisi;
  final String baslik;

  /// Test ve ekran görüntüsü için sabit yön; null ise sensör dinlenir.
  final double? sabitYon;

  /// Bir noktaya dokunulunca çağrılır.
  final void Function(Nokta nokta)? onNokta;

  @override
  State<PusulaKarti> createState() => _PusulaKartiState();
}

class _PusulaKartiState extends State<PusulaKarti> {
  double? _yon;
  bool _izinYok = false;
  bool _dinliyor = false;

  @override
  void initState() {
    super.initState();
    if (widget.sabitYon != null) {
      _yon = widget.sabitYon;
    } else {
      _dinle();
    }
  }

  void _dinle() {
    if (_dinliyor) return;
    _dinliyor = true;
    FlutterCompass.events?.listen(
      (e) {
        final ham = e.heading;
        if (ham == null || !mounted) return;
        setState(() {
          _yon = gercekYon(ham, 0);
          _izinYok = false;
        });
      },
      onError: (_) {
        if (!mounted) return;
        setState(() => _izinYok = true);
      },
      cancelOnError: false,
    );
  }

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final yon = _yon;
    if (yon == null) {
      return MvKart(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            MvKartBasligi(ikon: Icons.explore_outlined, baslik: widget.baslik),
            const SizedBox(height: 6),
            Text(
              _izinYok
                  ? 'Pusula sensörü okunamadı. Cihazda manyetik sensör yoksa '
                      'ya da izin verilmediyse yön gösterilemez.'
                  : 'Pusula sensörü bekleniyor…',
              style: TextStyle(fontSize: 12, color: r.soluk, height: 1.45),
            ),
          ],
        ),
      );
    }

    final yakinlar = baktiginYonde(
      widget.enlem,
      widget.boylam,
      yon,
      widget.noktalar,
      gorusAcisi: widget.gorusAcisi,
      menzilM: widget.menzilM,
      limit: 6,
    );

    return MvKart(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          MvKartBasligi(
            ikon: Icons.explore_outlined,
            baslik: widget.baslik,
            sag: '${yon.round()}°',
          ),
          const SizedBox(height: 10),
          Row(
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              _Kadran(yon: yon, renk: r),
              const SizedBox(width: 14),
              Expanded(
                child: yakinlar.isEmpty
                    ? Text(
                        'Bu yönde ${widget.menzilM.round()} m içinde nokta yok. '
                        'Telefonu çevir.',
                        style: TextStyle(
                            fontSize: 12, color: r.soluk, height: 1.45),
                      )
                    : Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          for (final s in yakinlar)
                            _YonSatiri(
                              nokta: s.nokta,
                              fark: s.fark,
                              mesafe: s.mesafe,
                              onTap: widget.onNokta,
                            ),
                        ],
                      ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            'Görüş açısı ${widget.gorusAcisi.round()}°, menzil '
            '${(widget.menzilM / 1000).toStringAsFixed(0)} km. '
            'Yön manyetik pusuladan okunur.',
            style: TextStyle(fontSize: 10.5, color: r.soluk, height: 1.4),
          ),
        ],
      ),
    );
  }
}

/// Saat kadranı: 12 tepede, hedef yönünde kehribar iğne.
class _Kadran extends StatelessWidget {
  const _Kadran({required this.yon, required this.renk});

  final double yon;
  final MvRenkler renk;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 92,
      height: 92,
      child: CustomPaint(
        painter: _KadranCizici(yon: yon, renk: renk),
      ),
    );
  }
}

class _KadranCizici extends CustomPainter {
  _KadranCizici({required this.yon, required this.renk});

  final double yon;
  final MvRenkler renk;

  @override
  void paint(Canvas canvas, Size size) {
    final merkez = Offset(size.width / 2, size.height / 2);
    final yaricap = size.width / 2 - 2;

    canvas.drawCircle(
      merkez,
      yaricap,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2
        ..color = renk.cizgi,
    );

    // 12 çentik: her 30°'de bir kısa çizgi.
    final cizgi = Paint()
      ..strokeWidth = 1.2
      ..color = renk.cizgi;
    for (var i = 0; i < 12; i++) {
      final a = i * 30 * math.pi / 180;
      final ic = merkez + Offset(math.sin(a), -math.cos(a)) * (yaricap - 4);
      final dis = merkez + Offset(math.sin(a), -math.cos(a)) * yaricap;
      canvas.drawLine(ic, dis, cizgi);
    }

    // İğne: baktığın yön.
    final a = yon * math.pi / 180;
    final uc = merkez + Offset(math.sin(a), -math.cos(a)) * (yaricap - 10);
    canvas.drawLine(
      merkez,
      uc,
      Paint()
        ..strokeWidth = 2.4
        ..strokeCap = StrokeCap.round
        ..color = renk.kehribar,
    );
    canvas.drawCircle(merkez, 3, Paint()..color = renk.orman);

    // "K" harfi kuzeyde.
    final tp = TextPainter(
      text: TextSpan(
        text: 'K',
        style: TextStyle(
            fontSize: 10, fontWeight: FontWeight.w700, color: renk.soluk),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    tp.paint(canvas, merkez + Offset(-tp.width / 2, -yaricap + 2));
  }

  @override
  bool shouldRepaint(_KadranCizici eski) =>
      eski.yon != yon || eski.renk != renk;
}

class _YonSatiri extends StatelessWidget {
  const _YonSatiri({
    required this.nokta,
    required this.fark,
    required this.mesafe,
    this.onTap,
  });

  final Nokta nokta;
  final double fark;
  final double mesafe;
  final void Function(Nokta)? onTap;

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    return InkWell(
      onTap: onTap == null ? null : () => onTap!(nokta),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: Row(
          children: [
            Container(
              width: 22,
              height: 22,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: r.kehribar.withValues(alpha: 0.18),
                borderRadius: BorderRadius.circular(6),
              ),
              child: Text(
                saatYonu(fark),
                style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    color: r.murekkep),
              ),
            ),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                nokta.ad,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 12.5, color: r.murekkep),
              ),
            ),
            const SizedBox(width: 6),
            Text(
              mesafe < 1000
                  ? '${mesafe.round()} m'
                  : '${(mesafe / 1000).toStringAsFixed(1)} km',
              style: TextStyle(fontSize: 11, color: r.soluk),
            ),
          ],
        ),
      ),
    );
  }
}
