import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Karşılaştırma kartının iki modu.
///
/// `kaydirmali`: iki fotoğraf üst üste, kaydırıcı aralarını açar.
/// `bolunmus`: iki fotoğraf yan yana, geçmiş solda bugün sağda.
enum KarsilastirmaModu {
  kaydirmali,
  bolunmus;

  String get etiket => switch (this) {
        KarsilastirmaModu.kaydirmali => 'Kaydırmalı',
        KarsilastirmaModu.bolunmus => 'Bölünmüş',
      };

  /// Ekran okuyucu ve alt yazı için tek satır açıklama.
  String get aciklama => switch (this) {
        KarsilastirmaModu.kaydirmali =>
          'Kaydırıcıyı sola çekince geçmiş, sağa çekince bugün görünür.',
        KarsilastirmaModu.bolunmus =>
          'Geçmiş solda, bugün sağda; iki fotoğraf yan yana durur.',
      };

  /// Kayıtlı değerden okur; tanınmayan değer `null` döner.
  static KarsilastirmaModu? coz(String? ham) {
    for (final m in KarsilastirmaModu.values) {
      if (m.name == ham) return m;
    }
    return null;
  }
}

/// Tercih anahtarı. Tema anahtarından (`tema_modu_v1`) ayrı tutuldu:
/// biri bozulursa diğeri etkilenmesin.
const String karsilastirmaModuAnahtari = 'karsilastirma_modu_v1';

/// Kayıtlı görünüm modunu okur; kayıt yoksa `null`.
///
/// Hata yutulur: tercih okunamazsa kart varsayılan modda açılır, uygulama
/// açılmamazlık etmez.
Future<KarsilastirmaModu?> karsilastirmaModuYukle() async {
  try {
    final p = await SharedPreferences.getInstance();
    return KarsilastirmaModu.coz(p.getString(karsilastirmaModuAnahtari));
  } catch (_) {
    return null;
  }
}

/// Görünüm modunu kaydeder.
Future<void> karsilastirmaModuKaydet(KarsilastirmaModu mod) async {
  try {
    final p = await SharedPreferences.getInstance();
    await p.setString(karsilastirmaModuAnahtari, mod.name);
  } catch (_) {
    // Kaydedilemezse oturum boyunca seçim geçerli kalır.
  }
}

/// E3 — Geçmiş–bugün karşılaştırması.
///
/// Aynı noktanın arşiv fotoğrafı ile güncel fotoğrafı iki modda gösterilir:
/// üst üste kaydırmalı, ya da yan yana bölünmüş. İki fotoğrafın en-boy oranı
/// aynı olmadığı için `BoxFit.cover` kullanılır: kırpma olur, ama
/// karşılaştırma için hizalama bozulmaz.
///
/// Arşiv fotoğrafı ya da güncel fotoğraf yoksa kart çizilmez; `Nokta.
/// karsilastirilabilir` bunu söyler.
class KarsilastirmaKarti extends StatefulWidget {
  const KarsilastirmaKarti({
    super.key,
    required this.nokta,
    this.baslangicModu,
  });

  final Nokta nokta;

  /// Açılıştaki mod. `null` ise kayıtlı tercih okunur; `?karsilastirma=`
  /// adres parametresi açıkça bir mod verdiyse o kazanır, kayıt okunmaz.
  final KarsilastirmaModu? baslangicModu;

  @override
  State<KarsilastirmaKarti> createState() => _KarsilastirmaKartiState();
}

class _KarsilastirmaKartiState extends State<KarsilastirmaKarti> {
  /// 0.0 = tamamen arşiv, 1.0 = tamamen bugün.
  double _oran = 0.5;

  /// Seçili arşiv fotoğrafı; birden fazla varsa aralarında geçilir.
  int _arsivSira = 0;

  /// Görünüm modu. Varsayılan kaydırmalı: tek fotoğrafta ayrıntı daha iyi
  /// görünüyor, bölünmüş mod kullanıcının seçimi.
  late KarsilastirmaModu _mod =
      widget.baslangicModu ?? KarsilastirmaModu.kaydirmali;

  @override
  void initState() {
    super.initState();
    // Kayıtlı tercih yalnız açık bir mod istenmediyse uygulanır: adres
    // parametresi (`?karsilastirma=bolunmus`) kaydı ezmez, kayıt onu ezmez.
    if (widget.baslangicModu == null) {
      _kayitliModuYukle();
    }
  }

  Future<void> _kayitliModuYukle() async {
    final kayitli = await karsilastirmaModuYukle();
    if (!mounted || kayitli == null || kayitli == _mod) return;
    setState(() => _mod = kayitli);
  }

