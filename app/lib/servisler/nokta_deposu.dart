import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;
import 'package:shared_preferences/shared_preferences.dart';

import '../modeller/nokta.dart';
import 'mesafe.dart';

/// Nokta deposu: paket içindeki JSON'u okur, cihazda önbelleğe alır.
///
/// Sunucu bağlanana kadar tek kaynak `assets/data/noktalar.json`. Sunucu
/// eklendiğinde yalnız `yukle()` gövdesi değişir; ekranlar aynı kalır.
class NoktaDeposu {
  /// [baslangic] yalnız testlerde verilir; uygulama `yukle()` kullanır.
  NoktaDeposu({List<Nokta>? baslangic}) : _noktalar = baslangic ?? const [];

  static const _onbellekAnahtar = 'noktalar_v1';

  List<Nokta> _noktalar;
  List<Nokta> get noktalar => _noktalar;

  Future<void> yukle() async {
    final onbellek = await SharedPreferences.getInstance();
    final ham = onbellek.getString(_onbellekAnahtar);
    if (ham != null) {
      _noktalar = _coz(ham);
      if (_noktalar.isNotEmpty) return;
    }
    final metin = await rootBundle.loadString('assets/data/noktalar.json');
    _noktalar = _coz(metin);
    await onbellek.setString(_onbellekAnahtar, metin);
  }

  List<Nokta> _coz(String metin) {
    final veri = jsonDecode(metin) as Map<String, dynamic>;
    final liste = (veri['noktalar'] as List<dynamic>);
    return liste
        .map((e) => Nokta.fromJson(e as Map<String, dynamic>))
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
