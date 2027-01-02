import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';

import '../modeller/nokta.dart';
import '../tema.dart';
import '../bilesenler/pusula_karti.dart';
import 'nokta_detay.dart';

/// OpenStreetMap tabanlı harita. API anahtarı gerektirmez.
class HaritaEkrani extends StatelessWidget {
  const HaritaEkrani({
    super.key,
    required this.noktalar,
    this.sabitYon,
    this.menzilM = 3000,
  });
  final List<Nokta> noktalar;

  /// Ekran görüntüsü ve test için sabit pusula yönü; null ise sensör dinlenir.
  final double? sabitYon;

  /// Keşif yarıçapı, metre. Ana ekrandaki seçim buraya geçer; harita ve
  /// pusula aynı değeri kullanır.
  final double menzilM;

  @override
  Widget build(BuildContext context) {
    final merkez = noktalar.isEmpty
        ? const LatLng(39.9417, 32.8644)
        : LatLng(noktalar.first.enlem, noktalar.first.boylam);

    return Stack(
      children: [
        FlutterMap(
          options: MapOptions(initialCenter: merkez, initialZoom: 15.5),
          children: [
            TileLayer(
              urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
              userAgentPackageName: 'com.ilikehistory.app',
            ),
            MarkerLayer(
              markers: [
                for (final n in noktalar)
                  Marker(
                    point: LatLng(n.enlem, n.boylam),
                    width: 36,
                    height: 36,
                    child: GestureDetector(
                      onTap: () => _bilgi(context, n),
                      child: Icon(Icons.place, color: context.r.kiremit, size: 34),
                    ),
                  ),
              ],
            ),
          ],
        ),
        Positioned(
          left: 12,
          right: 12,
          top: 12,
          child: PusulaKarti(
            noktalar: noktalar,
            enlem: merkez.latitude,
            boylam: merkez.longitude,
            menzilM: menzilM,
            baslik: 'Baktığın yöndeki noktalar',
            sabitYon: sabitYon,
            onNokta: (n) => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => NoktaDetay(nokta: n)),
            ),
          ),
        ),
        Positioned(
          left: 12,
          right: 12,
          bottom: 12,
          child: MvKart(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
              child: Row(
                children: [
                  Icon(Icons.place, color: context.r.yosun, size: 18),
                  const SizedBox(width: 8),
                  Text('${noktalar.length} nokta · Ankara',
                      style: const TextStyle(fontSize: 12)),
                  const Spacer(),
                  Text('OpenStreetMap',
                      style: TextStyle(fontSize: 10, color: context.r.soluk)),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }

  void _bilgi(BuildContext context, Nokta n) {
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: context.r.yuzey,
      builder: (_) => Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(n.ad,
                style:
                    const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const SizedBox(height: 6),
            Text([n.donem, n.kategori].whereType<String>().join(' · '),
                style: TextStyle(fontSize: 12, color: context.r.soluk)),
            const SizedBox(height: 12),
            Text(
              n.yayinaHazir
                  ? (n.ozet ?? '')
                  : 'Bu nokta için içerik henüz doğrulanmadı.',
              style: const TextStyle(fontSize: 13),
            ),
          ],
        ),
      ),
    );
  }
}
