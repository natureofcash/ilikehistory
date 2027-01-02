import 'package:flutter/material.dart';
import 'dart:async';

import 'package:geolocator/geolocator.dart';

import '../bilesenler/dogrulama_etiketi.dart';
import '../bilesenler/karsilastirma_karti.dart';
import '../bilesenler/paylasim_sayfasi.dart';
import '../modeller/nokta.dart';
import '../servisler/bildirim.dart';
import '../servisler/cevremde.dart';
import '../servisler/kategori.dart';
import '../servisler/konum_izleyici.dart';
import '../servisler/nokta_deposu.dart';
import '../tema.dart';
import 'harita_ekrani.dart';
import 'ar_ekrani.dart';
import 'nokta_detay.dart';

/// Uygulamanın ana kabuğu — Alternatif 2 düzeni:
/// üst alan (orman yeşili), arama, öne çıkan keşif, kategoriler, harita
/// çağrısı ve dört sekmeli alt menü: Keşfet · Harita · Hikâyeler · Profil.
class AnaEkran extends StatefulWidget {
  const AnaEkran({super.key});

  @override
  State<AnaEkran> createState() => _AnaEkranState();
}

class _AnaEkranState extends State<AnaEkran> {
  final _depo = NoktaDeposu(tabanAdres: NoktaDeposu.varsayilanTaban);
  int _sekme = 0;
  bool _yukleniyor = true;
  String? _hata;

  /// `?yon=45` — ekran görüntüsü için pusulayı sabitler; yoksa sensör.
  double? _sabitYon;

  /// Keşif yarıçapı, metre. Keşfet sekmesindeki kademe seçimi buraya yazılır;
  /// harita ve pusula aynı değeri kullanır. Varsayılan 3 km, belgenin
  /// önerdiği geniş çevre keşfiyle uyumlu.
  double _haritaMenzilM = 3000;

  @override
  void initState() {
    super.initState();
    // Web'de ?sekme=harita gibi derin bağlantı: ekran görüntüsü ve paylaşılan
    // bağlantı için. Bilinmeyen değer yok sayılır, Keşfet'te kalınır.
    const sira = ['kesfet', 'harita', 'hikayeler', 'profil'];
    final istenen = Uri.base.queryParameters['sekme'];
    final i = istenen == null ? -1 : sira.indexOf(istenen);
    if (i >= 0) _sekme = i;
    final hamYon = Uri.base.queryParameters['yon'];
    if (hamYon != null) {
      final d = double.tryParse(hamYon);
      if (d != null) _sabitYon = (d + 360) % 360;
    }
    _baslat();
  }

  /// `?nokta=<slug>` verilmişse yükleme bitince o noktanın detayını açar.
  /// Ekran görüntüsü ve paylaşılan bağlantı için; bilinmeyen slug yok sayılır.
  /// `&paylas=1` eklenirse paylaşım sayfası da açılır.
  /// `&ar=1` eklenirse kamera üstü tarihî görsel ekranı açılır.
  void _noktaAc(String slug,
      {bool paylas = false, bool ar = false, String? karsilastirma}) {
    // Sunucudan gelen veride `id` uuid, `slug` okunabilir kimlik; gömülü
    // JSON'da `id` alanı slug'ı taşır. İkisi de eşleşmeli.
    final eslesen =
        _depo.noktalar.where((n) => n.slug == slug || n.id == slug);
    if (eslesen.isEmpty) return;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      Navigator.of(context).push(MaterialPageRoute(
        builder: (_) => NoktaDetay(
          nokta: eslesen.first,
          baslangicKarsilastirma: karsilastirma == null
              ? null
              : (karsilastirma == 'bolunmus'
                  ? KarsilastirmaModu.bolunmus
                  : KarsilastirmaModu.kaydirmali),
        ),
      ));
      if (paylas) {
        PaylasimSayfasi.ac(context, eslesen.first);
      }
      if (ar) {
        ArEkrani.ac(context, eslesen.first);
      }
    });
  }

  Future<void> _baslat() async {
    try {
      await _depo.yukle();
      if (!mounted) return;
      setState(() => _yukleniyor = false);
      final nokta = Uri.base.queryParameters['nokta'];
      if (nokta != null && nokta.isNotEmpty) {
        _noktaAc(
          nokta,
          paylas: Uri.base.queryParameters['paylas'] == '1',
          ar: Uri.base.queryParameters['ar'] == '1',
          karsilastirma: Uri.base.queryParameters['karsilastirma'],
        );
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _yukleniyor = false;
        _hata = 'Noktalar yüklenemedi: $e';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('I Like History',
                style: TextStyle(
                    fontFamily: mvLogoFont,
                    fontWeight: FontWeight.w600,
                    fontSize: 22,
                    letterSpacing: 0.2)),
            Text('Geçtiğin her yerin bir hikâyesi var',
                style: TextStyle(
                    fontFamily: mvGovdeFont,
                    fontSize: 11,
                    color: context.r.kagitSoluk)),
          ],
        ),
      ),
      body: _govde(),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _sekme,
        onDestinationSelected: (i) => setState(() => _sekme = i),
        destinations: const [
          NavigationDestination(
              icon: Icon(Icons.explore_outlined),
              selectedIcon: Icon(Icons.explore),
              label: 'Keşfet'),
          NavigationDestination(
              icon: Icon(Icons.map_outlined),
              selectedIcon: Icon(Icons.map),
              label: 'Harita'),
          NavigationDestination(
              icon: Icon(Icons.headphones_outlined),
              selectedIcon: Icon(Icons.headphones),
              label: 'Hikâyeler'),
          NavigationDestination(
              icon: Icon(Icons.person_outline),
              selectedIcon: Icon(Icons.person),
              label: 'Profil'),
        ],
      ),
    );
  }

  Widget _govde() {
    if (_yukleniyor) {
      return Center(child: CircularProgressIndicator(color: context.r.orman));
    }
    if (_hata != null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(_hata!, textAlign: TextAlign.center),
        ),
      );
    }
    switch (_sekme) {
      case 1:
        return HaritaEkrani(
          noktalar: _depo.noktalar,
          sabitYon: _sabitYon,
          menzilM: _haritaMenzilM,
        );
      case 2:
        return _HikayelerSekmesi(depo: _depo);
      case 3:
        return _ProfilSekmesi(depo: _depo);
      default:
        return _KesfetSekmesi(
          depo: _depo,
          onYaricap: (m) => setState(() => _haritaMenzilM = m),
        );
    }
  }
}

