import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/bilesenler/paylasim_karti.dart';
import 'package:ilikehistory/bilesenler/paylasim_sayfasi.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';

/// E4 testleri: paylaşım kartı yer adı, tarih, kaynak ve markayı taşıyor mu;
/// fotoğrafsız noktada da çiziliyor mu.
void main() {
  group('Paylaşım kartı', () {
    testWidgets('marka, yer adı, ilçe, kategori ve yıl yazar', (tester) async {
      final n = _nokta([
        _medya('https://ornek.test/1950.jpg', yil: 1950),
      ]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: FittedBox(
            child: PaylasimKarti(nokta: n, medya: n.arsivFotograflari.first),
          ),
        ),
      ));
      expect(find.text('I Like History'), findsOneWidget);
      expect(find.text('Geçtiğin her yerin bir hikâyesi var'), findsOneWidget);
      expect(find.text('Ankara Kalesi'), findsOneWidget);
      expect(find.text('Altındağ · kale · 1950'), findsOneWidget);
      expect(find.text('Arşiv · 1950'), findsOneWidget);
      expect(find.text('Fotoğraf: Deneme · Kamu malı'), findsOneWidget);
    });

    testWidgets('fotoğrafsız noktada da çizilir, kaynak satırı düşer',
        (tester) async {
      final n = _nokta([]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: FittedBox(child: PaylasimKarti(nokta: n, medya: null)),
        ),
      ));
      expect(find.text('Ankara Kalesi'), findsOneWidget);
      expect(find.text('Fotoğraf: yok · I Like History'), findsOneWidget);
      expect(find.text('Arşiv · 1950'), findsNothing);
    });

    testWidgets('güncel fotoğrafta arşiv etiketi çıkmaz', (tester) async {
      final n = _nokta([_medya('https://ornek.test/bugun.jpg')]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: FittedBox(
            child: PaylasimKarti(nokta: n, medya: n.guncelFotograflar.first),
          ),
        ),
      ));
      expect(find.textContaining('Arşiv'), findsNothing);
      expect(find.text('Altındağ · kale'), findsOneWidget);
    });

    testWidgets('koyu temada da çizilir', (tester) async {
      final n = _nokta([_medya('https://ornek.test/1950.jpg', yil: 1950)]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(koyu: true),
        home: Scaffold(
          body: FittedBox(
            child: PaylasimKarti(nokta: n, medya: n.arsivFotograflari.first),
          ),
        ),
      ));
      expect(find.text('I Like History'), findsOneWidget);
      expect(find.text('Ankara Kalesi'), findsOneWidget);
    });
  });

  group('Paylaşım sayfası', () {
    testWidgets('yıl çipleri ve paylaş düğmesi görünür', (tester) async {
      final n = _nokta([
        _medya('https://ornek.test/1893.jpg', yil: 1893),
        _medya('https://ornek.test/1950.jpg', yil: 1950),
        _medya('https://ornek.test/bugun.jpg'),
      ]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(body: PaylasimSayfasi(nokta: n)),
      ));
      expect(find.text('Paylaşım kartı'), findsOneWidget);
      // Madde 9: 3 tür çipi + 3 fotoğraf yıl çipi.
      expect(find.byType(ChoiceChip), findsNWidgets(6));
      expect(find.text('Kartı paylaş'), findsOneWidget);
    });

    testWidgets('fotoğrafsız noktada yıl çipi çıkmaz', (tester) async {
      final n = _nokta([]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(body: PaylasimSayfasi(nokta: n)),
      ));
      // Madde 9: fotoğraf türü düşer, keşif ve AR kalır; yıl çipi yok.
      expect(find.byType(ChoiceChip), findsNWidgets(2));
      expect(find.text('Keşif kartı'), findsOneWidget);
      expect(find.text('AR karesi'), findsOneWidget);
      expect(find.text('Kartı paylaş'), findsOneWidget);
    });
  });
}

Map<String, dynamic> _medya(String adres, {int? yil}) => {
      'tur': 'foto',
      'dosya_yolu': adres,
      'lisans': yil == null ? 'cc_by_sa' : 'kamu_mali',
      'lisans_metni': yil == null ? 'CC BY-SA 4.0' : 'Kamu malı',
      'sanatci': 'Deneme',
      'dogrulama': 'onaylandi',
      if (yil != null) 'cekim_at': '$yil-01-01T00:00:00Z',
      if (yil != null) 'arsiv_turu': 'arsiv',
    };

Nokta _nokta(List<Map<String, dynamic>> medya) => Nokta.fromJson({
      'id': 'ankara-kalesi',
      'ad': 'Ankara Kalesi',
      'enlem': 39.9417,
      'boylam': 32.8644,
      'kategori': 'kale',
      'ilce': 'Altındağ',
      'medya': medya,
    });
