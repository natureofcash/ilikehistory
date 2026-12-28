import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../tema.dart';
import 'paylasim_karti.dart';

/// E4 — Paylaşım sayfası (alt sayfa).
///
/// Kart 1080×1080 üretilir; ekranda `FittedBox` ile küçültülür, yakalanan
/// görüntü yine tam çözünürlükte olur.
class PaylasimSayfasi extends StatefulWidget {
  const PaylasimSayfasi({super.key, required this.nokta});

  final Nokta nokta;

  /// Alt sayfa olarak açar.
  static Future<void> ac(BuildContext context, Nokta nokta) {
    return showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: context.r.kagit,
      builder: (_) => PaylasimSayfasi(nokta: nokta),
    );
  }

  @override
  State<PaylasimSayfasi> createState() => _PaylasimSayfasiState();
}

class _PaylasimSayfasiState extends State<PaylasimSayfasi> {
  final _anahtar = GlobalKey();
  late int _sira;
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
              // Kart ekrana sığsın; yakalama tam çözünürlükte yapılır.
              AspectRatio(
                aspectRatio: 1,
                child: FittedBox(
                  child: PaylasimKarti(
                    nokta: widget.nokta,
                    medya: medya,
                    anahtar: _anahtar,
                  ),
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
            ],
          ),
        ),
      ),
    );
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

  Future<void> _paylas() async {    setState(() {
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
