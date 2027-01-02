import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/servisler/cevremde.dart';

/// "Çevremde" şeridi skor testleri.
void main() {
  group('mesafePuani', () {
    test('merkezde 1, menzilde 0', () {
      expect(mesafePuani(0, 3000), 1);
      expect(mesafePuani(3000, 3000), 0);
    });

    test('yarıda 0,5', () {
      expect(mesafePuani(1500, 3000), closeTo(0.5, 1e-9));
    });

    test('menzil dışı 0, negatif olmaz', () {
      expect(mesafePuani(5000, 3000), 0);
      expect(mesafePuani(1e9, 3000), 0);
    });

    test('menzil 0 veya negatifse 0', () {
      expect(mesafePuani(100, 0), 0);
      expect(mesafePuani(100, -5), 0);
    });
  });

  group('dogrulamaPuani', () {
    test('doğrulanmış 1,0', () {
      expect(dogrulamaPuani(_nokta(dogrulama: 'dogrulanmis')), 1.0);
    });

    test('editor de doğrulanmış sayılır', () {
      expect(dogrulamaPuani(_nokta(dogrulama: 'editor')), 1.0);
    });

    test('inceleniyor 0,5', () {
      expect(dogrulamaPuani(_nokta(dogrulama: 'onay_bekliyor')), 0.5);
    });

    test('doğrulanmamış 0,15 — sıfır değil', () {
      final p = dogrulamaPuani(_nokta(dogrulama: 'kaynak_dogrulanmali'));
      expect(p, 0.15);
      expect(p, greaterThan(0));
    });
  });

  group('icerikPuani', () {
    test('beş sinyalin hiçbiri yoksa 0', () {
      expect(icerikPuani(_nokta()), 0);
    });

    test('anlatım süresi 0,2', () {
      expect(icerikPuani(_nokta(anlatim: 120)), closeTo(0.2, 1e-9));
    });

    test('fotoğraf 0,2', () {
      expect(icerikPuani(_nokta(foto: true)), closeTo(0.2, 1e-9));
    });

    test('beş sinyal birlikte 1,0', () {
      final n = _nokta(
        anlatim: 120,
        foto: true,
        bolumler: 4,
        disIcerik: true,
        youtube: true,
      );
      expect(icerikPuani(n), 1.0);
    });

    test('1,0 üstüne çıkmaz', () {
      final n = _nokta(
        anlatim: 120,
        foto: true,
        bolumler: 4,
        disIcerik: true,
        youtube: true,
      );
      expect(icerikPuani(n), lessThanOrEqualTo(1.0));
    });
  });

  group('cevremdeSkor', () {
    test('skor 0 ile 1 arasında', () {
      for (final m in [0.0, 500.0, 3000.0]) {
        final s = cevremdeSkor(_nokta(foto: true), mesafeM: m);
        expect(s.skor, greaterThanOrEqualTo(0));
        expect(s.skor, lessThanOrEqualTo(1));
      }
    });

    test('yakın olan uzaktan yüksek skor alır', () {
      final yakin = cevremdeSkor(_nokta(), mesafeM: 100);
      final uzak = cevremdeSkor(_nokta(), mesafeM: 2900);
      expect(yakin.skor, greaterThan(uzak.skor));
    });

    test('zengin içerikli uzak nokta, boş yakın noktayı geçebilir', () {
      final zengin = cevremdeSkor(
        _nokta(
          anlatim: 150,
          foto: true,
          bolumler: 4,
          disIcerik: true,
          youtube: true,
          dogrulama: 'dogrulanmis',
        ),
        mesafeM: 1200,
      );
      final bos = cevremdeSkor(
        _nokta(dogrulama: 'kaynak_dogrulanmali'),
        mesafeM: 200,
      );
      expect(zengin.skor, greaterThan(bos.skor));
    });

    test('mesafe etiketi metre ve kilometre', () {
      expect(cevremdeSkor(_nokta(), mesafeM: 350).mesafeEtiketi, '350 m');
      expect(cevremdeSkor(_nokta(), mesafeM: 1200).mesafeEtiketi, '1,2 km');
    });

    test('ağırlık toplamı 0 ise çökmez', () {
      final s = cevremdeSkor(
        _nokta(foto: true),
        mesafeM: 100,
        agirlik: const CevremdeAgirlik(mesafe: 0, dogrulama: 0, icerik: 0),
      );
      expect(s.skor.isNaN, isFalse);
    });
  });

  group('cevremdeSirala', () {
    test('menzil dışı nokta listeye girmez', () {
      final liste = cevremdeSirala(
        39.9417,
        32.8644,
        [_nokta(id: 'a', enlem: 39.9417, boylam: 32.8644),
         _nokta(id: 'b', enlem: 41.0, boylam: 29.0)],
        menzilM: 3000,
      );
      expect(liste.length, 1);
      expect(liste.first.nokta.id, 'a');
    });

    test('limit uygulanır', () {
      final noktalar = [
        for (var i = 0; i < 20; i++)
          _nokta(id: 'n$i', enlem: 39.9417 + i * 0.0001, boylam: 32.8644),
      ];
      final liste = cevremdeSirala(39.9417, 32.8644, noktalar, limit: 5);
      expect(liste.length, 5);
    });

    test('limit 0 sınırsız', () {
      final noktalar = [
        for (var i = 0; i < 12; i++)
          _nokta(id: 'n$i', enlem: 39.9417 + i * 0.0001, boylam: 32.8644),
      ];
      final liste = cevremdeSirala(39.9417, 32.8644, noktalar, limit: 0);
      expect(liste.length, 12);
    });

    test('skor eşitse yakın önce gelir', () {
      final liste = cevremdeSirala(
        39.9417,
        32.8644,
        [
          _nokta(id: 'uzak', enlem: 39.9500, boylam: 32.8644),
          _nokta(id: 'yakin', enlem: 39.9420, boylam: 32.8644),
        ],
        menzilM: 5000,
      );
      expect(liste.first.nokta.id, 'yakin');
    });

    test('skor ve mesafe eşitse ad alfabetik', () {
      final liste = cevremdeSirala(
        39.9417,
        32.8644,
        [
          _nokta(id: 'z', ad: 'Zeta', enlem: 39.9417, boylam: 32.8644),
          _nokta(id: 'a', ad: 'Alfa', enlem: 39.9417, boylam: 32.8644),
        ],
      );
      expect(liste.map((e) => e.nokta.ad).toList(), ['Alfa', 'Zeta']);
    });

    test('boş liste boş döner', () {
      expect(cevremdeSirala(39.9417, 32.8644, []), isEmpty);
    });

    test('aynı girdi aynı çıktıyı verir (kararlı sıra)', () {
      final noktalar = [
        for (var i = 0; i < 8; i++)
          _nokta(id: 'n$i', enlem: 39.9417 + i * 0.0002, boylam: 32.8644),
      ];
      final a = cevremdeSirala(39.9417, 32.8644, noktalar).map((e) => e.nokta.id);
      final b = cevremdeSirala(39.9417, 32.8644, noktalar).map((e) => e.nokta.id);
      expect(a.toList(), b.toList());
    });
  });
}

