import 'dart:typed_data';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';

import '../bilesenler/paylasim_sayfasi.dart';
import '../bilesenler/paylasim_turu.dart';
import '../modeller/nokta.dart';
import '../tema.dart';

/// F3 — kamera üstü tarihî görsel (AR'ın ilk hedefi).
///
/// Kamerayı canlı gösterir, üstüne arşiv fotoğrafını yarı saydam bindirir.
/// Fotoğrafın opaklığı kaydırıcıyla ayarlanır; "bugün" ile "o gün" arasında
/// gözle karşılaştırma yapılır.
///
/// **Doğruluk kuralı (plan satır 187):** iki fotoğraf aynı açıdan
/// çekilmediği için ekran "birebir hizalama" iddiası taşımaz; üst şerit
/// bunu açıkça yazar. Hizalama kullanıcıya bırakılır.
///
/// Kamera yoksa (masaüstü, web, emülatör) ekran bunu yazar ve arşiv
/// fotoğrafını tek başına gösterir; boş bir kamera alanı bırakmaz.
class ArEkrani extends StatefulWidget {
  const ArEkrani({super.key, required this.nokta});

  final Nokta nokta;

  static Future<void> ac(BuildContext context, Nokta nokta) {
    return Navigator.of(context).push(
      MaterialPageRoute<void>(builder: (_) => ArEkrani(nokta: nokta)),
    );
  }

  @override
  State<ArEkrani> createState() => _ArEkraniState();
}

class _ArEkraniState extends State<ArEkrani> {
  CameraController? _kamera;
  String? _hata;
  double _opaklik = 0.45;
  bool _hazir = false;
  bool _cekiliyor = false;

  /// Arşiv fotoğrafı: en eski çekim önce gelir.
  Medya? get _arsiv {
    final liste = widget.nokta.arsivFotograflari;
    return liste.isEmpty ? null : liste.first;
  }

  @override
  void initState() {
    super.initState();
    _kamayiAc();
  }

  Future<void> _kamayiAc() async {
    try {
      final kameralar = await availableCameras();
      if (kameralar.isEmpty) {
        if (mounted) setState(() => _hata = 'Cihazda kamera bulunamadı.');
        return;
      }
      final arka = kameralar.firstWhere(
        (k) => k.lensDirection == CameraLensDirection.back,
        orElse: () => kameralar.first,
      );
      final denetleyici = CameraController(
        arka,
        ResolutionPreset.high,
        enableAudio: false,
      );
      await denetleyici.initialize();
      if (!mounted) {
        await denetleyici.dispose();
        return;
      }
      setState(() {
        _kamera = denetleyici;
        _hazir = true;
      });
    } catch (e) {
      if (mounted) setState(() => _hata = 'Kamera açılamadı: $e');
    }
  }

  @override
  void dispose() {
    _kamera?.dispose();
    super.dispose();
  }

