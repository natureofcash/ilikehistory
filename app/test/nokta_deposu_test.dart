import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:ilikehistory/servisler/nokta_deposu.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// `NoktaDeposu.yukle()` üç kaynağı sırayla dener: önbellek, sunucu, gömülü
/// JSON. Bu testler ağ yolunu sahte istemciyle sınar; gömülü JSON gerçek
/// dosyadan okunur.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() => SharedPreferences.setMockInitialValues({}));

  http.Response jsonYaniti(Map<String, dynamic> veri) => http.Response.bytes(
        utf8.encode(jsonEncode(veri)),
        200,
        headers: {'content-type': 'application/json; charset=utf-8'},
      );

  Map<String, dynamic> nokta(String slug, String ad) => {
        'id': '00000000-0000-0000-0000-00000000000${slug.length}',
        'slug': slug,
        'ad': ad,
        'enlem': 39.94,
        'boylam': 32.86,
        'kategori': 'kale',
        'sehir': 'Ankara',
        'yayin_durumu': 'yayinda',
        'dogrulama': 'editor',
        'ozet': 'Kısa özet metni burada duruyor ve kırk karakteri geçiyor.',
        'aciklama': 'Uzun açıklama metni. ' * 12,
        'kaynaklar': [
          {'tur': 'website', 'kurum': 'Vikipedi', 'baslik': 'Kale', 'yil': 2026}
        ],
        'medya': [
          {
            'tur': 'foto',
            'dosya_yolu': 'https://ornek.test/a.jpg',
            'lisans': 'cc_by_sa',
            'lisans_metni': 'CC BY-SA 4.0',
            'dogrulama': 'onaylandi',
          }
        ],
      };

  test('sunucu yanıt verirse oradan yükler ve önbelleğe yazar', () async {
    var cagri = 0;
    final istemci = MockClient((istek) async {
      cagri++;
      expect(istek.url.path, '/veri-seti');
      return jsonYaniti({
        'surum': 999,
        'sehir': 'Ankara',
        'noktalar': [nokta('kale', 'Kale')],
      });
    });

    final depo = NoktaDeposu(
      istemci: istemci,
      tabanAdres: 'http://ornek.test',
    );
    await depo.yukle();

    expect(cagri, 1);
    expect(depo.kaynak, 'sunucu');
    expect(depo.agHatasi, isNull);
    expect(depo.noktalar.length, 1);
    expect(depo.noktalar.first.slug, 'kale');
    expect(depo.noktalar.first.kaynaklar.length, 1);
    expect(depo.noktalar.first.medya.length, 1);
    expect(depo.noktalar.first.yayinaHazir, isTrue);

    final onbellek = await SharedPreferences.getInstance();
    expect(onbellek.getInt('noktalar_surum_v1'), 999);
    expect(onbellek.getString('noktalar_v1'), isNotNull);
  });

  test('önbellek sürümü güncelse ağa hiç çıkmaz', () async {
    var cagri = 0;
    final istemci = MockClient((_) async {
      cagri++;
      return jsonYaniti({'surum': 999, 'noktalar': [nokta('kale', 'Kale')]});
    });

    final ilk = NoktaDeposu(istemci: istemci, tabanAdres: 'http://ornek.test');
    await ilk.yukle();
    expect(cagri, 1);

    final ikinci =
        NoktaDeposu(istemci: istemci, tabanAdres: 'http://ornek.test');
    await ikinci.yukle();

    expect(cagri, 1, reason: 'ikinci yükleme ağa çıkmamalı');
    expect(ikinci.kaynak, 'onbellek');
    expect(ikinci.noktalar.length, 1);
  });

  test('sunucu 500 dönerse gömülü JSONa düşer ve sebebi yazar', () async {
    final istemci = MockClient((_) async => http.Response('boom', 500));

    final depo = NoktaDeposu(istemci: istemci, tabanAdres: 'http://ornek.test');
    await depo.yukle();

    expect(depo.kaynak, 'gomulu');
    expect(depo.agHatasi, contains('500'));
    expect(depo.noktalar.length, 150);
  });

  test('ağ hatası istisna atmaz, gömülü JSONa düşer', () async {
    final istemci = MockClient((_) async => throw const FormatException('yok'));

    final depo = NoktaDeposu(istemci: istemci, tabanAdres: 'http://ornek.test');
    await depo.yukle();

    expect(depo.kaynak, 'gomulu');
    expect(depo.agHatasi, isNotNull);
    expect(depo.noktalar.length, 150);
  });

  test('taban adres yoksa ağ denenmez, gömülü JSON okunur', () async {
    final depo = NoktaDeposu();
    await depo.yukle();

    expect(depo.kaynak, 'gomulu');
    expect(depo.agHatasi, isNull);
    expect(depo.noktalar.length, 150);
  });

  test('sunucu boş liste dönerse gömülü JSONa düşer', () async {
    final istemci = MockClient(
        (_) async => jsonYaniti({'surum': 5, 'noktalar': <dynamic>[]}));

    final depo = NoktaDeposu(istemci: istemci, tabanAdres: 'http://ornek.test');
    await depo.yukle();

    expect(depo.kaynak, 'gomulu');
    expect(depo.noktalar.length, 150);
  });

  test('osm_kimlik ve osm adları aynı alana okunur', () async {
    final istemci = MockClient((_) async => jsonYaniti({
          'surum': 7,
          'noktalar': [
            {...nokta('a', 'A'), 'osm_kimlik': 'way/1'},
            {...nokta('b', 'B'), 'osm': 'node/2'},
          ],
        }));

    final depo = NoktaDeposu(istemci: istemci, tabanAdres: 'http://ornek.test');
    await depo.yukle();

    expect(depo.noktalar[0].osmKimlik, 'way/1');
    expect(depo.noktalar[1].osmKimlik, 'node/2');
  });

  test('saha testi: sunucu adresi derleme sabitinden ya da platformdan gelir', () {
    // Derleme sabiti verilmeden platform varsayılanı döner.
    expect(NoktaDeposu.varsayilanTaban, startsWith('http://'));
    expect(NoktaDeposu.varsayilanTaban, contains(':8099'));
    // Sabit boş string olabilir ama tip her zaman String.
    expect(NoktaDeposu.derlemeTaban, isA<String>());
  });
}
