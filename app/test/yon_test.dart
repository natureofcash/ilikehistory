import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/servisler/yon.dart';

Nokta _n(String ad, double enlem, double boylam) => Nokta(
      id: ad,
      ad: ad,
      kategori: 'kale',
      sehir: 'Ankara',
      enlem: enlem,
      boylam: boylam,
      ozet: null,
    );

void main() {
  // Ankara Kalesi'nin gerçek koordinatı.
  const kaleEnlem = 39.9417;
  const kaleBoylam = 32.8644;

  group('kuzey açısı', () {
    test('tam kuzey 0°, tam doğu 90°', () {
      expect(kuzeyAcisi(39.94, 32.86, 39.95, 32.86), closeTo(0, 0.5));
      expect(kuzeyAcisi(39.94, 32.86, 39.94, 32.87), closeTo(90, 0.5));
    });

    test('tam güney 180°, tam batı 270°', () {
      expect(kuzeyAcisi(39.95, 32.86, 39.94, 32.86), closeTo(180, 0.5));
      expect(kuzeyAcisi(39.94, 32.87, 39.94, 32.86), closeTo(270, 0.5));
    });

    test('sonuç her zaman 0–360 arası', () {
      for (var i = 0; i < 12; i++) {
        final a = kuzeyAcisi(39.94, 32.86, 39.94 + i * 0.001, 32.86 + i * 0.001);
        expect(a, greaterThanOrEqualTo(0));
        expect(a, lessThan(360));
      }
    });
  });

  group('yön farkı', () {
    test('hedef sağda pozitif, solda negatif', () {
      expect(yonFarki(0, 45), closeTo(45, 0.01));
      expect(yonFarki(0, 315), closeTo(-45, 0.01));
    });

    test('sarmalama doğru: 350° bakan, 10° hedef → +20', () {
      expect(yonFarki(350, 10), closeTo(20, 0.01));
    });

    test('karşıt yön 180°', () {
      expect(yonFarki(0, 180).abs(), closeTo(180, 0.01));
    });
  });

  group('saat yönü', () {
    test('tam önünde 12', () {
      expect(saatYonu(0), '12');
      expect(saatYonu(14), '12');
      expect(saatYonu(-14), '12');
    });

    test('sağda 3, solda 9', () {
      expect(saatYonu(90), '3');
      expect(saatYonu(-90), '9');
    });

    test('her yön bir saat dilimine düşer', () {
      for (var d = -180; d <= 180; d += 5) {
        expect(saatYonleri, contains(saatYonu(d.toDouble())));
      }
    });

    test('12 yönü simetrik: +20 ve -20 aynı dilimde değil', () {
      expect(saatYonu(20), '1');
      expect(saatYonu(-20), '11');
    });
  });

  group('yön tarifi', () {
    test('metre ve kilometre eşiği', () {
      expect(yonTarifi(0, 340), '12 yönünde, 340 m');
      expect(yonTarifi(90, 1500), '3 yönünde, 1.5 km');
    });
  });

  group('baktığın yönde', () {
    test('görüş açısı dışındaki nokta gelmez', () {
      final kuzey = _n('kuzey', kaleEnlem + 0.002, kaleBoylam);
      final guney = _n('guney', kaleEnlem - 0.002, kaleBoylam);
      final s = baktiginYonde(
          kaleEnlem, kaleBoylam, 0, [kuzey, guney],
          gorusAcisi: 60);
      expect(s.map((e) => e.nokta.ad), ['kuzey']);
    });

    test('menzil dışındaki nokta gelmez', () {
      final uzak = _n('uzak', kaleEnlem + 0.05, kaleBoylam); // ~5,5 km
      final s = baktiginYonde(kaleEnlem, kaleBoylam, 0, [uzak],
          menzilM: 1000);
      expect(s, isEmpty);
    });

    test('tam önündeki nokta en üstte', () {
      final tam = _n('tam', kaleEnlem + 0.002, kaleBoylam);
      final yan = _n('yan', kaleEnlem + 0.002, kaleBoylam + 0.001);
      final s = baktiginYonde(kaleEnlem, kaleBoylam, 0, [yan, tam],
          gorusAcisi: 90);
      expect(s.first.nokta.ad, 'tam');
    });

    test('limit uygulanır', () {
      final liste = [
        for (var i = 1; i <= 30; i++)
          _n('n$i', kaleEnlem + 0.0005 * i, kaleBoylam),
      ];
      final s = baktiginYonde(kaleEnlem, kaleBoylam, 0, liste, limit: 5);
      expect(s.length, 5);
    });

    test('boş liste boş döner', () {
      expect(baktiginYonde(kaleEnlem, kaleBoylam, 0, []), isEmpty);
    });
  });

  group('gerçek yön', () {
    test('sapma eklenir ve 360 sarmalanır', () {
      expect(gercekYon(10, 5), closeTo(15, 0.01));
      expect(gercekYon(355, 10), closeTo(5, 0.01));
      expect(gercekYon(0, 0), closeTo(0, 0.01));
    });

    test('negatif sonuç sarmalanır', () {
      expect(gercekYon(5, -10), closeTo(355, 0.01));
    });
  });

  group('yön yumuşatma', () {
    test('küçük farkı kısar, hedefe yaklaşır', () {
      final s = yonYumusat(0, 40, katsayi: 0.25);
      expect(s, closeTo(10, 0.01));
      expect(s, lessThan(40));
    });

    test('350 → 10 geçişi kısa yay üzerinden gider', () {
      final s = yonYumusat(350, 10, katsayi: 0.5);
      expect(s, closeTo(0, 0.01));
    });

    test('sonuç her zaman 0–360 arası', () {
      for (var i = 0; i < 24; i++) {
        final s = yonYumusat(355, 5, katsayi: i / 24);
        expect(s, greaterThanOrEqualTo(0));
        expect(s, lessThan(360));
      }
    });

    test('katsayı 1 ise hedefe tam oturur', () {
      expect(yonYumusat(100, 250, katsayi: 1), closeTo(250, 0.01));
    });
  });

  group('yön güvenilirliği', () {
    test('eşikler', () {
      expect(yonGuvenilirligi(null), YonGuvenilirligi.bilinmiyor);
      expect(yonGuvenilirligi(5), YonGuvenilirligi.iyi);
      expect(yonGuvenilirligi(15), YonGuvenilirligi.iyi);
      expect(yonGuvenilirligi(16), YonGuvenilirligi.orta);
      expect(yonGuvenilirligi(30), YonGuvenilirligi.orta);
      expect(yonGuvenilirligi(31), YonGuvenilirligi.kotu);
    });
  });

  group('yakın noktalar sıralı (süzgeç değil)', () {
    test('görüş açısı dışındaki nokta listeden kaybolmaz', () {
      final kuzey = _n('kuzey', kaleEnlem + 0.002, kaleBoylam);
      final guney = _n('guney', kaleEnlem - 0.002, kaleBoylam);
      final s = yakinNoktalarSirali(
          kaleEnlem, kaleBoylam, 0, [kuzey, guney],
          gorusAcisi: 60);
      expect(s.length, 2);
      expect(s.first.nokta.ad, 'kuzey');
      expect(s.first.onunde, isTrue);
      expect(s.last.nokta.ad, 'guney');
      expect(s.last.onunde, isFalse);
    });

    test('menzil dışındaki nokta gelmez', () {
      final uzak = _n('uzak', kaleEnlem + 0.05, kaleBoylam);
      final s = yakinNoktalarSirali(kaleEnlem, kaleBoylam, 0, [uzak],
          menzilM: 1000);
      expect(s, isEmpty);
    });

    test('önündekiler önce, sonra kalanlar açı farkına göre', () {
      final tam = _n('tam', kaleEnlem + 0.002, kaleBoylam);
      final yan = _n('yan', kaleEnlem + 0.002, kaleBoylam + 0.001);
      final arka = _n('arka', kaleEnlem - 0.002, kaleBoylam);
      final s = yakinNoktalarSirali(
          kaleEnlem, kaleBoylam, 0, [arka, yan, tam],
          gorusAcisi: 60);
      expect(s.map((e) => e.nokta.ad).toList(), ['tam', 'yan', 'arka']);
    });

    test('limit uygulanır', () {
      final liste = [
        for (var i = 1; i <= 30; i++)
          _n('n$i', kaleEnlem + 0.0005 * i, kaleBoylam),
      ];
      final s = yakinNoktalarSirali(kaleEnlem, kaleBoylam, 0, liste, limit: 5);
      expect(s.length, 5);
    });

    test('boş liste boş döner', () {
      expect(yakinNoktalarSirali(kaleEnlem, kaleBoylam, 0, []), isEmpty);
    });
  });

  group('kadran', () {
    test('12 dilim ve 30° aralık', () {
      expect(saatYonleri.length, 12);
      expect(saatYonleri.first, '12');
      expect(saatYonleri[6], '6');
      expect(360 / saatYonleri.length, 30);
      expect(math.pi, closeTo(3.14159, 0.001));
    });
  });
}
