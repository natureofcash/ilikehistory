import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../servisler/bildirim.dart';
import '../servisler/kategori.dart';
import '../servisler/konum_izleyici.dart';
import '../servisler/nokta_deposu.dart';
import '../tema.dart';
import 'harita_ekrani.dart';
import 'nokta_detay.dart';

/// Uygulamanın ana kabuğu: üç sekme — Yakınımda, Harita, Hakkında.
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

  @override
  void initState() {
    super.initState();
    _baslat();
  }

  Future<void> _baslat() async {
    try {
      await _depo.yukle();
      if (!mounted) return;
      setState(() => _yukleniyor = false);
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
        title: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('I Like History',
                style: TextStyle(fontWeight: FontWeight.w700, fontSize: 18)),
            Text('Geçtiğin her yerin bir hikâyesi var',
                style: TextStyle(fontSize: 11, color: mvMetinSoluk)),
          ],
        ),
      ),
      body: _govde(),
      bottomNavigationBar: NavigationBar(
        backgroundColor: mvLacivertAcik,
        indicatorColor: mvAltin.withOpacity(0.22),
        selectedIndex: _sekme,
        onDestinationSelected: (i) => setState(() => _sekme = i),
        destinations: const [
          NavigationDestination(
              icon: Icon(Icons.near_me_outlined), label: 'Yakınımda'),
          NavigationDestination(icon: Icon(Icons.map_outlined), label: 'Harita'),
          NavigationDestination(
              icon: Icon(Icons.info_outline), label: 'Hakkında'),
        ],
      ),
    );
  }

  Widget _govde() {
    if (_yukleniyor) {
      return const Center(child: CircularProgressIndicator(color: mvAltin));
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
      case 0:
        return _YakinimdaSekmesi(depo: _depo);
      case 1:
        return HaritaEkrani(noktalar: _depo.noktalar);
      default:
        return _HakkindaSekmesi(depo: _depo);
    }
  }
}

class _YakinimdaSekmesi extends StatefulWidget {
  const _YakinimdaSekmesi({required this.depo});
  final NoktaDeposu depo;

  @override
  State<_YakinimdaSekmesi> createState() => _YakinimdaSekmesiState();
}

class _YakinimdaSekmesiState extends State<_YakinimdaSekmesi> {
  // Konum izni verilene kadar Ankara Kale merkezi kullanılır; ekranda yazar.
  static const _varsayilanEnlem = 39.9417;
  static const _varsayilanBoylam = 32.8644;

  /// Kademeli listeleme yarıçapı (km). Yalnız listeyi süzer; bildirim
  /// yarıçapı noktanın kendi alanından gelir ve bundan bağımsızdır.
  static const _kademeler = <double>[0.5, 1, 5, 25, 100];
  int _kademe = 1; // 1 km

  /// Seçili kategori; null ise süzgeç yok.
  String? _kategori;

  late final KonumIzleyici _izleyici = KonumIzleyici(
    depo: widget.depo,
    bildirim: BildirimServisi(),
  );
  KonumDurumu _durum = KonumDurumu.izinYok;
  bool _mesgul = false;

  @override
  void initState() {
    super.initState();
    _durumuOku();
  }

  @override
  void dispose() {
    _izleyici.durdur();
    super.dispose();
  }