class _KesfetSekmesi extends StatefulWidget {
  const _KesfetSekmesi({required this.depo, this.onYaricap});
  final NoktaDeposu depo;

  /// Yarıçap kademesi değişince ana ekrana bildirilir; harita ve pusula
  /// aynı değeri kullanır.
  final void Function(double metre)? onYaricap;

  @override
  State<_KesfetSekmesi> createState() => _KesfetSekmesiState();
}

class _KesfetSekmesiState extends State<_KesfetSekmesi> {
  // Konum izni verilene kadar Ankara Kale merkezi kullanılır; ekranda yazar.
  // Merkez seçimi `listeMerkezi()` içinde, testten erişilebilir duruyor.

  /// Kademeli listeleme yarıçapı (km). Yalnız listeyi süzer; bildirim
  /// yarıçapı noktanın kendi alanından gelir ve bundan bağımsızdır.
  static const _kademeler = <double>[0.5, 1, 5, 25, 100];
  int _kademe = 1; // 1 km

  /// Seçili kategori; null ise süzgeç yok.
  String? _kategori;

  /// Arama metni; boşsa süzgeç yok.
  final _aramaDenetleyici = TextEditingController();
  String _arama = '';

  late final KonumIzleyici _izleyici = KonumIzleyici(
    depo: widget.depo,
    bildirim: BildirimServisi(),
  );
  KonumDurumu _durum = KonumDurumu.izinYok;
  bool _mesgul = false;

  /// Son okunan konum; null ise liste Ankara Kale merkezine göre süzülür.
  Position? _konum;
  StreamSubscription<Position>? _konumAboneligi;

  @override
  void initState() {
    super.initState();
    _konumAboneligi = _izleyici.konumAkisi.listen((k) {
      if (mounted) setState(() => _konum = k);
    });
    _durumuOku();
  }

  @override
  void dispose() {
    _konumAboneligi?.cancel();
    _aramaDenetleyici.dispose();
    _izleyici.eldenCikar();
    super.dispose();
  }

  Future<void> _durumuOku() async {
    final d = await _izleyici.izinDurumu();
    if (!mounted) return;
    setState(() => _durum = d);
    // İzin daha önce verilmişse takibi kendiliğinden başlat.
    if (d == KonumDurumu.izinli && !_izleyici.calisiyor) {
      final ok = await _izleyici.baslat();
      if (!mounted) return;
      setState(() => _durum = ok ? KonumDurumu.izinli : d);
    }
  }

  Future<void> _acKapat() async {
    if (_mesgul) return;
    setState(() => _mesgul = true);
    if (_izleyici.calisiyor) {
      await _izleyici.kapat();
      if (mounted) setState(() => _durum = KonumDurumu.izinYok);
    } else {
      final ok = await _izleyici.baslat();
      final d = await _izleyici.izinDurumu();
      if (mounted) setState(() => _durum = ok ? KonumDurumu.izinli : d);
    }
    if (mounted) setState(() => _mesgul = false);
  }

