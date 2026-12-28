import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart' show kIsWeb, defaultTargetPlatform, TargetPlatform;
import 'package:flutter/services.dart' show rootBundle;
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../modeller/nokta.dart';
import 'mesafe.dart';

/// Nokta deposu: noktaları sunucudan çeker, cihazda önbelleğe alır.
///
/// Üç kaynak, bu sırayla:
/// 1. **Önbellek** — sürüm aynıysa ağa hiç çıkılmaz.
/// 2. **Sunucu** — `GET /veri-seti`, 150 noktayı içerik, künye ve medyayla
///    birlikte tek yanıtta verir.
/// 3. **Gömülü JSON** — ağ yoksa `assets/data/noktalar.json`. Uçakta ya da
///    sunucu kapalıyken uygulama boş açılmaz.
///
/// Sürüm anahtarı (`noktalar_surum_v1`) hangi kaynağın yazdığını tutar:
/// sunucudan gelen sürüm ile gömülü JSON'un sürümü ayrı sayılır, yoksa
/// sunucu 305 / JSON 13 gibi iki farklı sayı birbirini ezer.
class NoktaDeposu {
  /// [baslangic] yalnız testlerde verilir; uygulama `yukle()` kullanır.
  /// [istemci] testte sahte HTTP istemcisi vermek için.
  /// [tabanAdres] null ise ağ hiç denenmez, doğrudan gömülü JSON okunur.
  NoktaDeposu({
    List<Nokta>? baslangic,
    http.Client? istemci,
    String? tabanAdres,
    this.zamanAsimi = const Duration(seconds: 8),
  })  : _noktalar = baslangic ?? const [],
        _istemci = istemci,
        _tabanAdres = tabanAdres;

  static const _onbellekAnahtar = 'noktalar_v1';
  static const _surumAnahtar = 'noktalar_surum_v1';

  /// Varsayılan sunucu. Android emülatöründe `127.0.0.1` emülatörün kendisidir;
  /// bu makineyi `10.0.2.2` gösterir. Gerçek cihazda bu adres değişmeli.
  ///
  /// Saha testi için üç yol, bu sırayla:
  /// 1. Derleme sabiti: `--dart-define=API_TABAN=http://192.168.1.112:8099`
  /// 2. Adres parametresi: `?api=http://192.168.1.112:8099` (web)
  /// 3. Platform varsayılanı (aşağıdaki).
  static const derlemeTaban = String.fromEnvironment('API_TABAN');

  static String get varsayilanTaban {
    if (derlemeTaban.isNotEmpty) return derlemeTaban;
    if (kIsWeb) {
      final istenen = Uri.base.queryParameters['api'];
      if (istenen != null && istenen.startsWith('http')) {
        return istenen.endsWith('/')
            ? istenen.substring(0, istenen.length - 1)
            : istenen;
      }
    }
    if (!kIsWeb && defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8099';
    }
    return 'http://127.0.0.1:8099';
  }

  final http.Client? _istemci;
  final String? _tabanAdres;
  final Duration zamanAsimi;

  /// Verinin nereden geldiği: `onbellek`, `sunucu`, `gomulu` ya da `yok`.
  String kaynak = 'yok';

  /// Ağ denendi ve başarısız olduysa dolu; gömülü JSON'a düşüldüğünde sebep.
  String? agHatasi;

  List<Nokta> _noktalar;
  List<Nokta> get noktalar => _noktalar;

