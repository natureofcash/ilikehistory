import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/bilesenler/dogrulama_etiketi.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';

Nokta _n({String dogrulama = 'kaynak_dogrulanmali'}) => Nokta(
      id: 'ankara-kalesi',
      ad: 'Ankara Kalesi',
      kategori: 'kale',
      sehir: 'Ankara',
      enlem: 39.9417,
      boylam: 32.8644,
      ozet: null,
      dogrulama: dogrulama,
    );

Widget _sar(Widget child) => MaterialApp(
      theme: mvTema(),
      home: Scaffold(body: Center(child: child)),
    );

void main() {
  group('doğrulama seviyesi eşlemesi', () {
    test('dogrulanmis → yeşil seviye', () {
      expect(_n(dogrulama: 'dogrulanmis').dogrulamaSeviyesi,
          DogrulamaSeviyesi.dogrulanmis);
    });

    test('onay_bekliyor → inceleniyor', () {
      expect(_n(dogrulama: 'onay_bekliyor').dogrulamaSeviyesi,
          DogrulamaSeviyesi.inceleniyor);
    });

    test('kaynak_dogrulanmali → doğrulanmamış', () {
      expect(_n(dogrulama: 'kaynak_dogrulanmali').dogrulamaSeviyesi,
          DogrulamaSeviyesi.dogrulanmamis);
    });

    test('bilinmeyen değer doğrulanmamış sayılır', () {
      expect(_n(dogrulama: 'ucuyor').dogrulamaSeviyesi,
          DogrulamaSeviyesi.dogrulanmamis);
    });

    test('sunucunun editor değeri doğrulanmış sayılır', () {
      expect(_n(dogrulama: 'editor').dogrulamaSeviyesi,
          DogrulamaSeviyesi.dogrulanmis);
    });

    test('varsayılan doğrulanmamış', () {
      final n = Nokta(
        id: 'x',
        ad: 'X',
        kategori: 'kale',
        sehir: 'Ankara',
        enlem: 0,
        boylam: 0,
      );
      expect(n.dogrulamaSeviyesi, DogrulamaSeviyesi.dogrulanmamis);
    });
  });

  group('etiket ve açıklama metinleri', () {
    test('üç seviyenin etiketi ayrı', () {
      final etiketler =
          DogrulamaSeviyesi.values.map((e) => e.etiket).toSet();
      expect(etiketler.length, 3);
      expect(etiketler, containsAll(['Doğrulanmış', 'İnceleniyor', 'Doğrulanmamış']));
    });

    test('her seviyenin açıklaması dolu ve farklı', () {
      final aciklamalar =
          DogrulamaSeviyesi.values.map((e) => e.aciklama).toSet();
      expect(aciklamalar.length, 3);
      expect(aciklamalar.every((e) => e.trim().isNotEmpty), isTrue);
    });

    test('doğrulanmamış açıklaması kesin gerçek olmadığını söyler', () {
      expect(DogrulamaSeviyesi.dogrulanmamis.aciklama,
          contains('kesin gerçek değildir'));
    });
  });

  group('widget', () {
    testWidgets('etiket yazısı ve açıklaması çizilir', (t) async {
      await t.pumpWidget(_sar(
        const DogrulamaEtiketi(seviye: DogrulamaSeviyesi.dogrulanmis),
      ));
      expect(find.text('Doğrulanmış'), findsOneWidget);
      expect(find.text(DogrulamaSeviyesi.dogrulanmis.aciklama), findsOneWidget);
    });

    testWidgets('açıklama kapatılabilir', (t) async {
      await t.pumpWidget(_sar(
        const DogrulamaEtiketi(
          seviye: DogrulamaSeviyesi.inceleniyor,
          aciklamaGoster: false,
        ),
      ));
      expect(find.text('İnceleniyor'), findsOneWidget);
      expect(find.text(DogrulamaSeviyesi.inceleniyor.aciklama), findsNothing);
    });

    testWidgets('her seviye ikon ve etiketle çizilir', (t) async {
      for (final s in DogrulamaSeviyesi.values) {
        await t.pumpWidget(_sar(DogrulamaEtiketi(seviye: s)));
        expect(find.text(s.etiket), findsOneWidget);
        expect(find.byType(Icon), findsOneWidget);
      }
    });
  });
}