  @override
  Widget build(BuildContext context) {
    final yaricapKm = _kademeler[_kademe];
    final merkez = listeMerkezi(
      enlem: _konum?.latitude,
      boylam: _konum?.longitude,
    );
    final yaricapListe = widget.depo.yaricapIcinde(
      merkez.enlem,
      merkez.boylam,
      yaricapKm * 1000,
      limit: 200,
    );
    final kategoriler = _kategoriler(yaricapListe);
    // Yarıçap değişince seçili kategori listeden düşebilir; o zaman süzgeç kalkar.
    final secili = gecerliKategori(kategoriler, _kategori);
    final mesafeli = <({Nokta nokta, double mesafe})>[
      for (final s in yaricapListe)
        if ((secili == null || s.nokta.kategori == secili) &&
            _aramaEslesiyor(s.nokta))
          s,
    ];
    final oneCikan = _oneCikan(yaricapListe);
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 24),
      children: [
        _aramaAlani(),
        if (oneCikan != null && _arama.isEmpty && secili == null) ...[
          const SizedBox(height: 14),
          _OneCikanKart(nokta: oneCikan.nokta, mesafe: oneCikan.mesafe),
        ],
        const SizedBox(height: 14),
        _konumKarti(),
        const SizedBox(height: 12),
        _mesafeKarti(yaricapKm, yaricapListe.length, konumVar: _konum != null),
        if (_arama.isEmpty && secili == null) ...[
          const SizedBox(height: 14),
          _CevremdeSeridi(
            merkezEnlem: merkez.enlem,
            merkezBoylam: merkez.boylam,
            menzilM: yaricapKm * 1000,
            noktalar: widget.depo.noktalar,
          ),
        ],
        if (kategoriler.length > 1) ...[
          const SizedBox(height: 12),
          _kategoriKarti(kategoriler, secili, yaricapListe.length),
        ],
        const SizedBox(height: 12),
        _haritaCagrisi(),
        const SizedBox(height: 18),
        Row(
          children: [
            Expanded(
              child: Text('Yakındaki noktalar',
                  style: TextStyle(
                      fontFamily: mvBaslikFont,
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                      color: context.r.baslik)),
            ),
            Text(
                secili == null && _arama.isEmpty
                    ? '${mesafeli.length} nokta'
                    : '${mesafeli.length} / ${yaricapListe.length} nokta',
                style: TextStyle(fontSize: 12, color: context.r.soluk)),
          ],
        ),
        const SizedBox(height: 8),
        if (mesafeli.isEmpty)
          MvKart(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Text(
                _arama.isNotEmpty
                    ? 'Aramaya uyan nokta yok. Aramayı temizlemeyi dene.'
                    : secili == null
                        ? 'Bu yarıçapta nokta yok. Mesafeyi artırmayı dene.'
                        : 'Bu kategoride nokta yok. Süzgeci kaldırmayı dene.',
                style: TextStyle(fontSize: 12, color: context.r.soluk),
              ),
            ),
          ),
        for (final s in mesafeli) ...[
          _NoktaKarti(nokta: s.nokta, mesafe: s.mesafe),
          const SizedBox(height: 10),
        ],
      ],
    );
  }

  bool _aramaEslesiyor(Nokta n) {
    if (_arama.isEmpty) return true;
    final q = _arama.toLowerCase();
    return n.ad.toLowerCase().contains(q) ||
        (n.donem ?? '').toLowerCase().contains(q) ||
        n.kategori.toLowerCase().contains(q) ||
        (n.ozet ?? '').toLowerCase().contains(q);
  }

  /// Öne çıkan keşif: fotoğrafı olan ve anlatımı yayında olan ilk nokta;
  /// yoksa fotoğraflı ilk nokta.
  ({Nokta nokta, double mesafe})? _oneCikan(
      List<({Nokta nokta, double mesafe})> liste) {
    for (final s in liste) {
      if (s.nokta.fotograflar.isNotEmpty && s.nokta.yayinaHazir) return s;
    }
    for (final s in liste) {
      if (s.nokta.fotograflar.isNotEmpty) return s;
    }
    return liste.isEmpty ? null : liste.first;
  }

  /// Yarıçap içindeki kategoriler, çoktan aza sıralı.
  List<String> _kategoriler(List<({Nokta nokta, double mesafe})> liste) =>
      kategoriler(liste.map((s) => s.nokta).toList(growable: false));

  Widget _aramaAlani() {
    return TextField(
      controller: _aramaDenetleyici,
      onChanged: (v) => setState(() => _arama = v.trim()),
      textInputAction: TextInputAction.search,
      style: TextStyle(fontSize: 14, color: context.r.murekkep),
      decoration: InputDecoration(
        hintText: 'Yakınındaki tarihî yerleri veya bir hikâyeyi ara',
        hintStyle: TextStyle(fontSize: 13, color: context.r.soluk),
        prefixIcon: Icon(Icons.search, color: context.r.yosun, size: 20),
        suffixIcon: _arama.isEmpty
            ? null
            : IconButton(
                icon: Icon(Icons.close, size: 18, color: context.r.soluk),
                tooltip: 'Aramayı temizle',
                onPressed: () {
                  _aramaDenetleyici.clear();
                  setState(() => _arama = '');
                },
              ),
        filled: true,
        fillColor: context.r.yuzey,
        isDense: true,
        contentPadding:
            const EdgeInsets.symmetric(horizontal: 12, vertical: 14),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide(color: context.r.cizgi),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide(color: context.r.cizgi),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide(color: context.r.orman, width: 1.4),
        ),
      ),
    );
  }

  Widget _haritaCagrisi() {
    return MvKart(
      child: InkWell(
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute(
              builder: (_) => Scaffold(
                    appBar: AppBar(title: const Text('Harita')),
                    body: HaritaEkrani(noktalar: widget.depo.noktalar),
                  )),
        ),
        child: Padding(
          padding: EdgeInsets.symmetric(horizontal: 14, vertical: 14),
          child: Row(
            children: [
              Icon(Icons.map_outlined, color: context.r.yosun, size: 20),
              SizedBox(width: 10),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Haritada keşfet',
                        style: TextStyle(
                            fontFamily: mvBaslikFont,
                            fontSize: 14,
                            fontWeight: FontWeight.w600,
                            color: context.r.baslik)),
                    SizedBox(height: 2),
                    Text('Yakındaki noktaları harita üzerinde gör',
                        style: TextStyle(fontSize: 11, color: context.r.soluk)),
                  ],
                ),
              ),
              Icon(Icons.chevron_right, color: context.r.soluk, size: 20),
            ],
          ),
        ),
      ),
    );
  }

  Widget _kategoriKarti(List<String> kategoriler, String? secili, int toplam) {
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Expanded(
                  child: MvKartBasligi(
                      ikon: Icons.filter_alt_outlined, baslik: 'Kategori'),
                ),
                if (secili != null)
                  TextButton(
                    onPressed: () => setState(() => _kategori = null),
                    style: TextButton.styleFrom(
                      padding: EdgeInsets.zero,
                      minimumSize: const Size(0, 28),
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                    ),
                    child: const Text('Temizle',
                        style: TextStyle(fontSize: 12)),
                  ),
              ],
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (final k in kategoriler)
                  ChoiceChip(
                    label: Text(k),
                    selected: k == secili,
                    onSelected: (sec) =>
                        setState(() => _kategori = sec ? k : null),
                  ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              'Yalnız bu yarıçaptaki $toplam noktanın kategorileri listelenir.',
              style: TextStyle(fontSize: 11, color: context.r.soluk),
            ),
          ],
        ),
      ),
    );
  }

  Widget _mesafeKarti(double yaricapKm, int adet, {bool konumVar = false}) {
    final etiket = yaricapKm < 1
        ? '${(yaricapKm * 1000).round()} m'
        : '${yaricapKm.round()} km';
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 12, 14, 6),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Expanded(
                  child: MvKartBasligi(
                      ikon: Icons.straighten, baslik: 'Listeleme yarıçapı'),
                ),
                const SizedBox(width: 8),
                Text(etiket,
                    style: TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                        color: context.r.orman)),
              ],
            ),
            Slider(
              value: _kademe.toDouble(),
              min: 0,
              max: (_kademeler.length - 1).toDouble(),
              divisions: _kademeler.length - 1,
              label: etiket,
              onChanged: (v) {
                final yeni = v.round();
                setState(() => _kademe = yeni);
                // Harita ve pusula aynı yarıçapı kullansın.
                widget.onYaricap?.call(_kademeler[yeni] * 1000);
              },
            ),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                for (var i = 0; i < _kademeler.length; i++)
                  Text(
                    _kademeler[i] < 1
                        ? '${(_kademeler[i] * 1000).round()} m'
                        : '${_kademeler[i].round()} km',
                    style: TextStyle(
                      fontSize: 10,
                      color: i == _kademe ? context.r.orman : context.r.soluk,
                      fontWeight:
                          i == _kademe ? FontWeight.w700 : FontWeight.w400,
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              konumVar
                  ? 'Konumuna göre süzülüyor. Yalnız listeyi süzer; yaklaşma '
                      'bildirimi noktanın kendi yarıçapıyla çalışır.'
                  : 'Ankara Kale merkezine göre süzülüyor. Konumu açınca kendi '
                      'konumuna göre süzülür.',
              style: TextStyle(fontSize: 11, color: context.r.soluk),
            ),
          ],
        ),
      ),
    );
  }

  Widget _konumKarti() {
    final acik = _izleyici.calisiyor && _durum == KonumDurumu.izinli;
    final (baslik, aciklama, ikon) = switch (_durum) {
      KonumDurumu.izinli when acik => (
          'Konum açık',
          _konum == null
              ? 'Konum bekleniyor…'
              : 'Doğruluk ±${_konum!.accuracy.round()} m · yaklaştığın noktada '
                  'bildirim alacaksın. Takibi istediğin an kapatabilirsin.',
          Icons.my_location,
        ),
      KonumDurumu.kaliciRed => (
          'Konum izni kapalı',
          'İzin sistem ayarlarından kalıcı olarak reddedildi. Ayarlardan açman gerekiyor.',
          Icons.location_disabled_outlined,
        ),
      KonumDurumu.servisKapali => (
          'Konum servisi kapalı',
          'Telefonun konum servisi kapalı. Açmadan yaklaşma bildirimi çalışmaz.',
          Icons.location_off_outlined,
        ),
      _ => (
          'Konum kapalı',
          'Şimdilik Ankara Kale merkezine göre sıralanıyor. Açınca yaklaşma bildirimi gelir.',
          Icons.location_off_outlined,
        ),
    };

    return MvKart(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Row(
          children: [
            Icon(ikon, color: acik ? context.r.yosun : context.r.soluk, size: 20),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(baslik,
                      style: TextStyle(
                          fontFamily: mvBaslikFont,
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                          color: context.r.baslik)),
                  const SizedBox(height: 2),
                  Text(aciklama,
                      style:
                          TextStyle(fontSize: 12, color: context.r.soluk)),
                ],
              ),
            ),
            TextButton(
              onPressed: _mesgul ? null : _acKapat,
              child: Text(_mesgul ? '…' : (acik ? 'Kapat' : 'Aç')),
            ),
          ],
        ),
      ),
    );
  }
}