  void _modSec(KarsilastirmaModu m) {
    setState(() => _mod = m);
    karsilastirmaModuKaydet(m);
  }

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
          Padding(
            padding: const EdgeInsets.fromLTRB(14, 0, 14, 0),
            child: Row(
              children: [
                for (final m in KarsilastirmaModu.values) ...[
                  ChoiceChip(
                    label: Text(m.etiket,
                        style: const TextStyle(fontSize: 11)),
                    selected: _mod == m,
                    onSelected: (_) => _modSec(m),
                  ),
                  if (m != KarsilastirmaModu.values.last)
                    const SizedBox(width: 6),
                ],
              ],
            ),
          ),
          const SizedBox(height: 8),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 14),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(10),
              child: AspectRatio(
                aspectRatio: 4 / 3,
                child: _mod == KarsilastirmaModu.kaydirmali
                    ? _kaydirmali(arsiv, guncel, yil, context)
                    : _bolunmus(arsiv, guncel, yil, context),
              ),
            ),
          ),
          if (_mod == KarsilastirmaModu.kaydirmali)
            Padding(
              padding: const EdgeInsets.fromLTRB(6, 4, 6, 0),
              child: Slider(
                value: _oran,
                onChanged: (d) => setState(() => _oran = d),
                semanticFormatterCallback: (d) =>
                    d < 0.5 ? 'Geçmiş ağırlıklı' : 'Bugün ağırlıklı',
              ),
            )
          else
            const SizedBox(height: 10),
          Padding(
            padding: const EdgeInsets.fromLTRB(14, 0, 14, 12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  _mod.aciklama,
                  style: TextStyle(fontSize: 11, color: context.r.soluk),
                ),
                const SizedBox(height: 6),
                Text('Geçmiş: ${arsiv.kunye}',
                    style: TextStyle(fontSize: 10.5, color: context.r.soluk)),
                const SizedBox(height: 2),
                Text('Bugün: ${guncel.kunye}',
                    style: TextStyle(fontSize: 10.5, color: context.r.soluk)),
                const SizedBox(height: 6),
                _AciNotu(arsiv: arsiv, guncel: guncel),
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

  /// Üst üste kaydırmalı mod: altta güncel, üstte arşiv soldan açılır.
  Widget _kaydirmali(
      Medya arsiv, Medya guncel, int? yil, BuildContext context) {
    return Stack(
      fit: StackFit.expand,
      children: [
        _foto(guncel, context),
        ClipRect(
          clipper: _SoldanKirp(_oran),
          child: _foto(arsiv, context),
        ),
        // Ayırıcı çizgi.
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
              child: Container(width: 2, color: context.r.kehribar),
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
    );
  }

  /// Yan yana bölünmüş mod: geçmiş solda, bugün sağda, ortada ince çizgi.
  ///
  /// Kaydırıcı yok: iki fotoğraf da tam görünür, kırpma yalnız `cover`'dan
  /// gelir. Dar ekranda yarı genişlik 4:3 oranını korur.
  Widget _bolunmus(
      Medya arsiv, Medya guncel, int? yil, BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: Stack(
            fit: StackFit.expand,
            children: [
              _foto(arsiv, context),
              Positioned(
                top: 8,
                left: 8,
                child: _Etiket(
                  metin: yil == null ? 'Geçmiş' : '$yil',
                  zemin: context.r.kehribar,
                  yazi: context.r.kehribarUstu,
                ),
              ),
            ],
          ),
        ),
        Container(width: 2, color: context.r.kehribar),
        Expanded(
          child: Stack(
            fit: StackFit.expand,
            children: [
              _foto(guncel, context),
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
      ],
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

/// İki kamera yönü arasındaki en küçük fark, 0–180 derece (E2).
///
/// Yön bilinmiyorsa `null` döner; açı uydurulmaz.
double? aciFarki(double? a, double? b) {
  if (a == null || b == null) return null;
  final d = (a - b).abs() % 360;
  return d > 180 ? 360 - d : d;
}

/// İki fotoğrafın kamera yönü karşılaştırması (E2).
///
/// Plan satır 187: aynı açıdan çekilmemiş fotoğraf gerçek zaman
/// karşılaştırması gibi sunulmaz. Yön bilgisi yoksa "bilinmiyor" yazılır,
/// açı uydurulmaz.
class _AciNotu extends StatelessWidget {
  const _AciNotu({required this.arsiv, required this.guncel});

  final Medya arsiv;
  final Medya guncel;

  /// İki yön arasındaki en küçük fark, 0–180 derece.
  static double? fark(double? a, double? b) => aciFarki(a, b);

  @override
  Widget build(BuildContext context) {
    final f = fark(arsiv.kameraYonu, guncel.kameraYonu);
    final (String metin, Color renk) = switch (f) {
      null => ('Kamera açısı bilinmiyor — karşılaştırma değil, iki ayrı fotoğraf.',
          context.r.soluk),
      final d when d <= 20 => (
          'Aynı yönden çekilmiş (fark ${d.round()}°).',
          context.r.yosun
        ),
      final d when d <= 60 => (
          'Yakın yönden çekilmiş (fark ${d.round()}°).',
          context.r.yosun
        ),
      final d => (
          'Farklı yönden çekilmiş (fark ${d.round()}°) — karşılaştırma değil.',
          context.r.kiremit
        ),
    };
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(Icons.explore_outlined, size: 13, color: renk),
        const SizedBox(width: 4),
        Expanded(
          child: Text(metin, style: TextStyle(fontSize: 10.5, color: renk)),
        ),
      ],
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
