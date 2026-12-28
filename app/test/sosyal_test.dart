import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/servisler/sosyal.dart';

void main() {
  group('başlık', () {
    test('ilçe ve yıl eklenir', () {
      expect(baslikMetni('Ankara Kalesi'), 'Ankara Kalesi');
      expect(
        baslikMetni('Ankara Kalesi', ilce: 'Altındağ', yil: 1893),
        'Ankara Kalesi · Altındağ · 1893',
      );
    });
  });

  group('paylaşım metni', () {
    test('arşivde yıl yazar, karşılaştırma demez', () {
      final metin =
          paylasimMetni('Ankara Kalesi', ilce: 'Altındağ', yil: 1893, arsiv: true);
      expect(metin, contains('1893 yılında çekilmiş'));
      expect(metin.toLowerCase(), isNot(contains('karşılaştır')));
      expect(metin, contains('#ILikeHistory'));
    });

    test('yıl yoksa cümle kısa kalır', () {
      final metin = paylasimMetni('Pirinç Han');
      expect(metin, startsWith('Pirinç Han.'));
      expect(metin, isNot(contains('yılında')));
    });
  });

  group('künye', () {
    test('sanatçı ve lisansı birleştirir', () {
      final satir = kunyeMetni('LordReco', 'CC BY-SA 4.0',
          'https://creativecommons.org/licenses/by-sa/4.0/');
      expect(satir, startsWith('LordReco · CC BY-SA 4.0'));
      expect(satir, endsWith(')'));
    });

    test('boş alanlarda uydurmaz', () {
      expect(kunyeMetni(null, null, null), 'Kaynak bilinmiyor');
    });
  });

  group('kampanya etiketi', () {
    test('bir kez eklenir', () {
      final ilk = kampanyali('https://ornek.test/?nokta=x', 'x');
      expect(ilk, contains('utm_source=x'));
      expect(kampanyali(ilk, 'whatsapp'), ilk);
    });

    test('soru işareti yoksa ekler', () {
      expect(kampanyali('https://ornek.test/paylas/x', 'x'),
          contains('?utm_source='));
    });
  });

  group('kanal bağlantıları', () {
    test('yedi kanal ve kaçışlı adres', () {
      final b = baglantilar(
        'https://ornek.test/?nokta=ankara-kalesi',
        'Ankara Kalesi · Altındağ · 1893',
        'Metin #ILikeHistory',
        gorsel: 'https://ornek.test/f.jpg',
        video: '/medya-video/ankara-kalesi.mp4',
      );
      for (final kanal in [
        'x',
        'whatsapp',
        'telegram',
        'facebook',
        'instagram',
        'tiktok',
        'linkedin',
        'reddit',
        'eposta',
      ]) {
        expect(b.containsKey(kanal), isTrue, reason: kanal);
        expect(b[kanal]!.contains(' '), isFalse, reason: '$kanal: kaçışsız boşluk');
      }
      expect(b['gorsel'], 'https://ornek.test/f.jpg');
      expect(b['video'], endsWith('.mp4'));
    });

    test('instagram ve tiktok elle kanal', () {
      final b = baglantilar('https://ornek.test/', 'a', 'b');
      expect(b['instagram'], 'https://www.instagram.com/');
      expect(b['tiktok'], contains('tiktok.com/upload'));
      expect(elleKanallar, ['instagram', 'tiktok']);
    });

    test('görsel ve video yoksa anahtar yok', () {
      final b = baglantilar('https://ornek.test/', 'a', 'b');
      expect(b.containsKey('gorsel'), isFalse);
      expect(b.containsKey('video'), isFalse);
    });

    test('Türkçe karakterler yüzde kodlanır', () {
      final b = baglantilar('https://ornek.test/', 'Altındağ', 'x');
      expect(b['x'], contains('%C4%B1'));
    });
  });
}