  /// Madde 3 — kareyi çek ve paylaşım sayfasını aç.
  ///
  /// Kamera hazır değilse (masaüstü, web, emülatör) kare alınamaz; paylaşım
  /// sayfası yine açılır, kart yalnız arşiv fotoğrafıyla hazırlanır. Bu
  /// durumda kullanıcıya "kamera karesi alınamadı" yazılır.
  ///
  /// Madde 9: kare, paylaşım sayfasına `arKaresi` olarak geçer; sayfada tür
  /// değiştirilirse aynı kare yeniden kullanılır.
  Future<void> _cek() async {
    if (_cekiliyor) return;
    setState(() => _cekiliyor = true);
    Uint8List? bayt;
    final kamera = _kamera;
    if (kamera != null && kamera.value.isInitialized) {
      try {
        final dosya = await kamera.takePicture();
        bayt = await dosya.readAsBytes();
      } catch (_) {
        // Kare alınamadı: paylaşım arşivle devam eder, akış kesilmez.
        bayt = null;
      }
    }
    if (!mounted) return;
    setState(() => _cekiliyor = false);
    await PaylasimSayfasi.ac(
      context,
      widget.nokta,
      baslangicTuru: PaylasimTuru.ar,
      arKaresi: bayt,
    );
  }

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final arsiv = _arsiv;
    return Scaffold(
      backgroundColor: r.orman,
      appBar: AppBar(title: Text(widget.nokta.ad)),
      body: Column(
        children: [
          Expanded(
            child: Stack(
              fit: StackFit.expand,
              children: [
                _zemin(r),
                if (arsiv != null)
                  Opacity(
                    opacity: _opaklik,
                    child: Image.network(
                      arsiv.dosyaYolu,
                      fit: BoxFit.cover,
                      errorBuilder: (_, __, ___) => const SizedBox.shrink(),
                    ),
                  ),
                Positioned(
                  left: 12,
                  right: 12,
                  top: 12,
                  child: _UyariSeridi(
                    yil: arsiv?.cekimYili,
                    arsivVar: arsiv != null,
                    renk: r,
                  ),
                ),
              ],
            ),
          ),
          _AltPanel(
            opaklik: _opaklik,
            arsivVar: arsiv != null,
            cekiliyor: _cekiliyor,
            onCek: _cek,
            kunye: arsiv == null
                ? null
                : [
                    arsiv.yukleyen,
                    arsiv.lisansMetni,
                  ].whereType<String>().where((s) => s.isNotEmpty).join(' · '),
            onOpaklik: (v) => setState(() => _opaklik = v),
            renk: r,
          ),
        ],
      ),
    );
  }

  Widget _zemin(MvRenkler r) {
    if (_hazir && _kamera != null) {
      return CameraPreview(_kamera!);
    }
    return Container(
      color: r.orman,
      alignment: Alignment.center,
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.videocam_off_outlined, size: 34, color: r.kagitSoluk),
          const SizedBox(height: 10),
          Text(
            _hata ?? 'Kamera hazırlanıyor…',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 12.5, color: r.kagitSoluk, height: 1.5),
          ),
        ],
      ),
    );
  }
}

class _UyariSeridi extends StatelessWidget {
  const _UyariSeridi({
    required this.yil,
    required this.arsivVar,
    required this.renk,
  });

  final int? yil;
  final bool arsivVar;
  final MvRenkler renk;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: renk.orman.withValues(alpha: 0.82),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(
        children: [
          Icon(Icons.layers_outlined, size: 15, color: renk.kagit),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              arsivVar
                  ? '${yil ?? 'Arşiv'} fotoğrafı kameranın üstünde. Aynı açıdan '
                      'çekilmediği için birebir hizalama değildir.'
                  : 'Bu noktada arşiv fotoğrafı yok; kamera tek başına.',
              style: TextStyle(fontSize: 10.5, color: renk.kagit, height: 1.4),
            ),
          ),
        ],
      ),
    );
  }
}

class _AltPanel extends StatelessWidget {
  const _AltPanel({
    required this.opaklik,
    required this.arsivVar,
    required this.kunye,
    required this.onOpaklik,
    required this.renk,
    required this.cekiliyor,
    required this.onCek,
  });

  final double opaklik;
  final bool arsivVar;
  final String? kunye;
  final ValueChanged<double> onOpaklik;
  final MvRenkler renk;
  final bool cekiliyor;
  final VoidCallback onCek;

  @override
  Widget build(BuildContext context) {
    return Container(
      color: renk.yuzey,
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.opacity, size: 16, color: renk.yosun),
              const SizedBox(width: 8),
              Text('Arşiv katmanı',
                  style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w600,
                      color: renk.baslik)),
              const Spacer(),
              Text('${(opaklik * 100).round()}%',
                  style: TextStyle(fontSize: 11, color: renk.soluk)),
            ],
          ),
          Slider(
            value: opaklik,
            onChanged: arsivVar ? onOpaklik : null,
            min: 0,
            max: 1,
            divisions: 20,
          ),
          if (kunye != null && kunye!.isNotEmpty)
            Text('Fotoğraf: $kunye',
                style: TextStyle(fontSize: 10.5, color: renk.soluk)),
          const SizedBox(height: 10),
          SizedBox(
            width: double.infinity,
            child: FilledButton.icon(
              onPressed: cekiliyor ? null : onCek,
              icon: cekiliyor
                  ? const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.camera_alt_outlined, size: 18),
              label: Text(cekiliyor ? 'Kare alınıyor…' : 'Kareyi çek ve paylaş'),
            ),
          ),
        ],
      ),
    );
  }
}