/// Öne çıkan keşif: geniş fotoğraf, ad, kısa tanıtım, mesafe.
class _OneCikanKart extends StatelessWidget {
  const _OneCikanKart({required this.nokta, required this.mesafe});
  final Nokta nokta;
  final double mesafe;

  @override
  Widget build(BuildContext context) {
    final m = mesafe < 1000
        ? '${mesafe.round()} m'
        : '${(mesafe / 1000).toStringAsFixed(1)} km';
    final foto = nokta.fotograflar.isEmpty ? null : nokta.fotograflar.first;
    return MvKart(
      child: InkWell(
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute(builder: (_) => NoktaDetay(nokta: nokta)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (foto != null)
              Image.network(
                foto.kucukAdres,
                height: 168,
                width: double.infinity,
                fit: BoxFit.cover,
                errorBuilder: (_, __, ___) => Container(
                  height: 168,
                  color: context.r.cizgi,
                  alignment: Alignment.center,
                  child: Icon(Icons.broken_image_outlined,
                      color: context.r.soluk, size: 24),
                ),
              ),
            Padding(
              padding: const EdgeInsets.fromLTRB(14, 12, 14, 14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 8, vertical: 3),
                        decoration: BoxDecoration(
                          color: context.r.kehribar,
                          borderRadius: BorderRadius.circular(6),
                        ),
                        child: Text('Öne çıkan keşif',
                            style: TextStyle(
                                fontSize: 10,
                                fontWeight: FontWeight.w700,
                                color: context.r.murekkep)),
                      ),
                      const Spacer(),
                      Text(m,
                          style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w700,
                              color: context.r.orman)),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(nokta.ad,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                          fontFamily: mvBaslikFont,
                          fontSize: 19,
                          fontWeight: FontWeight.w600,
                          color: context.r.baslik)),
                  const SizedBox(height: 5),
                  Text(
                    nokta.ozet ??
                        [nokta.donem, nokta.kategori]
                            .whereType<String>()
                            .join(' · '),
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                        fontSize: 12.5, height: 1.45, color: context.r.soluk),
                  ),
                  if (foto != null && foto.kunye.isNotEmpty) ...[
                    const SizedBox(height: 6),
                    Text('Fotoğraf: ${foto.kunye}',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                            fontSize: 9.5, color: context.r.soluk)),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _NoktaKarti extends StatelessWidget {
  const _NoktaKarti({required this.nokta, required this.mesafe});
  final Nokta nokta;
  final double mesafe;

  @override
  Widget build(BuildContext context) {
    final m = mesafe < 1000
        ? '${mesafe.round()} m'
        : '${(mesafe / 1000).toStringAsFixed(1)} km';
    return MvKart(
      child: InkWell(
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute(builder: (_) => NoktaDetay(nokta: nokta)),
        ),
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Row(
            children: [
              Container(
                width: 44,
                height: 44,
                decoration: BoxDecoration(
                  color: context.r.kagit,
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: context.r.cizgi),
                ),
                child: Icon(_kategoriIkonu(nokta.kategori), color: context.r.yosun),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(nokta.ad,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                            fontFamily: mvBaslikFont,
                            fontSize: 15,
                            fontWeight: FontWeight.w600,
                            color: context.r.baslik)),
                    const SizedBox(height: 3),
                    Text(
                      [nokta.donem, nokta.kategori]
                          .whereType<String>()
                          .join(' · '),
                      style: TextStyle(fontSize: 12, color: context.r.soluk),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 8),
              Column(
                crossAxisAlignment: CrossAxisAlignment.end,
                children: [
                  Text(m,
                      style: TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                          color: context.r.orman)),
                  if (!nokta.yayinaHazir)
                    Padding(
                      padding: EdgeInsets.only(top: 4),
                      child: Text('kaynak doğrulanmalı',
                          style: TextStyle(
                              fontSize: 10, color: context.r.kiremit)),
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  IconData _kategoriIkonu(String k) {
    switch (k) {
      case 'cami':
        return Icons.mosque_outlined;
      case 'muze':
        return Icons.museum_outlined;
      case 'kale':
        return Icons.castle_outlined;
      case 'hamam':
        return Icons.hot_tub_outlined;
      case 'antik':
        return Icons.account_balance_outlined;
      case 'han':
        return Icons.storefront_outlined;
      case 'meydan':
        return Icons.location_city_outlined;
      case 'park':
        return Icons.park_outlined;
      case 'cadde':
        return Icons.add_road_outlined;
      case 'kutuphane':
        return Icons.local_library_outlined;
      default:
        return Icons.place_outlined;
    }
  }
}

/// "Çevremde" şeridi — mesafe + doğrulama + içerik zenginliği tek skorda.
///
/// Yatay kaydırılır; her kart nokta adını, mesafeyi, doğrulama etiketini ve
/// skorun nedeni olan içerik işaretlerini taşır. Skor sayısı gösterilmez:
/// kullanıcıya "0,72" demek bir şey anlatmaz, "sesli anlatım · 4 bölüm"
/// anlatır.
class _CevremdeSeridi extends StatelessWidget {
  const _CevremdeSeridi({
    required this.merkezEnlem,
    required this.merkezBoylam,
    required this.menzilM,
    required this.noktalar,
  });

  final double merkezEnlem;
  final double merkezBoylam;
  final double menzilM;
  final List<Nokta> noktalar;

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final sirali = cevremdeSirala(
      merkezEnlem,
      merkezBoylam,
      noktalar,
      menzilM: menzilM,
    );
    if (sirali.isEmpty) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(Icons.explore_outlined, size: 16, color: r.yosun),
            const SizedBox(width: 8),
            Text('Çevremde',
                style: TextStyle(
                    fontFamily: mvBaslikFont,
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                    color: r.baslik)),
            const Spacer(),
            Text('${sirali.length} nokta',
                style: TextStyle(fontSize: 11, color: r.soluk)),
          ],
        ),
        const SizedBox(height: 4),
        Text(
          'Mesafe, doğrulama ve içerik zenginliği birlikte sıralanır.',
          style: TextStyle(fontSize: 11, color: r.soluk),
        ),
        const SizedBox(height: 10),
        SizedBox(
          height: 196,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            itemCount: sirali.length,
            separatorBuilder: (_, __) => const SizedBox(width: 10),
            itemBuilder: (_, i) => _CevremdeKarti(sonuc: sirali[i]),
          ),
        ),
      ],
    );
  }
}

class _CevremdeKarti extends StatelessWidget {
  const _CevremdeKarti({required this.sonuc});

