import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/bilesenler/dis_icerik_karti.dart';
import 'package:ilikehistory/bilesenler/youtube_listesi.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';

/// Dış içerik ve YouTube listesi testleri.
///
/// Kural: onaysız dış içerik ve doğrulanmamış video uygulamaya hiç gelmez;
/// model `gecerli` kapısından geçmeyen satırı kart çizmez.
void main() {
  group('DisIcerik modeli', () {
    test('JSON alanlarını okur', () {
      final d = DisIcerik.fromJson({
        'tur': 'haber',
        'baslik': 'Roma Tiyatrosu kazısı',
        'kaynak_ad': 'Ankara Haberleri',
        'url': 'https://ornek.test/haber',
        'yayin_at': '2026-11-03T09:00:00+03:00',
        'dil': 'tr',
      });
      expect(d.tur, 'haber');
      expect(d.baslik, 'Roma Tiyatrosu kazısı');
      expect(d.kaynakAd, 'Ankara Haberleri');
      expect(d.yayinYili, 2026);
      expect(d.gecerli, isTrue);
      expect(d.turEtiketi, 'Haber');
      expect(d.kunye, 'Ankara Haberleri · 2026');
    });

    test('tarih yoksa yıl uydurulmaz', () {
      final d = DisIcerik.fromJson({
        'tur': 'arsiv',
        'baslik': 'Eski Ankara',
        'kaynak_ad': 'Arşiv',
        'url': 'https://ornek.test/arsiv',
      });
      expect(d.yayinYili, isNull);
      expect(d.kunye, 'Arşiv');
      expect(d.turEtiketi, 'Arşiv');
    });

    test('http olmayan adres geçersiz sayılır', () {
      final d = DisIcerik.fromJson({
        'tur': 'haber',
        'baslik': 'x',
        'kaynak_ad': 'y',
        'url': 'ornek.test/haber',
      });
      expect(d.gecerli, isFalse);
    });

    test('altı türün etiketi ayrı', () {
      const turler = {
        'haber': 'Haber',
        'belgesel': 'Belgesel',
        'arastirma': 'Araştırma',
        'etkinlik': 'Etkinlik',
        'arsiv': 'Arşiv',
        'podcast': 'Podcast',
      };
      turler.forEach((tur, etiket) {
        final d = DisIcerik(
          tur: tur,
          baslik: 'b',
          kaynakAd: 'k',
          url: 'https://ornek.test/x',
        );
        expect(d.turEtiketi, etiket, reason: tur);
      });
    });
  });

  group('Nokta modeli dış içerik ve video', () {
    test('dis_icerik ve youtube JSON listelerini okur', () {
      final n = Nokta.fromJson({
        'id': 'ankara-kalesi',
        'ad': 'Ankara Kalesi',
        'enlem': 39.94,
        'boylam': 32.86,
        'kategori': 'kale',
        'sehir': 'Ankara',
        'dis_icerik': [
          {
            'tur': 'haber',
            'baslik': 'Restorasyon başladı',
            'kaynak_ad': 'Belediye',
            'url': 'https://ornek.test/h1',
          }
        ],
        'youtube': [
          {'video_id': 'PUZTemh-2yk', 'baslik': 'Belgesel', 'kanal': 'Kanal A'},
          {'video_id': 'iN_rsfIfIgc', 'baslik': '4K', 'kanal': 'Kanal B'},
        ],
        'youtube_ref': {
          'video_id': 'PUZTemh-2yk',
          'baslik': 'Belgesel',
          'kanal': 'Kanal A',
        },
      });
      expect(n.disIcerik, hasLength(1));
      expect(n.disIcerik.first.tur, 'haber');
      expect(n.youtube, hasLength(2));
      expect(n.youtubeRef?.videoId, 'PUZTemh-2yk');
      expect(n.youtube.first.videoId, n.youtubeRef!.videoId);
    });

    test('alanlar yoksa listeler boş kalır', () {
      final n = Nokta.fromJson({
        'id': 'x',
        'ad': 'X',
        'enlem': 1.0,
        'boylam': 2.0,
        'kategori': 'diger',
        'sehir': 'Ankara',
      });
      expect(n.disIcerik, isEmpty);
      expect(n.youtube, isEmpty);
      expect(n.youtubeRef, isNull);
    });
  });

  group('DisIcerikKarti', () {
    testWidgets('kayıt varsa tür rozeti, künye ve başlık yazar',
        (tester) async {
      final n = _nokta(dis: [
        DisIcerik(
          tur: 'haber',
          baslik: 'Roma Tiyatrosu kazısı',
          kaynakAd: 'Ankara Haberleri',
          url: 'https://ornek.test/haber',
          yayinAt: '2026-11-03T09:00:00+03:00',
        ),
      ]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(body: DisIcerikKarti(nokta: n)),
      ));
      expect(find.text('Çevremde'), findsOneWidget);
      expect(find.text('1 içerik'), findsOneWidget);
      expect(find.text('Haber'), findsOneWidget);
      expect(find.text('Ankara Haberleri · 2026'), findsOneWidget);
      expect(find.text('Roma Tiyatrosu kazısı'), findsOneWidget);
    });

    testWidgets('kayıt yoksa kart çizilmez', (tester) async {
      final n = _nokta(dis: []);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(body: DisIcerikKarti(nokta: n)),
      ));
      expect(find.text('Çevremde'), findsNothing);
    });

    testWidgets('geçersiz adresli satır çizilmez', (tester) async {
      final n = _nokta(dis: [
        const DisIcerik(
          tur: 'haber',
          baslik: 'Bozuk',
          kaynakAd: 'X',
          url: 'ornek.test/bozuk',
        ),
      ]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(body: DisIcerikKarti(nokta: n)),
      ));
      expect(find.text('Çevremde'), findsNothing);
    });
  });

  group('YoutubeListesiKarti', () {
    testWidgets('ilk video gömülü, kalanı liste olarak çizilir',
        (tester) async {
      const videolar = [
        YoutubeRef(videoId: 'PUZTemh-2yk', baslik: 'Belgesel', kanal: 'A'),
        YoutubeRef(videoId: 'iN_rsfIfIgc', baslik: '4K', kanal: 'B'),
        YoutubeRef(videoId: '7hOTuCWw2Qs', baslik: 'Restorasyon', kanal: 'C'),
      ];
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: SingleChildScrollView(
            child: YoutubeListesiKarti(
              videolar: videolar,
              gomulu: const SizedBox(height: 40, child: Text('GOMULU')),
            ),
          ),
        ),
      ));
      expect(find.text('Videolar'), findsOneWidget);
      expect(find.text('3 video'), findsOneWidget);
      expect(find.text('GOMULU'), findsOneWidget);
      // Kalan iki video liste satırında; ilk video listede tekrar etmez.
      expect(find.text('4K'), findsOneWidget);
      expect(find.text('Restorasyon'), findsOneWidget);
      expect(find.text('Belgesel'), findsNothing);
    });

    testWidgets('tek video varsa liste satırı çıkmaz', (tester) async {
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: YoutubeListesiKarti(
            videolar: const [
              YoutubeRef(videoId: 'PUZTemh-2yk', baslik: 'Belgesel', kanal: 'A'),
            ],
            gomulu: const SizedBox(height: 40, child: Text('GOMULU')),
          ),
        ),
      ));
      expect(find.text('1 video'), findsOneWidget);
      expect(find.text('GOMULU'), findsOneWidget);
    });

    testWidgets('video yoksa kart çizilmez', (tester) async {
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: YoutubeListesiKarti(
            videolar: const [],
            gomulu: const SizedBox(height: 40),
          ),
        ),
      ));
      expect(find.text('Videolar'), findsNothing);
    });
  });
}

Nokta _nokta({required List<DisIcerik> dis}) => Nokta(
      id: 'ankara-kalesi',
      slug: 'ankara-kalesi',
      ad: 'Ankara Kalesi',
      enlem: 39.94,
      boylam: 32.86,
      kategori: 'kale',
      sehir: 'Ankara',
      ilce: 'Altındağ',
      disIcerik: dis,
    );
