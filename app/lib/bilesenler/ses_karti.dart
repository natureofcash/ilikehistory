import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Sesli anlatım oynatıcısı.
///
/// Tek kaynak metin kuralı (`docs/anlatim-uretim-plani.md` §4): ses,
/// `icerik.ozet` + `icerik.aciklama` metninden üretilir; süre gerçek ölçümle
/// `icerik.anlatim_suresi_sn` alanına yazılır.
///
/// Doğrulama kapısı iki katmanda: sunucu yalnız `dogrulama` alanını taşır,
/// model `onaylandi` olmayan sesi `sesliAnlatim` getter'ından geçirmez.
/// Onaysız ses oynatıcıya hiç gitmez.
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

  /// Onay bekleyen ya da reddedilen ses var mı — kartın neden kapalı
  /// olduğunu yazmak için.
  Medya? get _bekleyenSes {
    for (final m in widget.nokta.medya) {
      if (m.tur == 'ses' && m.dosyaYolu.isNotEmpty && !m.oynatilabilirSes) {
        return m;
      }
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
        // Sonuna gelinmişse baştan başlat.
        final toplam = _oynatici.duration;
        if (toplam != null && _oynatici.position >= toplam) {
          await _oynatici.seek(Duration.zero);
        }
        await _oynatici.play();
      }
    } catch (e) {
      _hata = 'Ses açılamadı: $e';
    }
    if (mounted) setState(() => _yukleniyor = false);
  }

  Future<void> _sar(Duration konum) async {
    if (!_hazir) return;
    await _oynatici.seek(konum);
  }

  static String _sure(Duration d) {
    final dk = d.inMinutes;
    final sn = d.inSeconds % 60;
    return '$dk:${sn.toString().padLeft(2, '0')}';
  }

  @override
  Widget build(BuildContext context) {
    final varMi = _adres != null;
    // Sunucudan gelen ölçülmüş süre; oynatıcı hazır olunca gerçek süre öncelikli.
    final olculen = widget.nokta.anlatimSuresiSn;
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(varMi ? Icons.headphones : Icons.volume_up_outlined,
                    size: 20, color: varMi ? context.r.yosun : context.r.soluk),
                const SizedBox(width: 8),
                const Expanded(
                  child: Text('Sesli anlatım',
                      style: TextStyle(fontWeight: FontWeight.w600)),
                ),
                if (olculen != null && varMi)
                  Text(_sure(Duration(seconds: olculen)),
                      style: TextStyle(
                          fontSize: 12, color: context.r.soluk)),
                if (varMi)
                  IconButton(
                    onPressed: _yukleniyor ? null : _acKapat,
                    icon: Icon(
                      _oynatici.playing
                          ? Icons.pause_circle_filled
                          : Icons.play_circle_fill,
                      size: 34,
                      color: context.r.yosun,
                    ),
                    tooltip: _oynatici.playing ? 'Duraklat' : 'Dinle',
                  ),
              ],
            ),
            if (varMi) ...[
              const SizedBox(height: 2),
              // Konum çubuğu: yalnız yüklenmiş sesde anlamlı.
              StreamBuilder<Duration>(
                stream: _oynatici.positionStream,
                builder: (context, anlik) {
                  final konum = anlik.data ?? Duration.zero;
                  final toplam = _oynatici.duration ??
                      Duration(seconds: olculen ?? 0);
                  final oran = toplam.inMilliseconds == 0
                      ? 0.0
                      : (konum.inMilliseconds / toplam.inMilliseconds)
                          .clamp(0.0, 1.0);
                  return Column(
                    children: [
                      SliderTheme(
                        data: SliderTheme.of(context).copyWith(
                          trackHeight: 2,
                          thumbShape: const RoundSliderThumbShape(
                              enabledThumbRadius: 6),
                          overlayShape: const RoundSliderOverlayShape(
                              overlayRadius: 12),
                          activeTrackColor: context.r.orman,
                          thumbColor: context.r.orman,
                          inactiveTrackColor: context.r.cizgi,
                        ),
                        child: Slider(
                          value: oran,
                          onChanged: _hazir
                              ? (v) => _sar(Duration(
                                  milliseconds:
                                      (toplam.inMilliseconds * v).round()))
                              : null,
                        ),
                      ),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(_sure(konum),
                              style: TextStyle(
                                  fontSize: 11, color: context.r.soluk)),
                          Text(_sure(toplam),
                              style: TextStyle(
                                  fontSize: 11, color: context.r.soluk)),
                        ],
                      ),
                    ],
                  );
                },
              ),
              const SizedBox(height: 4),
              Text(
                widget.nokta.sesliAnlatim?.kunye.isNotEmpty == true
                    ? 'Tek kaynak metinden üretilmiş ses · '
                        '${widget.nokta.sesliAnlatim!.kunye}'
                    : 'Tek kaynak metinden üretilmiş ses.',
                style: TextStyle(fontSize: 11, color: context.r.soluk),
              ),
            ] else
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  _bekleyenSes != null
                      ? 'Ses kaydı var, doğrulama bekliyor '
                          '(${_bekleyenSes!.dogrulama}). Onaylanınca bu kart '
                          'oynatılabilir olur.'
                      : 'Pilot yalnız Türkçe ve standart anlatım (2–3 dk). '
                          'Ses dosyası içerik doğrulandıktan sonra eklenir.',
                  style: TextStyle(fontSize: 12, color: context.r.soluk),
                ),
              ),
            if (_hata != null) ...[
              const SizedBox(height: 6),
              Text(_hata!,
                  style: TextStyle(fontSize: 11, color: context.r.kiremit)),
            ],
          ],
        ),
      ),
    );
  }
}