  final CevremdeSonuc sonuc;

  @override
  Widget build(BuildContext context) {
    final r = context.r;
    final n = sonuc.nokta;
    final foto = n.fotograflar.isEmpty ? null : n.fotograflar.first;
    final isaretler = <String>[
      if ((n.anlatimSuresiSn ?? 0) > 0) 'Sesli anlatım',
      if (n.bolumluSes) '${n.bolumler.length} bölüm',
      if (n.disIcerik.isNotEmpty) 'Dış içerik',
      if (n.youtube.isNotEmpty) 'Video',
    ];
    return SizedBox(
      width: 208,
      child: MvKart(
        child: InkWell(
          onTap: () => Navigator.of(context).push(
            MaterialPageRoute(builder: (_) => NoktaDetay(nokta: n)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              ClipRRect(
                borderRadius:
                    const BorderRadius.vertical(top: Radius.circular(10)),
                child: foto == null
                    ? Container(
                        height: 88,
                        width: double.infinity,
                        color: r.yuzey,
                        alignment: Alignment.center,
                        child: Icon(Icons.photo_outlined,
                            size: 22, color: r.cizgi),
                      )
                    : Image.network(
                        foto.kucukAdres,
                        height: 88,
                        width: double.infinity,
                        fit: BoxFit.cover,
                        errorBuilder: (_, __, ___) => Container(
                          height: 88,
                          color: r.yuzey,
                          alignment: Alignment.center,
                          child: Icon(Icons.broken_image_outlined,
                              size: 20, color: r.soluk),
                        ),
                      ),
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(10, 8, 10, 10),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      n.ad,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                          fontFamily: mvBaslikFont,
                          fontSize: 12.5,
                          height: 1.25,
                          fontWeight: FontWeight.w600,
                          color: r.baslik),
                    ),
                    const SizedBox(height: 4),
                    Row(
                      children: [
                        Icon(Icons.near_me_outlined,
                            size: 12, color: r.yosun),
                        const SizedBox(width: 4),
                        Text(sonuc.mesafeEtiketi,
                            style: TextStyle(
                                fontSize: 11,
                                fontWeight: FontWeight.w600,
                                color: r.yosun)),
                      ],
                    ),
                    const SizedBox(height: 6),
                    DogrulamaEtiketi(
                        seviye: n.dogrulamaSeviyesi, aciklamaGoster: false),
                    if (isaretler.isNotEmpty) ...[
                      const SizedBox(height: 6),
                      Text(
                        isaretler.join(' · '),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(fontSize: 10, color: r.soluk),
                      ),
                    ],
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// Hikâyeler sekmesi: sesli anlatımı onaylanmış noktalar, süresiyle.
class _HikayelerSekmesi extends StatelessWidget {
  const _HikayelerSekmesi({required this.depo});
  final NoktaDeposu depo;

  static String _sure(int sn) => '${sn ~/ 60}:${(sn % 60).toString().padLeft(2, '0')}';

  @override
  Widget build(BuildContext context) {
    final sesli = depo.noktalar.where((n) => n.sesliAnlatim != null).toList()
      ..sort((a, b) => a.ad.compareTo(b.ad));
    final toplamSn = sesli.fold<int>(
        0, (t, n) => t + (n.anlatimSuresiSn ?? 0));
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 24),
      children: [
        MvKart(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Sesli hikâyeler',
                    style: TextStyle(
                        fontFamily: mvBaslikFont,
                        fontSize: 17,
                        fontWeight: FontWeight.w600,
                        color: context.r.baslik)),
                const SizedBox(height: 6),
                Text(
                  sesli.isEmpty
                      ? 'Onaylanmış sesli anlatım yok.'
                      : '${sesli.length} noktada onaylı anlatım · '
                          'toplam ${_sure(toplamSn)}',
                  style: TextStyle(fontSize: 12, color: context.r.soluk),
                ),
                const SizedBox(height: 4),
                Text(
                  'Ses, noktanın özet ve açıklama metninden üretilir; '
                  'metin değişirse yeniden üretilir.',
                  style: TextStyle(fontSize: 11, color: context.r.soluk),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),
        for (final n in sesli) ...[
          MvKart(
            child: InkWell(
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute(builder: (_) => NoktaDetay(nokta: n)),
              ),
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Row(
                  children: [
                    Icon(Icons.headphones, color: context.r.yosun, size: 20),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(n.ad,
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(
                                  fontFamily: mvBaslikFont,
                                  fontSize: 15,
                                  fontWeight: FontWeight.w600,
                                  color: context.r.baslik)),
                          const SizedBox(height: 3),
                          Text(
                            [
                              n.donem,
                              n.kategori,
                              if (n.anlatimSuresiSn != null)
                                _sure(n.anlatimSuresiSn!),
                            ].whereType<String>().join(' · '),
                            style: TextStyle(
                                fontSize: 12, color: context.r.soluk),
                          ),
                        ],
                      ),
                    ),
                    Icon(Icons.chevron_right,
                        color: context.r.soluk, size: 20),
                  ],
                ),
              ),
            ),
          ),
          const SizedBox(height: 10),
        ],
      ],
    );
  }
}

