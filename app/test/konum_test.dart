// Liste merkezi ve konum akışı testleri.
//
// `listeMerkezi()` saf fonksiyon: sensör, izin ve widget gerektirmez.
// `KonumIzleyici` burada yalnız akış/alan sözleşmesiyle sınanır; gerçek
// Geolocator çağrısı yapılmaz.

import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/servisler/bildirim.dart';
import 'package:ilikehistory/servisler/konum_izleyici.dart';
import 'package:ilikehistory/servisler/mesafe.dart';
import 'package:ilikehistory/servisler/nokta_deposu.dart';

void main() {
  group('listeMerkezi', () {
    test('konum yoksa Ankara Kale merkezine düşer', () {
      final m = listeMerkezi();
      expect(m.enlem, 39.9417);
      expect(m.boylam, 32.8644);
    });

    test('konum varsa onu kullanır', () {
      final m = listeMerkezi(enlem: 41.0082, boylam: 28.9784);
      expect(m.enlem, 41.0082);
      expect(m.boylam, 28.9784);
    });

    test('yalnız enlem verilirse boylam varsayılana düşer', () {
      final m = listeMerkezi(enlem: 40.0);
      expect(m.enlem, 40.0);
      expect(m.boylam, 32.8644);
    });

    test('Kale merkezi ile kendi konumu arasındaki mesafe makul', () {
      final m = listeMerkezi(enlem: 39.9417, boylam: 32.8644);
      final d = mesafeMetre(m.enlem, m.boylam, 39.9417, 32.8644);
      expect(d, lessThan(1));
    });

    test('Ankara ile İstanbul arası ~350 km', () {
      final m = listeMerkezi(enlem: 41.0082, boylam: 28.9784);
      final d = mesafeMetre(m.enlem, m.boylam, 39.9417, 32.8644);
      expect(d, greaterThan(300000));
      expect(d, lessThan(400000));
    });
  });

  group('KonumIzleyici sözleşmesi', () {
    test('başlangıçta sonKonum null ve takip kapalı', () {
      final izleyici = KonumIzleyici(
        depo: NoktaDeposu(baslangic: const []),
        bildirim: BildirimServisi(),
      );
      expect(izleyici.sonKonum, isNull);
      expect(izleyici.calisiyor, isFalse);
    });

    test('konumAkisi bir yayın akışıdır', () {
      final izleyici = KonumIzleyici(
        depo: NoktaDeposu(baslangic: const []),
        bildirim: BildirimServisi(),
      );
      expect(izleyici.konumAkisi.isBroadcast, isTrue);
    });
  });
}
