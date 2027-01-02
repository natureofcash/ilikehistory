import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';

import '../modeller/nokta.dart';
import '../servisler/sosyal.dart';
import '../tema.dart';
import 'ar_paylasim_karti.dart';
import 'paylasim_karti.dart';
import 'paylasim_turu.dart';

/// E4 — Paylaşım sayfası (alt sayfa).
///
/// Kart 1080×1080 üretilir; ekranda `FittedBox` ile küçültülür, yakalanan
/// görüntü yine tam çözünürlükte olur.
///
/// Madde 9: sayfa artık **tür seçtirir** — fotoğraf, keşif kartı, AR karesi.
/// Tür `baslangicTuru` ile dışarıdan da verilebilir; verilmezse fotoğraf varsa
/// fotoğraf, yoksa keşif kartı açılır.
class PaylasimSayfasi extends StatefulWidget {
  const PaylasimSayfasi({
    super.key,
    required this.nokta,
    this.baslangicTuru,
    this.arKaresi,
  });

  final Nokta nokta;

  /// Açılışta seçili tür. `null` ise `PaylasimTuru.varsayilan` uygulanır.
  final PaylasimTuru? baslangicTuru;

  /// AR ekranından gelindiyse çekilen kare; AR türü seçilince kullanılır.
  final Uint8List? arKaresi;

  /// Alt sayfa olarak açar.
  static Future<void> ac(
    BuildContext context,
    Nokta nokta, {
    PaylasimTuru? baslangicTuru,
    Uint8List? arKaresi,
  }) {
    return showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: context.r.kagit,
      builder: (_) => PaylasimSayfasi(
        nokta: nokta,
        baslangicTuru: baslangicTuru,
        arKaresi: arKaresi,
      ),
    );
  }

  @override
  State<PaylasimSayfasi> createState() => _PaylasimSayfasiState();
}

class _PaylasimSayfasiState extends State<PaylasimSayfasi> {
  final _anahtar = GlobalKey();
  late int _sira;
  late PaylasimTuru _tur;
  late final List<PaylasimTuru> _turler =
      PaylasimTuru.uygunlar(widget.nokta);
  bool _calisiyor = false;
  String? _sonuc;

  /// Arşiv fotoğrafları önce gelir: paylaşımda en çok onlar ilgi çeker.
  late final List<Medya> _secenekler = [
    ...widget.nokta.arsivFotograflari,
    ...widget.nokta.guncelFotograflar,
  ];

