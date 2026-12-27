import 'package:flutter_test/flutter_test.dart';

import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/servisler/mesafe.dart';
import 'package:ilikehistory/servisler/nokta_deposu.dart';

void main() {
  group('mesafeMetre', () {
    test('aynı noktada sıfır döner', () {
      expect(mesafeMetre(39.9417, 32.8644, 39.9417, 32.8644), closeTo(0, 0.001));
    });

    test('Ankara Kalesi ile Hamamönü arası ~900 m', () {
      // Kale 39.9417/32.8644 — Hamamönü 39.9339/32.8623
      final m = mesafeMetre(39.9417, 32.8644, 39.9339, 32.8623);
      expect(m, greaterThan(700));
      expect(m, lessThan(1100));
    });

    test('bir enlem derecesi ~111 km', () {
      final m = mesafeMetre(39.0, 32.0, 40.0, 32.0);
      expect(m, greaterThan(110000));
      expect(m, lessThan(112000));
    });
  });

  group('modTahmin', () {
    test('yavaş hareket yürüyüş', () {
      expect(modTahmin(1.2), HareketModu.yuruyus);
    });

    test('hızlı hareket araç', () {
      expect(modTahmin(12.0), HareketModu.arac);
    });
  });

  group('NoktaDeposu.tetiklenen', () {
    final kale = Nokta(
      id: 'ankara-kalesi',
      ad: 'Ankara Kalesi',
      enlem: 39.9417,
      boylam: 32.8644,
      kategori: 'kale',
      sehir: 'Ankara',
      yuruyusYariCapiM: 150,
      aracYariCapiM: 500,
    );
    final uzak = Nokta(
      id: 'etnografya',
      ad: 'Etnografya Müzesi',
      enlem: 39.9403,
      boylam: 32.8547,
      kategori: 'muze',
      sehir: 'Ankara',
      yuruyusYariCapiM: 150,
      aracYariCapiM: 500,
    );

    test('yarıçap içinde tetikler', () {
      final depo = NoktaDeposu(baslangic: [kale, uzak]);
      // Kale merkezine ~50 m yaklaş
      final s = depo.tetiklenen(39.9421, 32.8644, HareketModu.yuruyus);
      expect(s, isNotNull);
      expect(s!.nokta.id, 'ankara-kalesi');
    });

    test('yarıçap dışında tetiklemez', () {
      final depo = NoktaDeposu(baslangic: [kale, uzak]);
      // Kale'den ~1,2 km uzakta bir nokta
      final s = depo.tetiklenen(39.9520, 32.8644, HareketModu.yuruyus);
      expect(s, isNull);
    });

    test('araç modunda yarıçap genişler', () {
      final depo = NoktaDeposu(baslangic: [kale, uzak]);
      // Kale'den ~330 m uzak: yürüyüşte dışarıda, araçta içeride
      const enlem = 39.9447;
      const boylam = 32.8644;
      expect(depo.tetiklenen(enlem, boylam, HareketModu.yuruyus), isNull);
      final arac = depo.tetiklenen(enlem, boylam, HareketModu.arac);
      expect(arac, isNotNull);
      expect(arac!.nokta.id, 'ankara-kalesi');
    });
  });

  group('NoktaDeposu.yaricapIcinde', () {
    final kale = Nokta(
      id: 'ankara-kalesi',
      ad: 'Ankara Kalesi',
      enlem: 39.9417,
      boylam: 32.8644,
      kategori: 'kale',
      sehir: 'Ankara',
    );
    final etnografya = Nokta(
      id: 'etnografya',
      ad: 'Etnografya Müzesi',
      enlem: 39.9403,
      boylam: 32.8547,
      kategori: 'muze',
      sehir: 'Ankara',
    );
    final polatli = Nokta(
      id: 'polatli',
      ad: 'Polatlı',
      enlem: 39.5842,
      boylam: 32.1472,
      kategori: 'anit',
      sehir: 'Ankara',
    );

    test('yarıçap içindekileri mesafeye göre sıralı verir', () {
      final depo = NoktaDeposu(baslangic: [polatli, etnografya, kale]);
      final l = depo.yaricapIcinde(39.9417, 32.8644, 1000);
      expect(l.length, 2);
      expect(l.first.nokta.id, 'ankara-kalesi');
      expect(l.last.nokta.id, 'etnografya');
    });

    test('yarıçap dışındakileri vermez', () {
      final depo = NoktaDeposu(baslangic: [kale, etnografya, polatli]);
      final l = depo.yaricapIcinde(39.9417, 32.8644, 500);
      expect(l.length, 1);
      expect(l.single.nokta.id, 'ankara-kalesi');
    });

    test('100 km kademesi Polatlıyı da kapsar', () {
      final depo = NoktaDeposu(baslangic: [kale, etnografya, polatli]);
      final l = depo.yaricapIcinde(39.9417, 32.8644, 100000);
      expect(l.length, 3);
    });
  });

  group('YoutubeRef', () {
    test('fromJson alanları okur', () {
      final y = YoutubeRef.fromJson({
        'video_id': 'abc123',
        'baslik': 'Ankara Kalesi belgeseli',
        'kanal': 'TRT Arşiv',
        'yil': 1998,
        'donem': 'Selçuklu',
      });
      expect(y.videoId, 'abc123');
      expect(y.baslik, 'Ankara Kalesi belgeseli');
      expect(y.gecerli, isTrue);
      expect(y.kunye, 'TRT Arşiv · 1998 · Selçuklu');
      expect(y.izlemeAdresi, 'https://www.youtube.com/watch?v=abc123');
    });

    test('video_id boşsa geçersiz', () {
      final y = YoutubeRef.fromJson({'baslik': 'X'});
      expect(y.gecerli, isFalse);
    });

    test('Nokta.fromJson youtube_ref varsa okur, yoksa null', () {
      final n = Nokta.fromJson({
        'id': 'x',
        'ad': 'X',
        'enlem': 1.0,
        'boylam': 2.0,
        'kategori': 'muze',
        'sehir': 'Ankara',
        'youtube_ref': {'video_id': 'v1', 'baslik': 'B'},
      });
      expect(n.youtubeRef, isNotNull);
      expect(n.youtubeRef!.videoId, 'v1');

      final bos = Nokta.fromJson({
        'id': 'y',
        'ad': 'Y',
        'enlem': 1.0,
        'boylam': 2.0,
        'kategori': 'muze',
        'sehir': 'Ankara',
      });
      expect(bos.youtubeRef, isNull);
    });
  });

  group('Nokta.fromJson', () {
    test('varyant alanları okur', () {
      final n = Nokta.fromJson({
        'id': 'ankara-kalesi',
        'ad': 'Ankara Kalesi',
        'enlem': 39.9417,
        'boylam': 32.8644,
        'kategori': 'kale',
        'donem': 'Selçuklu/Osmanlı',
        'sehir': 'Ankara',
        'etkilesim_yari_capi_m': 150,
        'arac_yari_capi_m': 500,
        'ozet': null,
        'aciklama': null,
      });
      expect(n.ad, 'Ankara Kalesi');
      expect(n.yuruyusYariCapiM, 150);
      expect(n.yayinaHazir, isFalse);
    });

    test('ozet ve aciklama varsa yayına hazır', () {
      final n = Nokta.fromJson({
        'id': 'x',
        'ad': 'X',
        'enlem': 1.0,
        'boylam': 2.0,
        'kategori': 'muze',
        'sehir': 'Ankara',
        'ozet': 'kısa',
        'aciklama': 'uzun',
        'yayin_durumu': 'yayinda',
      });
      expect(n.yayinaHazir, isTrue);
    });
  });
}
