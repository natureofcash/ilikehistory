// Kategori süzgecinin saf mantık testleri.
//
// Widget kurulmadan çalışır: süzgeç davranışı arayüzden bağımsız doğrulanır.

import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';

import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/servisler/kategori.dart';
import 'package:ilikehistory/servisler/nokta_deposu.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late List<Nokta> noktalar;

  setUpAll(() async {
    final metin = await rootBundle.loadString('assets/data/noktalar.json');
    final veri = jsonDecode(metin) as Map<String, dynamic>;
    noktalar = (veri['noktalar'] as List<dynamic>)
        .map((e) => Nokta.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList(growable: false);
  });

  test('kategoriler çoktan aza sıralı', () {
    final depo = NoktaDeposu(baslangic: noktalar);
    final yakin = depo
        .yaricapIcinde(39.9417, 32.8644, 1000, limit: 500)
        .map((s) => s.nokta)
        .toList(growable: false);
    final adlar = kategoriler(yakin);
    // 1 km içinde en çok nokta müzede (17), sonra konak (15).
    expect(adlar.first, 'muze');
    expect(adlar.length, greaterThan(5));
    // Sıra bozulmuyor: her kategori bir sonrakinden az değil.
    for (var i = 1; i < adlar.length; i++) {
      final onceki =
          yakin.where((n) => n.kategori == adlar[i - 1]).length;
      final simdiki = yakin.where((n) => n.kategori == adlar[i]).length;
      expect(onceki >= simdiki, isTrue,
          reason: '${adlar[i - 1]} ($onceki) < ${adlar[i]} ($simdiki)');
    }
  });

  test('kategoriye göre süzme sayıyı daraltır', () {
    final depo = NoktaDeposu(baslangic: noktalar);
    final yakin = depo
        .yaricapIcinde(39.9417, 32.8644, 1000, limit: 500)
        .map((s) => s.nokta)
        .toList(growable: false);
    final suzulmus = kategoriyeGore(yakin, 'cami');
    expect(suzulmus.length, lessThan(yakin.length));
    expect(suzulmus.every((n) => n.kategori == 'cami'), isTrue);
    expect(suzulmus.length, yakin.where((n) => n.kategori == 'cami').length);
  });

  test('null kategori listeyi değiştirmez', () {
    final depo = NoktaDeposu(baslangic: noktalar);
    final yakin = depo
        .yaricapIcinde(39.9417, 32.8644, 1000, limit: 500)
        .map((s) => s.nokta)
        .toList(growable: false);
    expect(kategoriyeGore(yakin, null).length, yakin.length);
  });

  test('geçersiz kategori süzgeci kaldırır', () {
    final adlar = ['muze', 'cami', 'kale'];
    expect(gecerliKategori(adlar, 'cami'), 'cami');
    expect(gecerliKategori(adlar, 'hamam'), isNull);
    expect(gecerliKategori(adlar, null), isNull);
  });

  test('yarıçap büyüyünce kategori sayısı azalmaz', () {
    final depo = NoktaDeposu(baslangic: noktalar);
    List<String> adlar(double m) => kategoriler(depo
        .yaricapIcinde(39.9417, 32.8644, m, limit: 500)
        .map((s) => s.nokta)
        .toList(growable: false));
    final dar = adlar(500);
    final orta = adlar(1000);
    final genis = adlar(5000);
    expect(orta.length, greaterThanOrEqualTo(dar.length));
    expect(genis.length, greaterThanOrEqualTo(orta.length));
    expect(dar.every(orta.contains), isTrue);
    expect(orta.every(genis.contains), isTrue);
  });
}
