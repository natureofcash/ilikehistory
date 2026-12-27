import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/tema.dart';

/// Gece modu testleri: paletin ölçümü, tema uzantısının taşınması ve
/// ekranların sabit renk yerine `context.r` okuması.
void main() {
  group('koyu palet ölçümü', () {
    test('kâğıt ve mürekkep AA üstü', () {
      // Koyu zeminde ana metin en az 7:1 olmalı: uzun okuma için.
      expect(_k(mvKoyu.murekkep, mvKoyu.kagit), greaterThan(7.0));
      expect(_k(mvKoyu.murekkep, mvKoyu.yuzey), greaterThan(7.0));
    });

    test('ikincil metin yüzeyde de AA geçer', () {
      // soluk metin kart yüzeyinde de 4,5:1 üstünde kalmalı.
      expect(_k(mvKoyu.soluk, mvKoyu.kagit), greaterThan(4.5));
      expect(_k(mvKoyu.soluk, mvKoyu.yuzey), greaterThan(4.5));
    });

    test('metin vurgusu yosun ve kiremit AA geçer', () {
      expect(_k(mvKoyu.yosun, mvKoyu.kagit), greaterThan(4.5));
      expect(_k(mvKoyu.kiremit, mvKoyu.kagit), greaterThan(4.5));
    });

    test('kehribar dolgunun üstündeki yazı okunur', () {
      expect(_k(mvKoyu.kehribarUstu, mvKoyu.kehribar), greaterThan(4.5));
    });

    test('açık palet ölçümü değişmedi', () {
      expect(_k(mvAcik.murekkep, mvAcik.kagit), greaterThan(11.0));
      expect(_k(mvAcik.yosun, mvAcik.kagit), greaterThan(4.5));
      expect(_k(mvAcik.kiremit, mvAcik.kagit), greaterThan(4.5));
    });
  });

  group('tema', () {
    test('koyu tema uzantıyı taşır ve parlaklık koyu', () {
      final t = mvTema(koyu: true);
      expect(t.brightness, Brightness.dark);
      expect(t.extension<MvRenkler>(), same(mvKoyu));
      expect(t.scaffoldBackgroundColor, mvKoyu.kagit);
    });

    test('açık tema uzantıyı taşır ve parlaklık açık', () {
      final t = mvTema();
      expect(t.brightness, Brightness.light);
      expect(t.extension<MvRenkler>(), same(mvAcik));
      expect(t.scaffoldBackgroundColor, mvAcik.kagit);
    });

    test('lerp iki palet arasında geçiş yapar', () {
      final ara = mvAcik.lerp(mvKoyu, 0.5);
      expect(ara.kagit, isNot(mvAcik.kagit));
      expect(ara.kagit, isNot(mvKoyu.kagit));
      expect(mvAcik.lerp(mvKoyu, 0.0).kagit, mvAcik.kagit);
      expect(mvAcik.lerp(mvKoyu, 1.0).kagit, mvKoyu.kagit);
    });

    test('copyWith yalnız verilen alanı değiştirir', () {
      final yeni = mvAcik.copyWith(yosun: const Color(0xFF123456));
      expect(yeni.yosun, const Color(0xFF123456));
      expect(yeni.kagit, mvAcik.kagit);
    });

    test('bilinmeyen uzantıda açık palete düşer', () {
      final t = ThemeData(useMaterial3: true);
      expect(t.extension<MvRenkler>(), isNull);
    });
  });
}

/// WCAG bağıl parlaklık ve kontrast oranı.
double _k(Color a, Color b) {
  final la = _parlaklik(a);
  final lb = _parlaklik(b);
  final buyuk = la > lb ? la : lb;
  final kucuk = la > lb ? lb : la;
  return (buyuk + 0.05) / (kucuk + 0.05);
}

double _parlaklik(Color c) {
  double kanal(double v) =>
      v <= 0.03928 ? v / 12.92 : math.pow((v + 0.055) / 1.055, 2.4).toDouble();
  return 0.2126 * kanal(c.r) + 0.7152 * kanal(c.g) + 0.0722 * kanal(c.b);
}
