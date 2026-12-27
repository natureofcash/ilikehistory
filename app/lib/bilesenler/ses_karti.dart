import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Sesli anlatım oynatıcısı.
///
/// Pilot kuralı (docs/anlatim-uretim-plani.md §4): ses dosyası gelene kadar
/// oynatıcı kapalı görünür ve neden kapalı olduğunu yazar. Ses adresi
/// (`medya.tur = 'ses'`) eklendiğinde aynı kart oynatılabilir hâle gelir.
class SesKarti extends StatefulWidget {
  const SesKarti({super.key, required this.nokta});
  final Nokta nokta;

  @override
  State<SesKarti> createState() => _SesKartiState();
}

class _SesKartiState extends State<SesKarti> {
  final _oynatici = AudioPlayer();
  bool _hazir = false;
  bool _yukleniyor = false;
  String? _hata;

  /// Ses dosyası adresi: onaylanmış ilk `ses` kaydı; yoksa null.
  String? get _adres => widget.nokta.sesliAnlatim?.dosyaYolu;

  /// Onay bekleyen ya da reddedilen ses var mı — kartın neden kapalı olduğunu
  /// yazmak için.
  Medya? get _bekleyenSes {
    for (final m in widget.nokta.medya) {
      if (m.tur == 'ses' && m.dosyaYolu.isNotEmpty && !m.oynatilabilirSes) return m;
    }
    return null;
  }

  @override
  void dispose() {
    _oynatici.dispose();
    super.dispose();
  }

  Future<void> _acKapat() async {
    final adres = _adres;
    if (adres == null) return;
    setState(() {
      _yukleniyor = true;
      _hata = null;
    });
    try {
      if (_oynatici.playing) {
        await _oynatici.pause();
      } else {
        if (!_hazir) {
          await _oynatici.setUrl(adres);
          _hazir = true;
        }
        await _oynatici.play();
      }
    } catch (e) {
      _hata = 'Ses açılamadı: $e';
    }
    if (mounted) setState(() => _yukleniyor = false);
  }

  @override
  Widget build(BuildContext context) {
    final varMi = _adres != null;
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(varMi ? Icons.headphones : Icons.volume_up_outlined,
                    size: 20, color: varMi ? mvAltin : mvMetinSoluk),
                const SizedBox(width: 8),
                const Expanded(
                  child: Text('Sesli anlatım',
                      style: TextStyle(fontWeight: FontWeight.w600)),
                ),
                if (varMi)
                  IconButton(
                    onPressed: _yukleniyor ? null : _acKapat,
                    icon: Icon(
                      _oynatici.playing
                          ? Icons.pause_circle_filled
                          : Icons.play_circle_fill,
                      size: 34,
                      color: mvAltin,
                    ),
                    tooltip: _oynatici.playing ? 'Duraklat' : 'Dinle',
                  ),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              varMi
                  ? 'Tek kaynak metinden üretilmiş ses. Okuma hızı pilotta 1,0×.'
                  : (_bekleyenSes != null
                      ? 'Ses kaydı var, doğrulama bekliyor (${_bekleyenSes!.dogrulama}). '
                          'Onaylanınca bu kart oynatılabilir olur.'
                      : 'Pilot yalnız Türkçe ve standart anlatım (2–3 dk). '
                          'Ses dosyası içerik doğrulandıktan sonra eklenir.'),
              style: const TextStyle(fontSize: 12, color: mvMetinSoluk),
            ),
            if (_hata != null) ...[
              const SizedBox(height: 6),
              Text(_hata!,
                  style: const TextStyle(fontSize: 11, color: Colors.orange)),
            ],
          ],
        ),
      ),
    );
  }
}
