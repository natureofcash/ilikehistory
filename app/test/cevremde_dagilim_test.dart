import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/servisler/cevremde.dart';

/// 157 gerçek noktayla "Çevremde" skor dağılımı.
///
/// Gömülü JSON doğrudan okunur (`assets/data/noktalar.json`), test `app/`
/// dizininden çalıştığı için yol göreli. Dağılım `print` ile günlüğe
/// yazılır; `flutter test` bunu gösterir.
///
/// İki merkez ölçülür: **Kale** (39.9417, 32.8644) ve **Kızılay Meydanı**
/// (39.9209927, 32.8540176 — OSM Nominatim'den doğrulandı, 2 Ocak 2027).
void main() {
  late List<Nokta> noktalar;
  late int surum;

  /// Ölçüm merkezleri. Kale pilot bölgenin ağırlık merkezi, Kızılay şehrin
  /// ulaşım düğümü; ikisi farklı sıra üretir.
  const merkezler = <({String ad, double enlem, double boylam})>[
    (ad: 'Kale', enlem: 39.9417, boylam: 32.8644),
    (ad: 'Kızılay', enlem: 39.9209927, boylam: 32.8540176),
  ];

  setUpAll(() {
    final dosya = File('assets/data/noktalar.json');
    expect(dosya.existsSync(), isTrue,
        reason: 'gömülü JSON bulunamadı: ${dosya.absolute.path}');
    final harita =
        jsonDecode(dosya.readAsStringSync()) as Map<String, dynamic>;
    surum = harita['surum'] as int;
    noktalar = (harita['noktalar'] as List)
        .whereType<Map>()
        .map((e) => Nokta.fromJson(Map<String, dynamic>.from(e)))
        .toList();
  });

  test('gömülü JSON 157 nokta taşıyor', () {
    expect(noktalar.length, 157);
    expect(surum, greaterThanOrEqualTo(34));
  });

  test('kale merkezinden 3 km içinde skor dağılımı', () {
    final liste = cevremdeSirala(
      39.9417,
      32.8644,
      noktalar,
      menzilM: 3000,
      limit: 0,
    );
    _rapor('3 km · Kale merkezi', liste, noktalar.length);
    expect(liste, isNotEmpty);
    // Skorlar azalan sırada olmalı.
    for (var i = 1; i < liste.length; i++) {
      expect(liste[i - 1].skor, greaterThanOrEqualTo(liste[i].skor));
    }
  });

  test('kızılay merkezinden 3 km içinde skor dağılımı', () {
    final liste = cevremdeSirala(
      39.9209927,
      32.8540176,
      noktalar,
      menzilM: 3000,
      limit: 0,
    );
    _rapor('3 km · Kızılay merkezi', liste, noktalar.length);
    expect(liste, isNotEmpty);
    for (var i = 1; i < liste.length; i++) {
      expect(liste[i - 1].skor, greaterThanOrEqualTo(liste[i].skor));
    }
  });

  test('her yarıçapta dağılım — iki merkez', () {
    for (final m in merkezler) {
      for (final km in [0.5, 1.0, 5.0, 25.0, 100.0]) {
        final liste = cevremdeSirala(
          m.enlem,
          m.boylam,
          noktalar,
          menzilM: km * 1000,
          limit: 0,
        );
        _rapor('${km.toStringAsFixed(1)} km · ${m.ad}', liste, noktalar.length);
        for (final s in liste) {
          expect(s.skor, greaterThanOrEqualTo(0));
          expect(s.skor, lessThanOrEqualTo(1));
          expect(s.mesafeM, lessThanOrEqualTo(km * 1000));
        }
      }
    }
  });

  test('şerit limiti 8 ile ilk sekiz — iki merkez', () {
    for (final m in merkezler) {
      final liste = cevremdeSirala(
        m.enlem,
        m.boylam,
        noktalar,
        menzilM: 3000,
      );
      expect(liste.length, lessThanOrEqualTo(cevremdeVarsayilanLimit));
      _rapor('3 km · şerit (limit 8) · ${m.ad}', liste, noktalar.length);
    }
  });

  test('iki merkezin ilk sekizi farklı', () {
    final kale = cevremdeSirala(39.9417, 32.8644, noktalar, menzilM: 3000);
    final kizilay =
        cevremdeSirala(39.9209927, 32.8540176, noktalar, menzilM: 3000);
    final kaleId = kale.map((e) => e.nokta.id).toList();
    final kizilayId = kizilay.map((e) => e.nokta.id).toList();
    // ignore: avoid_print
    print('--- iki merkezin ilk sekizi ---');
    // ignore: avoid_print
    print('Kale:    $kaleId');
    // ignore: avoid_print
    print('Kızılay: $kizilayId');
    expect(kaleId, isNot(equals(kizilayId)),
        reason: 'iki merkez aynı sırayı vermemeli');
  });

  test('skor bileşenleri gerçek veride dağılıyor', () {
    final liste = cevremdeSirala(
      39.9417,
      32.8644,
      noktalar,
      menzilM: 100000,
      limit: 0,
    );
    final dogrulanmis =
        liste.where((s) => s.dogrulamaPuan == 1.0).length;
    final inceleniyor = liste.where((s) => s.dogrulamaPuan == 0.5).length;
    final dogrulanmamis = liste.where((s) => s.dogrulamaPuan == 0.15).length;
    final icerikSifir = liste.where((s) => s.icerikPuan == 0).length;
    final icerikTam = liste.where((s) => s.icerikPuan == 1.0).length;

    // ignore: avoid_print
    print('--- doğrulama dağılımı (${liste.length} nokta) ---');
    // ignore: avoid_print
    print('doğrulanmış: $dogrulanmis · inceleniyor: $inceleniyor · '
        'doğrulanmamış: $dogrulanmamis');
    // ignore: avoid_print
    print('içerik puanı 0 olan: $icerikSifir · tam (1,0) olan: $icerikTam');

    expect(dogrulanmis + inceleniyor + dogrulanmamis, liste.length);
  });

  test('içerik puanı gerçek veride 1,0 üstüne çıkmıyor', () {
    for (final n in noktalar) {
      expect(icerikPuani(n), lessThanOrEqualTo(1.0));
      expect(icerikPuani(n), greaterThanOrEqualTo(0.0));
    }
  });
}

void _rapor(String baslik, List<CevremdeSonuc> liste, int toplam) {
  final skorlar = liste.map((e) => e.skor).toList();
  if (skorlar.isEmpty) {
    // ignore: avoid_print
    print('--- $baslik --- boş');
    return;
  }
  final enYuksek = skorlar.first;
  final enDusuk = skorlar.last;
  final ortalama = skorlar.reduce((a, b) => a + b) / skorlar.length;
  // ignore: avoid_print
  print('--- $baslik --- ${liste.length}/$toplam nokta · '
      'en yüksek ${enYuksek.toStringAsFixed(3)} · '
      'en düşük ${enDusuk.toStringAsFixed(3)} · '
      'ortalama ${ortalama.toStringAsFixed(3)}');
  for (final s in liste.take(5)) {
    // ignore: avoid_print
    print('  ${s.skor.toStringAsFixed(3)} · ${s.mesafeEtiketi} · '
        '${s.nokta.ad} (d=${s.dogrulamaPuan}, i=${s.icerikPuan.toStringAsFixed(1)})');
  }
}