  /// Noktaları yükler. Ağ hatası istisna atmaz: gömülü JSON'a düşer ve
  /// [agHatasi] ile [kaynak] alanlarını doldurur.
  Future<void> yukle() async {
    final onbellek = await SharedPreferences.getInstance();

    // 1. Gömülü JSON her zaman okunur: sürüm karşılaştırmasının tabanı ve
    //    ağ yoksa tek kaynak.
    final gomuluMetin = await rootBundle.loadString('assets/data/noktalar.json');
    final gomulu = jsonDecode(gomuluMetin) as Map<String, dynamic>;
    final gomuluSurum = (gomulu['surum'] as num?)?.toInt() ?? 0;

    // 2. Önbellek: hem gömülü hem sunucu sürümüyle eşleşiyorsa kullan.
    final ham = onbellek.getString(_onbellekAnahtar);
    final eskiSurum = onbellek.getInt(_surumAnahtar);
    if (ham != null && eskiSurum != null && eskiSurum >= gomuluSurum) {
      final cozulen = _coz(metin: ham);
      if (cozulen.isNotEmpty) {
        _noktalar = cozulen;
        kaynak = 'onbellek';
        return;
      }
    }

    // 3. Sunucu.
    if (_tabanAdres != null) {
      try {
        final yanit = await _get('$_tabanAdres/veri-seti');
        if (yanit.statusCode == 200) {
          final veri = jsonDecode(utf8.decode(yanit.bodyBytes))
              as Map<String, dynamic>;
          final cozulen = _coz(veri: veri);
          if (cozulen.isNotEmpty) {
            _noktalar = cozulen;
            kaynak = 'sunucu';
            await onbellek.setString(_onbellekAnahtar, yanit.body);
            await onbellek.setInt(
                _surumAnahtar, (veri['surum'] as num?)?.toInt() ?? 0);
            return;
          }
        }
        agHatasi = 'sunucu ${yanit.statusCode} dondurdu';
      } catch (e) {
        agHatasi = '$e';
      }
    }

    // 4. Gömülü JSON.
    _noktalar = _coz(veri: gomulu);
    kaynak = 'gomulu';
    await onbellek.setString(_onbellekAnahtar, gomuluMetin);
    await onbellek.setInt(_surumAnahtar, gomuluSurum);
  }

  Future<http.Response> _get(String adres) {
    final istemci = _istemci ?? http.Client();
    return istemci
        .get(Uri.parse(adres), headers: {'Accept': 'application/json'})
        .timeout(zamanAsimi);
  }

  List<Nokta> _coz({String? metin, Map<String, dynamic>? veri}) {
    final kok = veri ?? jsonDecode(metin!) as Map<String, dynamic>;
    final liste = (kok['noktalar'] as List<dynamic>);
    return liste
        .map((e) => Nokta.fromJson(e as Map<String, dynamic>,
            medyaTaban: _tabanAdres))
        .toList(growable: false);
  }

  /// Verilen konuma göre en yakın noktalar, mesafeye göre sıralı.
  List<({Nokta nokta, double mesafe})> yakindakiler(
    double enlem,
    double boylam, {
    int limit = 20,
  }) {
    final sonuc = _noktalar
        .map((n) => (
              nokta: n,
              mesafe: mesafeMetre(enlem, boylam, n.enlem, n.boylam),
            ))
        .toList()
      ..sort((a, b) => a.mesafe.compareTo(b.mesafe));
    return sonuc.take(limit).toList(growable: false);
  }

  /// Verilen yarıçap (metre) içindeki noktalar, mesafeye göre sıralı.
  ///
  /// Yalnız listeleme yarıçapıdır; bildirim yarıçapından bağımsızdır.
  List<({Nokta nokta, double mesafe})> yaricapIcinde(
    double enlem,
    double boylam,
    double yaricapM, {
    int limit = 500,
  }) {
    return yakindakiler(enlem, boylam, limit: limit)
        .where((s) => s.mesafe <= yaricapM)
        .toList(growable: false);
  }

  /// Tetikleme yarıçapına giren ilk nokta; yoksa null.
  ({Nokta nokta, double mesafe})? tetiklenen(
    double enlem,
    double boylam,
    HareketModu mod,
  ) {
    for (final s in yakindakiler(enlem, boylam, limit: 50)) {
      final yaricap = mod == HareketModu.yuruyus
          ? s.nokta.yuruyusYariCapiM
          : s.nokta.aracYariCapiM;
      if (s.mesafe <= yaricap) return s;
    }
    return null;
  }
}
