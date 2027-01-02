import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/bilesenler/paylasim_sayfasi.dart';
import 'package:ilikehistory/bilesenler/paylasim_turu.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';

/// Madde 9 — paylaşım ekranı tür seçimi testleri.
void main() {
  group('PaylasimTuru', () {
    test('üç tür var, etiketleri dolu', () {
      expect(PaylasimTuru.values.length, 3);
      for (final t in PaylasimTuru.values) {
        expect(t.etiket, isNotEmpty);
        expect(t.aciklama, isNotEmpty);
      }
    });

    test('fotoğraflı noktada üç tür de uygun', () {
      final turler = PaylasimTuru.uygunlar(_nokta());
      expect(turler, contains(PaylasimTuru.fotograf));
      expect(turler, contains(PaylasimTuru.kesif));
      expect(turler, contains(PaylasimTuru.ar));
      expect(turler.length, 3);
    });

    test('fotoğrafsız noktada fotoğraf türü düşer', () {
      final turler = PaylasimTuru.uygunlar(_nokta(fotografsiz: true));
      expect(turler, isNot(contains(PaylasimTuru.fotograf)));
      expect(turler, contains(PaylasimTuru.kesif));
      expect(turler, contains(PaylasimTuru.ar));
      expect(turler.length, 2);
    });

    test('varsayılan: fotoğraf varsa fotoğraf', () {
      expect(PaylasimTuru.varsayilan(_nokta()), PaylasimTuru.fotograf);
    });

    test('varsayılan: fotoğraf yoksa keşif kartı', () {
      expect(
        PaylasimTuru.varsayilan(_nokta(fotografsiz: true)),
        PaylasimTuru.kesif,
      );
    });

    test('uygunlar sırası sabit: fotoğraf, keşif, ar', () {
      expect(
        PaylasimTuru.uygunlar(_nokta()),
        [PaylasimTuru.fotograf, PaylasimTuru.kesif, PaylasimTuru.ar],
      );
    });
  });

  group('paylaşım sayfası tür seçimi', () {
    testWidgets('üç çip çıkar ve fotoğraf seçili açılır', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(nokta: _nokta())));
      await tester.pump();
      expect(find.text('Fotoğraf'), findsOneWidget);
      expect(find.text('Keşif kartı'), findsOneWidget);
      expect(find.text('AR karesi'), findsOneWidget);
      final cipler = tester.widgetList<ChoiceChip>(find.byType(ChoiceChip));
      expect(cipler.where((c) => c.selected).length, 1);
      expect(
        cipler.firstWhere((c) => c.selected).label,
        isA<Text>().having((t) => t.data, 'data', 'Fotoğraf'),
      );
    });

    testWidgets('fotoğrafsız noktada fotoğraf çipi yok', (tester) async {
      await tester.pumpWidget(
          _sar(PaylasimSayfasi(nokta: _nokta(fotografsiz: true))));
      await tester.pump();
      expect(find.text('Fotoğraf'), findsNothing);
      expect(find.text('Keşif kartı'), findsOneWidget);
      expect(find.text('AR karesi'), findsOneWidget);
    });

    testWidgets('başlangıç türü verilirse o seçili açılır', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(
        nokta: _nokta(),
        baslangicTuru: PaylasimTuru.kesif,
      )));
      await tester.pump();
      final secili = tester
          .widgetList<ChoiceChip>(find.byType(ChoiceChip))
          .firstWhere((c) => c.selected);
      expect(secili.label, isA<Text>().having((t) => t.data, 'data', 'Keşif kartı'));
    });

    testWidgets('uygun olmayan başlangıç türü yok sayılır', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(
        nokta: _nokta(fotografsiz: true),
        baslangicTuru: PaylasimTuru.fotograf,
      )));
      await tester.pump();
      final secili = tester
          .widgetList<ChoiceChip>(find.byType(ChoiceChip))
          .firstWhere((c) => c.selected);
      expect(secili.label,
          isA<Text>().having((t) => t.data, 'data', 'Keşif kartı'));
    });

    testWidgets('keşif kartı seçilince açıklama değişir', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(
        nokta: _nokta(),
        baslangicTuru: PaylasimTuru.kesif,
      )));
      await tester.pump();
      expect(find.textContaining('Fotoğraf olmadan'), findsOneWidget);
    });

    testWidgets('AR türü seçilince "Benim karem" etiketi çıkar', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(
        nokta: _nokta(),
        baslangicTuru: PaylasimTuru.ar,
        arKaresi: _sahteJpeg(),
      )));
      await tester.pump();
      expect(find.text('Benim karem'), findsOneWidget);
      expect(find.textContaining('Kareye konum yazılmaz'), findsOneWidget);
    });

    testWidgets('AR türünde kare yoksa etiket çıkmaz', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(
        nokta: _nokta(),
        baslangicTuru: PaylasimTuru.ar,
      )));
      await tester.pump();
      expect(find.text('Benim karem'), findsNothing);
      expect(find.textContaining('Arşiv fotoğrafı yok'), findsNothing);
    });

    testWidgets('kartı paylaş düğmesi duruyor', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(nokta: _nokta())));
      await tester.pump();
      expect(find.text('Kartı paylaş'), findsOneWidget);
    });

    testWidgets('sosyal kanal düğmeleri duruyor', (tester) async {
      await tester.pumpWidget(_sar(PaylasimSayfasi(nokta: _nokta())));
      await tester.pump();
      expect(find.text('WhatsApp'), findsOneWidget);
      expect(find.text('Instagram'), findsOneWidget);
      expect(find.text('TikTok'), findsOneWidget);
    });
  });
}

Widget _sar(Widget cocuk) => MaterialApp(
      theme: mvTema(),
      home: Scaffold(body: cocuk),
    );

Uint8List _sahteJpeg() => Uint8List.fromList(const [0xFF, 0xD8, 0xFF, 0xD9]);

Nokta _nokta({bool fotografsiz = false}) => Nokta.fromJson({
      'id': 'ankara-kalesi',
      'ad': 'Ankara Kalesi',
      'enlem': 39.9417,
      'boylam': 32.8644,
      'kategori': 'kale',
      'ilce': 'Altındağ',
      'ozet': 'Kalenin özeti.',
      'medya': [
        if (!fotografsiz)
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