  Future<void> _durumuOku() async {
    final d = await _izleyici.izinDurumu();
    if (!mounted) return;
    setState(() => _durum = d);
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
    final yaricapListe = widget.depo.yaricapIcinde(
      _varsayilanEnlem,
      _varsayilanBoylam,
      yaricapKm * 1000,
      limit: 200,
    );
    final kategoriler = _kategoriler(yaricapListe);
    // Yarıçap değişince seçili kategori listeden düşebilir; o zaman süzgeç kalkar.
    final secili = gecerliKategori(kategoriler, _kategori);
    final mesafeli = <({Nokta nokta, double mesafe})>[
      for (final s in yaricapListe)
        if (secili == null || s.nokta.kategori == secili) s,
    ];
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
      children: [
        _konumKarti(),
        const SizedBox(height: 12),
        _mesafeKarti(yaricapKm, yaricapListe.length),
        if (kategoriler.length > 1) ...[
          const SizedBox(height: 12),
          _kategoriKarti(kategoriler, secili, yaricapListe.length),
        ],
        const SizedBox(height: 16),
        Row(
          children: [
            const Text('Yakındaki noktalar',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const Spacer(),
            Text(
                secili == null
                    ? '${mesafeli.length} nokta'
                    : '${mesafeli.length} / ${yaricapListe.length} nokta',
                style: const TextStyle(fontSize: 12, color: mvMetinSoluk)),
          ],
        ),
        const SizedBox(height: 8),
        if (mesafeli.isEmpty)
          MvKart(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Text(
                secili == null
                    ? 'Bu yarıçapta nokta yok. Mesafeyi artırmayı dene.'
                    : 'Bu kategoride nokta yok. Süzgeci kaldırmayı dene.',
                style: const TextStyle(fontSize: 12, color: mvMetinSoluk),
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

  /// Yarıçap içindeki kategoriler, çoktan aza sıralı.
  List<String> _kategoriler(List<({Nokta nokta, double mesafe})> liste) =>
      kategoriler(liste.map((s) => s.nokta).toList(growable: false));

  Widget _kategoriKarti(List<String> kategoriler, String? secili, int toplam) {
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.filter_alt_outlined,
                    size: 18, color: mvAltin),
                const SizedBox(width: 8),
                const Text('Kategori',
                    style: TextStyle(fontWeight: FontWeight.w600)),
                const Spacer(),
                if (secili != null)
                  TextButton(
                    onPressed: () => setState(() => _kategori = null),
                    style: TextButton.styleFrom(
                      foregroundColor: mvAltin,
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
                    label: Text(k, style: const TextStyle(fontSize: 12)),
                    selected: k == secili,
                    onSelected: (sec) =>
                        setState(() => _kategori = sec ? k : null),
                    selectedColor: mvAltin.withOpacity(0.22),
                    backgroundColor: mvLacivertAcik,
                    side: BorderSide(
                        color: k == secili ? mvAltin : Colors.white24),
                    labelStyle: TextStyle(
                      color: k == secili ? mvAltin : null,
                      fontWeight:
                          k == secili ? FontWeight.w700 : FontWeight.w400,
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              'Yalnız bu yarıçaptaki $toplam noktanın kategorileri listelenir.',
              style: const TextStyle(fontSize: 11, color: mvMetinSoluk),
            ),
          ],
        ),
      ),
    );
  }

  Widget _mesafeKarti(double yaricapKm, int adet) {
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
                const Icon(Icons.straighten, size: 18, color: mvAltin),
                const SizedBox(width: 8),
                const Expanded(
                  child: Text('Listeleme yarıçapı',
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(fontWeight: FontWeight.w600)),
                ),
                const SizedBox(width: 8),
                Text(etiket,
                    style: const TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                        color: mvAltin)),
              ],
            ),
            Slider(
              value: _kademe.toDouble(),
              min: 0,
              max: (_kademeler.length - 1).toDouble(),
              divisions: _kademeler.length - 1,
              activeColor: mvAltin,
              label: etiket,
              onChanged: (v) => setState(() => _kademe = v.round()),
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
                      color: i == _kademe ? mvAltin : mvMetinSoluk,
                      fontWeight:
                          i == _kademe ? FontWeight.w700 : FontWeight.w400,
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              'Yalnız listeyi süzer. Yaklaşma bildirimi noktanın kendi '
              'yarıçapıyla çalışır, bu ayardan etkilenmez.',
              style: const TextStyle(fontSize: 11, color: mvMetinSoluk),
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
          'Yaklaştığın noktada bildirim alacaksın. Takibi istediğin an kapatabilirsin.',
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
            Icon(ikon, color: acik ? mvAltin : mvMetinSoluk),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(baslik,
                      style: const TextStyle(fontWeight: FontWeight.w600)),
                  const SizedBox(height: 2),
                  Text(aciklama,
                      style:
                          const TextStyle(fontSize: 12, color: mvMetinSoluk)),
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
        borderRadius: BorderRadius.circular(14),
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
                  color: mvAltin.withOpacity(0.14),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Icon(_kategoriIkonu(nokta.kategori), color: mvAltin),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(nokta.ad,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontWeight: FontWeight.w600)),
                    const SizedBox(height: 3),
                    Text(
                      [nokta.donem, nokta.kategori].whereType<String>().join(' · '),
                      style: const TextStyle(fontSize: 12, color: mvMetinSoluk),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 8),
              Column(
                crossAxisAlignment: CrossAxisAlignment.end,
                children: [
                  Text(m,
                      style: const TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                          color: mvAltin)),
                  if (!nokta.yayinaHazir)
                    const Padding(
                      padding: EdgeInsets.only(top: 4),
                      child: Text('kaynak doğrulanmalı',
                          style: TextStyle(fontSize: 10, color: mvMetinSoluk)),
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
      default:
        return Icons.place_outlined;
    }
  }
}

class _HakkindaSekmesi extends StatelessWidget {
  const _HakkindaSekmesi({required this.depo});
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
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
      children: [
        MvKart(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('I Like History',
                    style:
                        TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
                const SizedBox(height: 6),
                const Text('Konum tabanlı tarih ve kültür keşif uygulaması.',
                    style: TextStyle(color: mvMetinSoluk)),
                const SizedBox(height: 14),
                Text('Pilot: Ankara · ${depo.noktalar.length} nokta · yalnız Türkçe',
                    style: const TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 6),
                const Text(
                  'Çankaya ve Altındağ. Noktalar kaynak doğrulanmalı '
                  'durumunda; koordinat ve kaynak tamamlanmadan içerik '
                  'yayımlanmaz.',
                  style: TextStyle(fontSize: 12, color: mvMetinSoluk),
                ),
                const SizedBox(height: 10),
                Text('Veri: $_kaynakMetni',
                    style: const TextStyle(fontSize: 12, color: mvAltin)),
                if (depo.agHatasi != null)
                  Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: Text('Sunucuya ulaşılamadı: ${depo.agHatasi}',
                        style: const TextStyle(
                            fontSize: 11, color: mvMetinSoluk)),
                  ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),
        const MvKart(
          child: Padding(
            padding: EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Gizlilik',
                    style:
                        TextStyle(fontSize: 15, fontWeight: FontWeight.w700)),
                SizedBox(height: 6),
                Text(
                  'Konum yalnız cihazda değerlendirilir. Takip istediğin an '
                  'kapatılabilir; gereksiz konum geçmişi tutulmaz.',
                  style: TextStyle(fontSize: 12, color: mvMetinSoluk),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}
