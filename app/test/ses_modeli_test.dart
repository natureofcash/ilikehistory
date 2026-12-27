import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/modeller/nokta.dart';

/// Ses kaydının modelde tanındığını ve yalnız onaylı kaydın oynatıldığını
/// sınayan birim testleri. Cihaz gerekmez.
void main() {
  Medya ses({String dogrulama = 'bekliyor', String yol = 'https://x/ses.mp3'}) =>
      Medya(
        tur: 'ses',
        dosyaYolu: yol,
        lisans: 'kamu_mali',
        lisansMetni: 'Kamu malı',
        dogrulama: dogrulama,
      );

  Nokta nokta(List<Medya> medya) => Nokta(
        id: 'ankara-kalesi',
        ad: 'Ankara Kalesi',
        enlem: 39.9417,
        boylam: 32.8644,
        kategori: 'kale',
        sehir: 'Ankara',
        medya: medya,
      );

  test('onaylanmis ses oynatilabilir', () {
    final m = ses(dogrulama: 'onaylandi');
    expect(m.oynatilabilirSes, isTrue);
    expect(nokta([m]).sesliAnlatim?.dosyaYolu, 'https://x/ses.mp3');
  });

  test('bekleyen ses oynatilmaz', () {
    final m = ses();
    expect(m.oynatilabilirSes, isFalse);
    expect(nokta([m]).sesliAnlatim, isNull);
  });

  test('reddedilen ses oynatilmaz', () {
    final m = ses(dogrulama: 'reddedildi');
    expect(m.oynatilabilirSes, isFalse);
    expect(nokta([m]).sesliAnlatim, isNull);
  });

  test('adresi bos ses oynatilmaz', () {
    final m = ses(dogrulama: 'onaylandi', yol: '');
    expect(m.oynatilabilirSes, isFalse);
    expect(nokta([m]).sesliAnlatim, isNull);
  });

  test('foto satiri ses sayilmaz', () {
    const foto = Medya(
      tur: 'foto',
      dosyaYolu: 'https://x/foto.jpg',
      lisans: 'cc_by',
      lisansMetni: 'CC BY 4.0',
      dogrulama: 'onaylandi',
    );
    expect(foto.oynatilabilirSes, isFalse);
    expect(nokta([foto]).sesliAnlatim, isNull);
  });

  test('dogrulama alani yoksa bekliyor sayilir', () {
    final m = Medya.fromJson({
      'tur': 'ses',
      'dosya_yolu': 'https://x/ses.mp3',
      'lisans': 'kamu_mali',
      'lisans_metni': 'Kamu malı',
    });
    expect(m.dogrulama, 'bekliyor');
    expect(m.oynatilabilirSes, isFalse);
  });
}
