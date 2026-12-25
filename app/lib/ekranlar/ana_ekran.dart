import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../servisler/mesafe.dart';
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
  final _depo = NoktaDeposu();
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
        return const _HakkindaSekmesi();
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
  bool _konumVar = false;

  @override
  Widget build(BuildContext context) {
    final liste = widget.depo.yakindakiler(
      _varsayilanEnlem,
      _varsayilanBoylam,
      limit: 15,
    );
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
      children: [
        _konumKarti(),
        const SizedBox(height: 16),
        Row(
          children: [
            const Text('Yakındaki noktalar',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const Spacer(),
            Text('${liste.length} nokta',
                style: const TextStyle(fontSize: 12, color: mvMetinSoluk)),
          ],
        ),
        const SizedBox(height: 8),
        for (final s in liste) ...[
          _NoktaKarti(nokta: s.nokta, mesafe: s.mesafe),
          const SizedBox(height: 10),
        ],
      ],
    );
  }

  Widget _konumKarti() {
    return MvKart(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Row(
          children: [
            Icon(_konumVar ? Icons.my_location : Icons.location_off_outlined,
                color: _konumVar ? mvAltin : mvMetinSoluk),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    _konumVar ? 'Konum açık' : 'Konum kapalı',
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
                  const SizedBox(height: 2),
                  Text(
                    _konumVar
                        ? 'Yaklaştığın noktada bildirim alacaksın.'
                        : 'Şimdilik Ankara Kale merkezine göre sıralanıyor.',
                    style: const TextStyle(fontSize: 12, color: mvMetinSoluk),
                  ),
                ],
              ),
            ),
            TextButton(
              onPressed: () => setState(() => _konumVar = !_konumVar),
              child: Text(_konumVar ? 'Kapat' : 'Aç'),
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
  const _HakkindaSekmesi();

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
      children: const [
        MvKart(
          child: Padding(
            padding: EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('I Like History',
                    style:
                        TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
                SizedBox(height: 6),
                Text('Konum tabanlı tarih ve kültür keşif uygulaması.',
                    style: TextStyle(color: mvMetinSoluk)),
                SizedBox(height: 14),
                Text('Pilot: Ankara · 15 nokta · yalnız Türkçe',
                    style: TextStyle(fontWeight: FontWeight.w600)),
                SizedBox(height: 6),
                Text(
                  'Kale – Ulus – Hamamönü aksı. Noktalar kaynak doğrulanmalı '
                  'durumunda; koordinat ve kaynak tamamlanmadan içerik '
                  'yayımlanmaz.',
                  style: TextStyle(fontSize: 12, color: mvMetinSoluk),
                ),
              ],
            ),
          ),
        ),
        SizedBox(height: 12),
        MvKart(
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
