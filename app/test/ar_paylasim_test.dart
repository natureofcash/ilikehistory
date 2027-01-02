import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/bilesenler/ar_paylasim_karti.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';

/// Madde 3 — AR karesi paylaşım kartı testleri.
///
/// `toImage` test ortamında çalıştırılmaz (RenderRepaintBoundary +
/// pumpAndSettle takılıyor); kartın çizimi ve metinleri sınanır.
void main() {
  group('kart boyutu ve çizim', () {
    test('boyut 1080', () {
      expect(ArPaylasimKarti.boyut, 1080);
    });

    testWidgets('marka, yer adı ve uyarı çizilir', (tester) async {
      await tester.pumpWidget(_sar(ArPaylasimKarti(
        nokta: _nokta(),
        opaklik: 0.45,
      )));
      await tester.pump();
      expect(find.text('I Like History'), findsOneWidget);
      expect(find.text('Ankara Kalesi'), findsOneWidget);
      expect(
          find.textContaining('Birebir hizalama değildir'), findsOneWidget);
    });

    testWidgets('arşiv etiketi yılla çıkar', (tester) async {
      await tester.pumpWidget(_sar(ArPaylasimKarti(
        nokta: _nokta(),
        opaklik: 0.45,
      )));
      await tester.pump();
      expect(find.text('Arşiv · 1893'), findsOneWidget);
      expect(find.textContaining('1893 → bugün'), findsOneWidget);
    });

    testWidgets('canlı kare varsa "Benim karem" etiketi çıkar', (tester) async {
      await tester.pumpWidget(_sar(ArPaylasimKarti(
        nokta: _nokta(),
        opaklik: 0.45,
        canli: _sahteJpeg(),
      )));
      await tester.pump();
      expect(find.text('Benim karem'), findsOneWidget);
    });

    testWidgets('canlı kare yoksa "Benim karem" etiketi çıkmaz', (tester) async {
      await tester.pumpWidget(_sar(ArPaylasimKarti(
        nokta: _nokta(),
        opaklik: 0.45,
      )));
      await tester.pump();
      expect(find.text('Benim karem'), findsNothing);
    });

    testWidgets('arşiv yoksa "Arşiv fotoğrafı yok" yazar', (tester) async {
      await tester.pumpWidget(_sar(ArPaylasimKarti(
        nokta: _nokta(arsivsiz: true),
        opaklik: 0.45,
      )));
      await tester.pump();
      expect(find.textContaining('Arşiv fotoğrafı yok'), findsOneWidget);
      expect(find.text('Arşiv · 1893'), findsNothing);
    });

    testWidgets('koyu temada da çizilir', (tester) async {
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(koyu: true),
        home: Scaffold(
          body: SingleChildScrollView(
            child: ArPaylasimKarti(nokta: _nokta(), opaklik: 0.45),
          ),
        ),
      ));
      await tester.pump();
      expect(find.text('Ankara Kalesi'), findsOneWidget);
    });
  });

  group('opaklık', () {
    testWidgets('opaklık 0 ile 1 arasında kırpılır', (tester) async {
      for (final o in [-0.5, 0.0, 0.45, 1.0, 1.7]) {
        await tester.pumpWidget(_sar(ArPaylasimKarti(
          nokta: _nokta(),
          opaklik: o,
          canli: _sahteJpeg(),
        )));
        await tester.pump();
        final opaklik = tester.widgetList<Opacity>(find.byType(Opacity));
        for (final w in opaklik) {
          expect(w.opacity, greaterThanOrEqualTo(0.0));
          expect(w.opacity, lessThanOrEqualTo(1.0));
        }
      }
    });
  });

  group('paylaşım sayfası', () {
    testWidgets('paylaş düğmesi ve açıklama çizilir', (tester) async {
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: ArPaylasimSayfasi(nokta: _nokta(), opaklik: 0.45),
      ));
      await tester.pump();
      expect(find.text('AR karesi'), findsOneWidget);
      expect(find.text('Paylaş'), findsOneWidget);
      expect(find.textContaining('Kamera karesi alınamadı'), findsOneWidget);
    });

    testWidgets('canlı kare varsa EXIF notu çıkar', (tester) async {
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: ArPaylasimSayfasi(
          nokta: _nokta(),
          opaklik: 0.45,
          canli: _sahteJpeg(),
        ),
      ));
      await tester.pump();
      expect(find.textContaining('EXIF'), findsOneWidget);
    });
  });
}

Widget _sar(Widget cocuk) => MaterialApp(
      theme: mvTema(),
      home: Scaffold(body: SingleChildScrollView(child: cocuk)),
    );

/// Geçerli bir JPEG üretmez; `Image.memory` hata verip `errorBuilder`'a
/// düşer. Testte amaç görselin çizilmesi değil, etiketlerin çıkması.
Uint8List _sahteJpeg() => Uint8List.fromList(const [0xFF, 0xD8, 0xFF, 0xD9]);

Nokta _nokta({bool arsivsiz = false}) => Nokta.fromJson({
      'id': 'ankara-kalesi',
      'ad': 'Ankara Kalesi',
      'enlem': 39.9417,
      'boylam': 32.8644,
      'kategori': 'kale',
      'ilce': 'Altındağ',
      'medya': [
        if (!arsivsiz)
          {
            'tur': 'foto',
            'dosya_yolu': 'https://ornek.test/1893.jpg',
            'lisans': 'kamu_mali',
            'lisans_metni': 'Kamu malı',
            'sanatci': 'Deneme',
            'dogrulama': 'onaylandi',
            'cekim_at': '1893-01-01T00:00:00Z',
            'arsiv_turu': 'arsiv',
          },
      ],
    });