Nokta _nokta({
  String id = 'ankara-kalesi',
  String ad = 'Ankara Kalesi',
  double enlem = 39.9417,
  double boylam = 32.8644,
  String dogrulama = 'dogrulanmis',
  int? anlatim,
  bool foto = false,
  int bolumler = 0,
  bool disIcerik = false,
  bool youtube = false,
}) =>
    Nokta.fromJson({
      'id': id,
      'ad': ad,
      'enlem': enlem,
      'boylam': boylam,
      'kategori': 'kale',
      'ilce': 'Altındağ',
      'dogrulama': dogrulama,
      if (anlatim != null) 'anlatim_suresi_sn': anlatim,
      if (bolumler > 0)
        'bolumler': [
          for (var i = 0; i < bolumler; i++)
            {'sira': i + 1, 'baslik': 'Bölüm ${i + 1}', 'metin': 'Metin.'},
        ],
      if (disIcerik)
        'dis_icerik': [
          {
            'tur': 'haber',
            'baslik': 'Haber',
            'kaynak_ad': 'Kaynak',
            'url': 'https://ornek.test/haber',
            'dogrulama': 'onaylandi',
          },
        ],
      if (youtube)
        'youtube': [
          {
            'video_id': 'abcdefghijk',
            'baslik': 'Video',
            'kanal': 'Kanal',
            'dogrulandi': true,
          },
        ],
      'medya': [
        if (foto)
          {
            'tur': 'foto',
            'dosya_yolu': 'https://ornek.test/foto.jpg',
            'lisans': 'cc_by_sa',
            'lisans_metni': 'CC BY-SA 4.0',
            'sanatci': 'Deneme',
            'dogrulama': 'onaylandi',
          },
        // `bolumluSes` gerçek ses satırları ister: `bolum_sira` dolu ve
        // onaylı en az iki kayıt.
        for (var i = 0; i < bolumler; i++)
          {
            'tur': 'ses',
            'dosya_yolu': 'https://ornek.test/ses-b${i + 1}.mp3',
            'lisans': 'telifli',
            'lisans_metni': 'Telifli',
            'dogrulama': 'onaylandi',
            'bolum_sira': i + 1,
            'bolum_baslik': 'Bölüm ${i + 1}',
            'sure_sn': 30,
          },
      ],
    });