class _ProfilSekmesi extends StatelessWidget {
  const _ProfilSekmesi({required this.depo});
  final NoktaDeposu depo;

  /// Verinin nereden geldiğini tek satırda söyler.
  String get _kaynakMetni => switch (depo.kaynak) {
        'sunucu' => 'Sunucudan alındı',
        'onbellek' => 'Cihaz önbelleğinden',
        'gomulu' => 'Gömülü veri seti (çevrimdışı)',
        _ => 'Yüklenmedi',
      };

  @override
  Widget build(BuildContext context) {
    final yayinda = depo.noktalar.where((n) => n.yayinaHazir).length;
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 24),
      children: [
        MvKart(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('I Like History',
                    style: TextStyle(
                        fontFamily: mvLogoFont,
                        fontSize: 26,
                        fontWeight: FontWeight.w600,
                        color: context.r.baslik)),
                const SizedBox(height: 4),
                Text('Geçtiğin her yerin bir hikâyesi var.',
                    style: TextStyle(fontSize: 12, color: context.r.soluk)),
                const SizedBox(height: 14),
                Text('Pilot: Ankara · ${depo.noktalar.length} nokta · '
                    '${depo.noktalar.where((n) => n.sesliAnlatim != null).length} sesli anlatım',
                    style: TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w600,
                        color: context.r.murekkep)),
                const SizedBox(height: 6),
                Text(
                  'Çankaya ve Altındağ. $yayinda noktanın anlatımı yayında; '
                  'kalanı kaynak doğrulanmalı durumunda. Koordinat ve kaynak '
                  'tamamlanmadan içerik yayımlanmaz.',
                  style: TextStyle(
                      fontSize: 12, height: 1.45, color: context.r.soluk),
                ),
                const SizedBox(height: 10),
                Text('Veri: $_kaynakMetni',
                    style: TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: context.r.yosun)),
                if (depo.agHatasi != null)
                  Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: Text('Sunucuya ulaşılamadı: ${depo.agHatasi}',
                        style: TextStyle(
                            fontSize: 11, color: context.r.soluk)),
                  ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),
        const _GorunumKarti(),
        const SizedBox(height: 12),
        MvKart(
          child: Padding(
            padding: EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Gizlilik',
                    style: TextStyle(
                        fontFamily: mvBaslikFont,
                        fontSize: 15,
                        fontWeight: FontWeight.w600,
                        color: context.r.baslik)),
                SizedBox(height: 6),
                Text(
                  'Konum yalnız cihazda değerlendirilir. Takip istediğin an '
                  'kapatılabilir; gereksiz konum geçmişi tutulmaz.',
                  style: TextStyle(
                      fontSize: 12, height: 1.45, color: context.r.soluk),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

/// Görünüm kartı — açık/koyu tema seçimi.
///
/// Seçim `shared_preferences`'a yazılır (`tema_modu_v1`); uygulama açılırken
/// `mvTemaModuYukle()` okur. Koyu palet ölçülmüştür: kâğıt 12,36:1,
/// soluk 6,92:1, kehribar 6,54:1, yosun 6,83:1, kiremit 5,50:1.
class _GorunumKarti extends StatelessWidget {
  const _GorunumKarti();

  @override
  Widget build(BuildContext context) {
    final koyu = Theme.of(context).brightness == Brightness.dark;
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(koyu ? Icons.dark_mode_outlined : Icons.light_mode_outlined,
                    size: 18, color: context.r.yosun),
                const SizedBox(width: 8),
                Expanded(
                  child: Text('Görünüm',
                      style: TextStyle(
                          fontFamily: mvBaslikFont,
                          fontSize: 15,
                          fontWeight: FontWeight.w600,
                          color: context.r.baslik)),
                ),
                Switch(
                  value: koyu,
                  onChanged: (deger) => mvTemaModuAyarla(
                      deger ? ThemeMode.dark : ThemeMode.light),
                ),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              koyu
                  ? 'Gece modu açık. Koyu zemin gece ve iç mekânda gözü yormaz; '
                      'vurgu rengi kehribar kalır.'
                  : 'Gece modu kapalı. Koyu zemin gece ve iç mekânda gözü '
                      'yormaz; seçim cihazda saklanır.',
              style: TextStyle(
                  fontSize: 12, height: 1.45, color: context.r.soluk),
            ),
          ],
        ),
      ),
    );
  }
}