  @override
  void initState() {
    super.initState();
    _sira = 0;
    final istenen = widget.baslangicTuru;
    _tur = istenen != null && _turler.contains(istenen)
        ? istenen
        : PaylasimTuru.varsayilan(widget.nokta);
  }

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final medya = _secenekler.isEmpty ? null : _secenekler[_sira];
    final alt = MediaQuery.of(context).viewInsets.bottom;
    return SafeArea(
      child: Padding(
        padding: EdgeInsets.fromLTRB(16, 12, 16, 16 + alt),
        child: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              Row(
                children: [
                  Icon(Icons.ios_share, size: 18, color: r.yosun),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text('Paylaşım kartı',
                        style: TextStyle(
                            fontFamily: mvBaslikFont,
                            fontSize: 16,
                            fontWeight: FontWeight.w600,
                            color: r.baslik)),
                  ),
                  IconButton(
                    onPressed: () => Navigator.of(context).pop(),
                    icon: const Icon(Icons.close, size: 20),
                  ),
                ],
              ),
              const SizedBox(height: 4),
              Text(
                'Kart 1080 × 1080 px üretilir; yer adı, ilçe, tarih ve kaynak '
                'künyesi üzerinde yazar.',
                style: TextStyle(fontSize: 11.5, color: r.soluk),
              ),
              const SizedBox(height: 12),
              // Madde 9 — tür seçimi.
              if (_turler.length > 1) ...[
                Wrap(
                  spacing: 6,
                  runSpacing: 6,
                  children: [
                    for (final t in _turler)
                      ChoiceChip(
                        label: Text(t.etiket,
                            style: const TextStyle(fontSize: 11)),
                        selected: t == _tur,
                        onSelected: (_) => setState(() {
                          _tur = t;
                          _sonuc = null;
                        }),
                      ),
                  ],
                ),
                const SizedBox(height: 6),
                Text(
                  _tur.aciklama,
                  style: TextStyle(fontSize: 11, color: r.soluk, height: 1.4),
                ),
                const SizedBox(height: 10),
              ],
              // Kart ekrana sığsın; yakalama tam çözünürlükte yapılır.
              AspectRatio(
                aspectRatio: 1,
                child: FittedBox(
                  child: _kart(medya),
                ),
              ),
              if (_secenekler.length > 1) ...[
                const SizedBox(height: 12),
                Wrap(
                  spacing: 6,
                  runSpacing: 6,
                  children: [
                    for (var i = 0; i < _secenekler.length; i++)
                      ChoiceChip(
                        label: Text(
                          _cipEtiketi(_secenekler[i], i),
                          style: const TextStyle(fontSize: 11),
                        ),
                        selected: i == _sira,
                        onSelected: (_) => setState(() {
                          _sira = i;
                          _sonuc = null;
                        }),
                      ),
                  ],
                ),
              ],
              const SizedBox(height: 14),
              SizedBox(
                width: double.infinity,
                child: FilledButton.icon(
                  onPressed: _calisiyor ? null : _paylas,
                  icon: _calisiyor
                      ? const SizedBox(
                          width: 16,
                          height: 16,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Icon(Icons.download_outlined, size: 18),
                  label: Text(_calisiyor ? 'Hazırlanıyor…' : 'Kartı paylaş'),
                ),
              ),
              if (_sonuc != null) ...[
                const SizedBox(height: 8),
                Text(_sonuc!,
                    style: TextStyle(fontSize: 11.5, color: r.soluk)),
              ],
              const SizedBox(height: 16),
              Text('Sosyal medyada paylaş',
                  style: TextStyle(
                      fontSize: 11,
                      letterSpacing: 0.6,
                      fontWeight: FontWeight.w600,
                      color: r.soluk)),
              const SizedBox(height: 8),
              Wrap(
                spacing: 6,
                runSpacing: 6,
                children: [
                  for (final kanal in _kanallar.entries)
                    OutlinedButton(
                      onPressed: () => _kanalaAc(kanal.key),
                      style: OutlinedButton.styleFrom(
                        visualDensity: VisualDensity.compact,
                        padding: const EdgeInsets.symmetric(
                            horizontal: 12, vertical: 6),
                        textStyle: const TextStyle(fontSize: 11.5),
                      ),
                      child: Text(kanal.value),
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  /// Seçili türe göre kartı çizer.
  ///
  /// AR türünde `ArPaylasimKarti` kullanılır: çekilen kare + arşiv katmanı.
  /// Kare gelmediyse kart yalnız arşivle hazırlanır ve bunu yazar.
  Widget _kart(Medya? medya) {
    if (_tur == PaylasimTuru.ar) {
      return ArPaylasimKarti(
        anahtar: _anahtar,
        nokta: widget.nokta,
        opaklik: 0.45,
        canli: widget.arKaresi,
      );
    }
    return PaylasimKarti(
      nokta: widget.nokta,
      medya: _tur == PaylasimTuru.kesif ? null : medya,
      anahtar: _anahtar,
    );
  }

  /// E6 — kanal düğmeleri. Yalnız metin ve bağlantı paylaşırlar; kart
  /// görselini paylaşmak için yukarıdaki "Kartı paylaş" düğmesi kullanılır.
  static const Map<String, String> _kanallar = {
    'x': 'X',
    'whatsapp': 'WhatsApp',
    'telegram': 'Telegram',
    'facebook': 'Facebook',
    'instagram': 'Instagram',
    'tiktok': 'TikTok',
    'linkedin': 'LinkedIn',
    'eposta': 'E-posta',
  };

  /// Noktanın herkese açık önizleme sayfası (E7).
  String get _paylasAdresi {
    final slug = widget.nokta.slug.isEmpty ? widget.nokta.id : widget.nokta.slug;
    final taban = Uri.base.origin;
    return '$taban/paylas/$slug';
  }

  Future<void> _kanalaAc(String kanal) async {
    final medya = _secenekler.isEmpty ? null : _secenekler[_sira];
    final adres = _paylasAdresi;
    final baslik = baslikMetni(
      widget.nokta.ad,
      ilce: widget.nokta.ilce,
      yil: medya?.cekimYili,
    );
    final metin = paylasimMetni(
      widget.nokta.ad,
      ilce: widget.nokta.ilce,
      yil: medya?.cekimYili,
      arsiv: medya?.arsiv ?? false,
    );
    final hedef = baglantilar(adres, baslik, metin)[kanal];
    if (hedef == null) return;
    // Instagram ve TikTok metin+bağlantı paylaşım adresi sunmuyor: metin
    // panoya kopyalanır, uygulama açılır, kullanıcı yapıştırır.
    final elle = elleKanallar.contains(kanal);
    if (elle) {
      await Clipboard.setData(ClipboardData(text: '$metin $adres'));
    }
    final ok = await launchUrl(
      Uri.parse(hedef),
      mode: LaunchMode.externalApplication,
    );
    if (!mounted) return;
    setState(() {
      if (elle) {
        _sonuc = '${_kanallar[kanal]} için metin ve bağlantı panoya kopyalandı; '
            'uygulamada gönderiye yapıştır.';
      } else {
        _sonuc = ok
            ? '${_kanallar[kanal]} açıldı.'
            : '${_kanallar[kanal]} açılamadı; adresi kopyalayabilirsin: $hedef';
      }
    });
  }

  /// Çip etiketi: yıl varsa yıl, yoksa "Bugün". Aynı etiket birden fazla
  /// olursa sıra numarası eklenir (üç "Bugün" çipi karışmasın).
  String _cipEtiketi(Medya m, int i) {
    final temel = m.cekimYili?.toString() ?? (m.arsiv ? 'Arşiv' : 'Bugün');
    final ayni = _secenekler
        .where((x) => (x.cekimYili?.toString() ?? (x.arsiv ? 'Arşiv' : 'Bugün')) == temel)
        .length;
    if (ayni <= 1) return temel;
    final kacinci = _secenekler
            .take(i + 1)
            .where((x) =>
                (x.cekimYili?.toString() ?? (x.arsiv ? 'Arşiv' : 'Bugün')) ==
                temel)
            .length;
    return '$temel $kacinci';
  }

  Future<void> _paylas() async {
    setState(() {
      _calisiyor = true;
      _sonuc = null;
    });
    final slug = widget.nokta.slug.isEmpty ? widget.nokta.id : widget.nokta.slug;
    final medya = _secenekler.isEmpty ? null : _secenekler[_sira];
    final yil = medya?.cekimYili;
    final sonuc = await kartiPaylas(
      _anahtar,
      dosyaAdi: 'ilikehistory-$slug${yil == null ? '' : '-$yil'}.png',
      baslik: widget.nokta.ad,
      metin: '${widget.nokta.ad} — I Like History',
    );
    if (!mounted) return;
    setState(() {
      _calisiyor = false;
      _sonuc = switch (sonuc) {
        'paylasildi' => 'Paylaşım sayfası açıldı.',
        'indirildi' => 'PNG indirildi.',
        'paylasilamaz' => 'Bu platformda paylaşım yolu yok; kart hazır ama '
            'dışa aktarılamıyor.',
        'hazir-degil' => 'Kart henüz çizilmedi, bir saniye sonra tekrar dene.',
        _ => 'Kart üretilemedi.',
      };
    });
  }
}
