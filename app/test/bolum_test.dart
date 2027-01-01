import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/bilesenler/bolum_listesi.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/tema.dart';

/// Bölümlü anlatım listesi: başlık sırası, süre gösterimi, eksik ses işareti
/// ve seçim geri çağrısı. Ses motoru (just_audio) bu testte yok; widget
/// yalnız veriyi çizer.
void main() {
  const bolumler = [
    Bolum(baslik: 'Kaleye bakış', metin: 'Birinci bölüm metni.'),
    Bolum(baslik: 'Katmanlar ve onarımlar', metin: 'İkinci bölüm metni.'),
    Bolum(baslik: 'Bugünkü kale', metin: 'Üçüncü bölüm metni.'),
  ];

  Medya ses(int sira, int? sure) => Medya(
        tur: 'ses',
        dosyaYolu: 'http://127.0.0.1:8099/medya-dosya/ses-b$sira.mp3',
        lisans: 'telifli',
        lisansMetni: 'I Like History üretimi',
        dogrulama: 'onaylandi',
        bolumSira: sira,
        bolumBaslik: bolumler[sira].baslik,
        sureSn: sure,
      );

  Widget sar(Widget cocuk) => MaterialApp(
        theme: mvTema(),
        home: Scaffold(body: cocuk),
      );

  testWidgets('bölüm başlıkları sırayla çizilir', (t) async {
    await t.pumpWidget(sar(const BolumListesi(
      bolumler: bolumler,
      parcalar: [],
      secili: 0,
    )));
    expect(find.text('Kaleye bakış'), findsOneWidget);
    expect(find.text('Katmanlar ve onarımlar'), findsOneWidget);
    expect(find.text('Bugünkü kale'), findsOneWidget);
  });

  testWidgets('sesi olmayan bölüm "ses yok" yazar', (t) async {
    await t.pumpWidget(sar(BolumListesi(
      bolumler: bolumler,
      parcalar: [ses(0, 42)],
      secili: 0,
    )));
    expect(find.text('ses yok'), findsNWidgets(2));
    expect(find.text('0:42'), findsOneWidget);
  });

  testWidgets('süre dakika:saniye biçiminde yazılır', (t) async {
    await t.pumpWidget(sar(BolumListesi(
      bolumler: bolumler,
      parcalar: [ses(0, 65), ses(1, 8), ses(2, 130)],
      secili: 0,
    )));
    expect(find.text('1:05'), findsOneWidget);
    expect(find.text('0:08'), findsOneWidget);
    expect(find.text('2:10'), findsOneWidget);
    expect(find.text('ses yok'), findsNothing);
  });

  testWidgets('dokunulan satır sırasını bildirir', (t) async {
    int? secilen;
    await t.pumpWidget(sar(BolumListesi(
      bolumler: bolumler,
      parcalar: [ses(0, 30), ses(1, 30), ses(2, 30)],
      secili: 0,
      sec: (s) => secilen = s,
    )));
    await t.tap(find.text('Bugünkü kale'));
    expect(secilen, 2);
  });

  testWidgets('sesi olmayan satır dokunmaya kapalı', (t) async {
    var dokunuldu = false;
    await t.pumpWidget(sar(BolumListesi(
      bolumler: bolumler,
      parcalar: [ses(0, 30)],
      secili: 0,
      sec: (_) => dokunuldu = true,
    )));
    await t.tap(find.text('Bugünkü kale'));
    expect(dokunuldu, isFalse);
  });

  testWidgets('tek bölümde liste çizilmez', (t) async {
    await t.pumpWidget(sar(const BolumListesi(
      bolumler: [Bolum(baslik: 'Tek', metin: 'Metin.')],
      parcalar: [],
      secili: 0,
    )));
    expect(find.text('Tek'), findsNothing);
  });

  test('süre biçimi', () {
    expect(BolumListesi.sureMetni(0), '0:00');
    expect(BolumListesi.sureMetni(59), '0:59');
    expect(BolumListesi.sureMetni(60), '1:00');
    expect(BolumListesi.sureMetni(605), '10:05');
  });

  group('Nokta bölüm erişimi', () {
    Nokta nokta(List<Medya> medya) => Nokta(
          id: 'ankara-kalesi',
          ad: 'Ankara Kalesi',
          enlem: 39.94,
          boylam: 32.86,
          kategori: 'kale',
          sehir: 'Ankara',
          medya: medya,
          bolumler: bolumler,
        );

    test('bölümlü ses: sıraya göre parçalar', () {
      final n = nokta([ses(2, 10), ses(0, 20), ses(1, 30)]);
      expect(n.bolumluSes, isTrue);
      expect(n.sesParcalari.map((m) => m.bolumSira).toList(), [0, 1, 2]);
    });

    test('tek parça ses: bölüm yoksa tek parça çalınır', () {
      final tek = Medya(
        tur: 'ses',
        dosyaYolu: 'http://x/ses.mp3',
        lisans: 'telifli',
        lisansMetni: 'üretim',
        dogrulama: 'onaylandi',
        sureSn: 34,
      );
      final n = nokta([tek]);
      expect(n.bolumluSes, isFalse);
      expect(n.sesParcalari.length, 1);
      expect(n.sesParcalari.first.bolumSira, isNull);
    });

    test('onaysız bölüm sesi parçalara girmez', () {
      final bekleyen = Medya(
        tur: 'ses',
        dosyaYolu: 'http://x/ses-b2.mp3',
        lisans: 'telifli',
        lisansMetni: 'üretim',
        dogrulama: 'bekliyor',
        bolumSira: 1,
        bolumBaslik: 'İkinci',
        sureSn: 20,
      );
      final n = nokta([ses(0, 20), bekleyen, ses(2, 20)]);
      expect(n.sesBolumleri.length, 2);
      expect(n.bolumluSes, isTrue);
    });
  });
}
