import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/ekranlar/nokta_detay.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';

/// Detay ekranına dış içerik kartının bağlandığını doğrular.
///
/// Video listesi burada sınanmaz: gömülü oynatıcı `webview_flutter` platform
/// uygulaması ister, test ortamında yok. Video listesi
/// `test/dis_icerik_test.dart` içinde kendi kartıyla sınanıyor.
void main() {
  testWidgets('detay ekranı dış içerik kartını çizer', (tester) async {
    tester.view.physicalSize = const Size(1200, 6000);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final n = Nokta(
      id: 'ankara-kalesi',
      slug: 'ankara-kalesi',
      ad: 'Ankara Kalesi',
      enlem: 39.94,
      boylam: 32.86,
      kategori: 'kale',
      sehir: 'Ankara',
      ilce: 'Altındağ',
      ozet: 'Özet',
      aciklama: 'Açıklama',
      yayinDurumu: 'yayinda',
      disIcerik: const [
        DisIcerik(
          tur: 'haber',
          baslik: 'Kazı haberi',
          kaynakAd: 'Gazete',
          url: 'https://ornek.test/h',
        ),
      ],
    );
    await tester.pumpWidget(MaterialApp(
      theme: mvTema(),
      home: NoktaDetay(nokta: n),
    ));
    await tester.pump(const Duration(milliseconds: 300));
    expect(find.text('Çevremde'), findsOneWidget);
    expect(find.text('Kazı haberi'), findsOneWidget);
    expect(find.text('Haber'), findsOneWidget);
  });

  testWidgets('dış içerik yoksa kart çıkmaz', (tester) async {
    tester.view.physicalSize = const Size(1200, 6000);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final n = Nokta(
      id: 'x',
      slug: 'x',
      ad: 'X',
      enlem: 39.94,
      boylam: 32.86,
      kategori: 'kale',
      sehir: 'Ankara',
    );
    await tester.pumpWidget(MaterialApp(
      theme: mvTema(),
      home: NoktaDetay(nokta: n),
    ));
    await tester.pump(const Duration(milliseconds: 300));
    expect(find.text('Çevremde'), findsNothing);
  });
}
