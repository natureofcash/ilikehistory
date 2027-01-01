import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';

import '../modeller/nokta.dart';
import '../tema.dart';
import 'bolum_listesi.dart';

/// Sesli anlatım oynatıcısı.
///
/// Tek kaynak metin kuralı (`docs/anlatim-uretim-plani.md` §4): ses,
/// `icerik.ozet` + `icerik.aciklama` metninden üretilir; süre gerçek ölçümle
/// `icerik.anlatim_suresi_sn` alanına yazılır.
///
/// Doğrulama kapısı iki katmanda: sunucu yalnız `dogrulama` alanını taşır,
/// model `onaylandi` olmayan sesi `sesliAnlatim` getter'ından geçirmez.
/// Onaysız ses oynatıcıya hiç gitmez.
///
/// Bölümlü anlatım (1+2+3): noktanın onaylı bölüm sesleri varsa oynatıcı
/// bunları sırayla çalar, bölüm bitince kendiliğinden sonrakine geçer.
/// Bölüm yoksa tek dosya çalınır; davranış değişmez.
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

  /// Çalan bölümün sırası (0 tabanlı). Tek parça seste 0.
  int _sira = 0;

  /// Yüklenmiş parçanın adresi; aynı adresi yeniden yüklememek için.
  String? _yukluAdres;

  /// Çalınacak parçalar: bölümlü ses varsa bölümler, yoksa tek ses.
  List<Medya> get _parcalar => widget.nokta.sesParcalari;

  /// Ses dosyası adresi: ilk parça; yoksa null.
  String? get _adres => _parcalar.isEmpty ? null : _parcalar.first.dosyaYolu;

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
  void initState() {
    super.initState();
    // Bölüm bitince sonrakine geç: otomatik devam.
    _oynatici.playerStateStream.listen((durum) {
      if (durum.processingState == ProcessingState.completed) {
        _sonrakiBolum();
      }
    });
  }

  @override
  void dispose() {
    _oynatici.dispose();
    super.dispose();
  }

  /// Parçayı yükler; aynı adres zaten yüklüyse dokunmaz.
  Future<void> _yukle(int sira) async {
    final parcalar = _parcalar;
    if (sira < 0 || sira >= parcalar.length) return;
    final adres = parcalar[sira].dosyaYolu;
    if (_yukluAdres != adres) {
      await _oynatici.setUrl(adres);
      _yukluAdres = adres;
      _hazir = true;
    }
    _sira = sira;
  }

  /// Bölüm bitince sıradakine geçer; son bölümde durur.
  Future<void> _sonrakiBolum() async {
    final sonraki = _sira + 1;
    if (sonraki >= _parcalar.length) {
      if (mounted) setState(() {});
      return;
    }
    try {
      await _yukle(sonraki);
      await _oynatici.play();
    } catch (e) {
      _hata = 'Sonraki bölüm açılamadı: $e';
    }
    if (mounted) setState(() {});
  }

  Future<void> _acKapat() async {
    if (_adres == null) return;
    setState(() {
      _yukleniyor = true;
      _hata = null;
    });
    try {
      if (_oynatici.playing) {
        await _oynatici.pause();
      } else {
        if (!_hazir) {
          await _yukle(_sira);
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

  /// Bölüm listesinden seçim: o bölümü baştan çalar.
  Future<void> _bolumSec(int sira) async {
    setState(() {
      _yukleniyor = true;
      _hata = null;
    });
    try {
      await _yukle(sira);
      await _oynatici.seek(Duration.zero);
      await _oynatici.play();
    } catch (e) {
      _hata = 'Bölüm açılamadı: $e';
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

  /// Başlıktaki süre: bölümlü seste bölümlerin toplamı, tek parçada ölçülen.
  int? get _toplamSure {
    final parcalar = _parcalar;
    if (parcalar.isEmpty) return null;
    if (parcalar.length > 1) {
      var toplam = 0;
      var hepsi = true;
      for (final p in parcalar) {
        if (p.sureSn == null) {
          hepsi = false;
          break;
        }
        toplam += p.sureSn!;
      }
      if (hepsi && toplam > 0) return toplam;
    }
    return widget.nokta.anlatimSuresiSn ?? parcalar.first.sureSn;
  }

  @override
  Widget build(BuildContext context) {
    final varMi = _adres != null;
    final bolumlu = widget.nokta.bolumluSes;
    final olculen = _toplamSure;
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
                Expanded(
                  child: Text(
                    bolumlu ? 'Sesli anlatım · ${_parcalar.length} bölüm'
                        : 'Sesli anlatım',
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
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
            if (bolumlu) ...[
              const SizedBox(height: 4),
              BolumListesi(
                bolumler: widget.nokta.bolumler,
                parcalar: _parcalar,
                secili: _sira,
                calisiyor: _oynatici.playing,
                sec: _yukleniyor ? null : _bolumSec,
              ),
            ],
            if (varMi) ...[
              const SizedBox(height: 2),
              // Konum çubuğu: yalnız yüklenmiş sesde anlamlı.
              StreamBuilder<Duration>(
                stream: _oynatici.positionStream,
                builder: (context, anlik) {
                  final konum = anlik.data ?? Duration.zero;
                  final toplam = _oynatici.duration ??
                      Duration(
                          seconds: _parcalar.length > _sira
                              ? (_parcalar[_sira].sureSn ?? olculen ?? 0)
                              : (olculen ?? 0));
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
