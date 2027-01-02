import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/bilesenler/karsilastirma_karti.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// E1/E2/E3 testleri: arşiv alanları modelde tanınıyor mu, karşılaştırma
/// kartı doğru koşulda çiziliyor mu.
void main() {
  group('Medya arşiv alanları', () {
    test('cekim_at ve arsiv_turu JSONdan okunur', () {
      final m = Medya.fromJson({
        'tur': 'foto',
        'dosya_yolu': 'https://ornek.test/a.jpg',
        'lisans': 'kamu_mali',
        'lisans_metni': 'Kamu malı',
        'cekim_at': '1950-01-01T02:00:00+02:00',
        'arsiv_turu': 'arsiv',
      });
      expect(m.arsiv, isTrue);
      expect(m.cekimYili, 1950);
    });

    test('arşiv alanı yoksa güncel fotoğraf sayılır', () {
      final m = Medya.fromJson({
        'tur': 'foto',
        'dosya_yolu': 'https://ornek.test/b.jpg',
        'lisans': 'cc_by',
        'lisans_metni': 'CC BY 4.0',
      });
      expect(m.arsiv, isFalse);
      expect(m.cekimYili, isNull);
    });

    test('bozuk tarih yıl uydurmaz', () {
      final m = Medya.fromJson({
        'tur': 'foto',
        'dosya_yolu': 'https://ornek.test/c.jpg',
        'lisans': 'cc_by',
        'lisans_metni': 'CC BY 4.0',
        'cekim_at': 'abc',
        'arsiv_turu': 'arsiv',
      });
      expect(m.cekimYili, isNull);
    });
  });

  group('Nokta arşiv getterları', () {
    test('arşiv fotoğrafları yıla göre sıralanır', () {
      final n = _nokta([
        _medya('https://ornek.test/1995.jpg', yil: 1995),
        _medya('https://ornek.test/1893.jpg', yil: 1893),
        _medya('https://ornek.test/1950.jpg', yil: 1950),
        _medya('https://ornek.test/bugun.jpg'),
      ]);
      expect(n.arsivFotograflari.map((m) => m.cekimYili).toList(),
          [1893, 1950, 1995]);
      expect(n.guncelFotograflar.length, 1);
      expect(n.karsilastirilabilir, isTrue);
    });

    test('arşiv yoksa karşılaştırma yapılmaz', () {
      final n = _nokta([_medya('https://ornek.test/bugun.jpg')]);
      expect(n.arsivFotograflari, isEmpty);
      expect(n.karsilastirilabilir, isFalse);
    });

    test('güncel fotoğraf yoksa karşılaştırma yapılmaz', () {
      final n = _nokta([_medya('https://ornek.test/1950.jpg', yil: 1950)]);
      expect(n.guncelFotograflar, isEmpty);
      expect(n.karsilastirilabilir, isFalse);
    });
  });

  group('Karşılaştırma kartı', () {
    testWidgets('çizilir, iki etiket ve kaydırıcı görünür', (tester) async {
      final n = _nokta([
        _medya('https://ornek.test/1950.jpg', yil: 1950),
        _medya('https://ornek.test/bugun.jpg'),
      ]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: SingleChildScrollView(child: KarsilastirmaKarti(nokta: n)),
        ),
      ));
      expect(find.text('Geçmiş ve bugün'), findsOneWidget);
      expect(find.text('1950'), findsOneWidget);
      expect(find.text('Bugün'), findsOneWidget);
      expect(find.byType(Slider), findsOneWidget);
    });

    testWidgets('arşiv yoksa hiçbir şey çizmez', (tester) async {
      final n = _nokta([_medya('https://ornek.test/bugun.jpg')]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: SingleChildScrollView(child: KarsilastirmaKarti(nokta: n)),
        ),
      ));
      expect(find.text('Geçmiş ve bugün'), findsNothing);
      expect(find.byType(Slider), findsNothing);
    });

    testWidgets('birden fazla arşivde yıl çipleri çıkar', (tester) async {
      final n = _nokta([
        _medya('https://ornek.test/1893.jpg', yil: 1893),
        _medya('https://ornek.test/1950.jpg', yil: 1950),
        _medya('https://ornek.test/bugun.jpg'),
      ]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(),
        home: Scaffold(
          body: SingleChildScrollView(child: KarsilastirmaKarti(nokta: n)),
        ),
      ));
      // 2 mod çipi (Kaydırmalı, Bölünmüş) + 2 yıl çipi.
      expect(find.byType(ChoiceChip), findsNWidgets(4));
      // 1893: yıl çipi + görselin üstündeki etiket.
      expect(find.text('1893'), findsNWidgets(2));
      // 1950 yalnız çipte; seçili arşiv 1893 olduğu için etikette yok.
      expect(find.text('1950'), findsOneWidget);
    });

    testWidgets('koyu temada da çizilir', (tester) async {
      final n = _nokta([
        _medya('https://ornek.test/1950.jpg', yil: 1950),
        _medya('https://ornek.test/bugun.jpg'),
      ]);
      await tester.pumpWidget(MaterialApp(
        theme: mvTema(koyu: true),
        home: Scaffold(
          body: SingleChildScrollView(child: KarsilastirmaKarti(nokta: n)),
        ),
      ));
      expect(find.text('Geçmiş ve bugün'), findsOneWidget);
    });
  });

  group('Bölünmüş ekran modu', () {
    testWidgets('iki mod çipi çıkar, varsayılan kaydırmalı', (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
      )));
      await tester.pump();
      expect(find.text('Kaydırmalı'), findsOneWidget);
      expect(find.text('Bölünmüş'), findsOneWidget);
      // Kaydırmalı modda kaydırıcı var.
      expect(find.byType(Slider), findsOneWidget);
      expect(find.textContaining('Kaydırıcıyı sola çekince'), findsOneWidget);
    });

    testWidgets('bölünmüşe geçince kaydırıcı kalkar, açıklama değişir',
        (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
      )));
      await tester.pump();
      await tester.tap(find.text('Bölünmüş'));
      await tester.pump();
      expect(find.byType(Slider), findsNothing);
      expect(find.textContaining('Geçmiş solda, bugün sağda'), findsOneWidget);
      // İki etiket de duruyor.
      expect(find.text('1950'), findsOneWidget);
      expect(find.text('Bugün'), findsOneWidget);
    });

    testWidgets('bölünmüş modda iki fotoğraf yan yana', (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
      )));
      await tester.pump();
      await tester.tap(find.text('Bölünmüş'));
      await tester.pump();
      // İki Image.network yan yana: ikisi de çizilir.
      expect(find.byType(Image), findsNWidgets(2));
    });

    testWidgets('mod geri dönünce kaydırıcı geri gelir', (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
      )));
      await tester.pump();
      await tester.tap(find.text('Bölünmüş'));
      await tester.pump();
      await tester.tap(find.text('Kaydırmalı'));
      await tester.pump();
      expect(find.byType(Slider), findsOneWidget);
    });

    test('mod etiketleri ayrı ve açıklamaları dolu', () {
      expect(KarsilastirmaModu.values.map((e) => e.etiket).toSet().length, 2);
      expect(
          KarsilastirmaModu.values
              .every((e) => e.aciklama.trim().isNotEmpty),
          isTrue);
    });
  });

  group('Mod tercihi kalıcı', () {
    setUp(() => SharedPreferences.setMockInitialValues({}));

    test('coz tanınmayan değerde null döner', () {
      expect(KarsilastirmaModu.coz(null), isNull);
      expect(KarsilastirmaModu.coz('ucuyor'), isNull);
      expect(KarsilastirmaModu.coz('bolunmus'), KarsilastirmaModu.bolunmus);
      expect(KarsilastirmaModu.coz('kaydirmali'),
          KarsilastirmaModu.kaydirmali);
    });

    test('kayıt yoksa yukle null döner', () async {
      expect(await karsilastirmaModuYukle(), isNull);
    });

    test('kaydet sonra yukle aynı değeri verir', () async {
      await karsilastirmaModuKaydet(KarsilastirmaModu.bolunmus);
      expect(await karsilastirmaModuYukle(), KarsilastirmaModu.bolunmus);
    });

    test('anahtar temadan ayrı', () {
      expect(karsilastirmaModuAnahtari, isNot('tema_modu_v1'));
    });

    testWidgets('seçim kaydedilir', (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
      )));
      await tester.pump();
      await tester.tap(find.text('Bölünmüş'));
      await tester.pump();
      expect(await karsilastirmaModuYukle(), KarsilastirmaModu.bolunmus);
    });

    testWidgets('kayıtlı mod açılışta uygulanır', (tester) async {
      SharedPreferences.setMockInitialValues(
          {karsilastirmaModuAnahtari: 'bolunmus'});
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
      )));
      await tester.pump();
      await tester.pump();
      expect(find.byType(Slider), findsNothing);
      expect(find.textContaining('Geçmiş solda, bugün sağda'), findsOneWidget);
    });

    testWidgets('adres parametresi kaydı ezer', (tester) async {
      SharedPreferences.setMockInitialValues(
          {karsilastirmaModuAnahtari: 'bolunmus'});
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
        baslangicModu: KarsilastirmaModu.kaydirmali,
      )));
      await tester.pump();
      await tester.pump();
      // baslangicModu açıkça kaydırmalı verildi: kayıt okunmaz.
      expect(find.byType(Slider), findsOneWidget);
    });
  });

  group('E2 — kamera açısı', () {
    test('kamera_yonu JSONdan okunur', () {
      final m = Medya.fromJson({
        'tur': 'foto',
        'dosya_yolu': 'https://ornek.test/a.jpg',
        'lisans': 'cc_by',
        'lisans_metni': 'CC BY 4.0',
        'arsiv_turu': 'arsiv',
        'kamera_yonu': 45.5,
      });
      expect(m.kameraYonu, 45.5);
    });

    test('kamera_yonu yoksa null kalır, sıfır uydurulmaz', () {
      final m = Medya.fromJson({
        'tur': 'foto',
        'dosya_yolu': 'https://ornek.test/b.jpg',
        'lisans': 'cc_by',
        'lisans_metni': 'CC BY 4.0',
      });
      expect(m.kameraYonu, isNull);
    });

    test('açı farkı 180 dereceyi geçmez', () {
      expect(aciFarki(350, 10), 20);
      expect(aciFarki(10, 350), 20);
      expect(aciFarki(0, 180), 180);
      expect(aciFarki(90, 90), 0);
    });

    test('yön bilinmiyorsa fark hesaplanmaz', () {
      expect(aciFarki(null, 45), isNull);
      expect(aciFarki(45, null), isNull);
      expect(aciFarki(null, null), isNull);
    });

    testWidgets('yön yoksa "bilinmiyor" yazar', (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950),
          _foto('https://ornek.test/b.jpg'),
        ]),
      )));
      await tester.pump();
      expect(find.textContaining('Kamera açısı bilinmiyor'), findsOneWidget);
    });

    testWidgets('aynı yönde "aynı yönden" yazar', (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950, yon: 40),
          _foto('https://ornek.test/b.jpg', yon: 50),
        ]),
      )));
      await tester.pump();
      expect(find.textContaining('Aynı yönden çekilmiş'), findsOneWidget);
    });

    testWidgets('farklı yönde "karşılaştırma değil" yazar', (tester) async {
      await tester.pumpWidget(_sarmal(KarsilastirmaKarti(
        nokta: _nokta([
          _foto('https://ornek.test/a.jpg', arsiv: true, yil: 1950, yon: 0),
          _foto('https://ornek.test/b.jpg', yon: 150),
        ]),
      )));
      await tester.pump();
      expect(find.textContaining('Farklı yönden çekilmiş'), findsOneWidget);
    });
  });
}

Map<String, dynamic> _foto(String adres,
        {bool arsiv = false, int? yil, double? yon}) =>
    {
      'tur': 'foto',
      'dosya_yolu': adres,
      'lisans': 'cc_by',
      'lisans_metni': 'CC BY 4.0',
      'dogrulama': 'onaylandi',
      if (arsiv) 'arsiv_turu': 'arsiv',
      if (yil != null) 'cekim_at': '$yil-01-01T00:00:00Z',
      if (yon != null) 'kamera_yonu': yon,
    };

Widget _sarmal(Widget cocuk) => MaterialApp(
      theme: mvTema(),
      home: Scaffold(body: SingleChildScrollView(child: cocuk)),
    );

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
      'id': 'deneme-noktasi',
      'ad': 'Deneme Noktası',
      'enlem': 39.94,
      'boylam': 32.86,
      'kategori': 'kale',
      'ilce': 'Altındağ',
      'medya': medya,
    });

// `jsonEncode` burada yalnız tip denetimi için; kullanılmazsa uyarı çıkmasın.
// ignore: unused_element
String _yaz(Object o) => jsonEncode(o);
