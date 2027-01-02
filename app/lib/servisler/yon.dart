/// F1/F2 — pusula ve saat yönüyle rehberlik.
///
/// Saf fonksiyonlar: sensör okuması ve konum dışarıdan gelir, bu dosya
/// yalnız hesap yapar. Böylece widget ve sensör olmadan test edilebilir.
library;

import 'dart:math' as math;

import '../modeller/nokta.dart';
import 'mesafe.dart';

/// Saat yönü kadranı: 12 yön, her biri 30°.
const List<String> saatYonleri = [
  '12',
  '1',
  '2',
  '3',
  '4',
  '5',
  '6',
  '7',
  '8',
  '9',
  '10',
  '11',
];

/// İki koordinat arasındaki gerçek kuzey açısı (0–360°).
///
/// 0° kuzey, 90° doğu. Düz dünya yaklaşımı bu enlemde (39,9°) 100 m'de
/// 1 cm'den az hata verir; 150 nokta için yeterli.
double kuzeyAcisi(double enlem1, double boylam1, double enlem2, double boylam2) {
  final dBoylam = (boylam2 - boylam1) * math.pi / 180;
  final y = math.sin(dBoylam) * math.cos(enlem2 * math.pi / 180);
  final x = math.cos(enlem1 * math.pi / 180) *
          math.sin(enlem2 * math.pi / 180) -
      math.sin(enlem1 * math.pi / 180) *
          math.cos(enlem2 * math.pi / 180) *
          math.cos(dBoylam);
  final derece = math.atan2(y, x) * 180 / math.pi;
  return (derece + 360) % 360;
}

/// Telefonun baktığı yön ile hedefin kuzey açısı arasındaki fark.
///
/// Sonuç -180…180 arası: pozitif = hedef sağda, negatif = solda.
double yonFarki(double bakanYon, double hedefAcisi) {
  var fark = (hedefAcisi - bakanYon) % 360;
  if (fark > 180) fark -= 360;
  if (fark < -180) fark += 360;
  return fark;
}

/// Saat yönü kadranındaki karşılığı: 12 = tam önünde, 3 = sağda.
///
/// 15°'lik dilimlere yuvarlanır; 12 ile 1 arasındaki sınır ±15°.
String saatYonu(double fark) {
  final dilim = ((fark.abs() + 15) / 30).floor() % 12;
  if (fark >= 0) return saatYonleri[dilim];
  // Sol taraf: 12 → 11 → 10 …
  return saatYonleri[(12 - dilim) % 12];
}

/// "12 yönünde, 340 m" gibi tek satırlık yön tarifi.
String yonTarifi(double fark, double mesafeM) {
  final saat = saatYonu(fark);
  final mesafe = mesafeM < 1000
      ? '${mesafeM.round()} m'
      : '${(mesafeM / 1000).toStringAsFixed(1)} km';
  return '$saat yönünde, $mesafe';
}

/// Ankara için manyetik sapma, derece (doğu pozitif).
///
/// Pusula iğnesi manyetik kuzeyi gösterir; gerçek kuzey bundan sapar.
/// Ankara'da sapma yaklaşık 6° doğu. Değer sabittir, cihazdan okunmaz:
/// `flutter_compass` sapma alanı vermiyor. WMM/IGRF ile doğrulanmalı.
const double ankaraSapma = 6.0;

/// Pusula okumasının güvenilirlik sınıfı.
///
/// `CompassEvent.accuracy` derece cinsinden sapma payıdır. Android'de bu
/// değer çoğu zaman sabit kodlanmıştır, iOS'ta platform hesaplar; yine de
/// "sensör güvenilmez" durumunu kullanıcıdan saklamamak için kullanılır.
enum YonGuvenilirligi { iyi, orta, kotu, bilinmiyor }

YonGuvenilirligi yonGuvenilirligi(double? dogruluk) {
  if (dogruluk == null) return YonGuvenilirligi.bilinmiyor;
  if (dogruluk <= 15) return YonGuvenilirligi.iyi;
  if (dogruluk <= 30) return YonGuvenilirligi.orta;
  return YonGuvenilirligi.kotu;
}

/// Alçak geçiren süzgeç: ham sensör titremesini kırar.
///
/// [katsayi] 0–1 arası; küçük değer daha yumuşak ama daha yavaş takip.
/// Açı sarmalaması en kısa yay üzerinden yapılır: 350° → 10° geçişi
/// 340°'lik bir sıçrama sayılmaz.
double yonYumusat(double onceki, double yeni, {double katsayi = 0.25}) {
  var fark = (yeni - onceki) % 360;
  if (fark > 180) fark -= 360;
  if (fark < -180) fark += 360;
  return (onceki + fark * katsayi + 360) % 360;
}

/// Baktığın yöndeki noktalar: görüş açısı içinde ve menzilde olanlar.
///
/// [gorusAcisi] toplam açıdır (ör. 60 → ±30°). Sonuç önce açı farkına,
/// eşitse mesafeye göre sıralanır: tam önündeki nokta en üstte.
///
/// Bu fonksiyon görüş açısını **süzgeç** olarak kullanır; pusula kartı
/// bunun yerine [yakinNoktalarSirali] kullanır.
List<({Nokta nokta, double mesafe, double fark})> baktiginYonde(
  double enlem,
  double boylam,
  double bakanYon,
  List<Nokta> noktalar, {
  double gorusAcisi = 60,
  double menzilM = 5000,
  int limit = 20,
}) {
  final yari = gorusAcisi / 2;
  final sonuc = <({Nokta nokta, double mesafe, double fark})>[];
  for (final n in noktalar) {
    final mesafe = mesafeMetre(enlem, boylam, n.enlem, n.boylam);
    if (mesafe > menzilM) continue;
    final fark = yonFarki(bakanYon, kuzeyAcisi(enlem, boylam, n.enlem, n.boylam));
    if (fark.abs() > yari) continue;
    sonuc.add((nokta: n, mesafe: mesafe, fark: fark));
  }
  sonuc.sort((a, b) {
    final k = a.fark.abs().compareTo(b.fark.abs());
    return k != 0 ? k : a.mesafe.compareTo(b.mesafe);
  });
  return sonuc.take(limit).toList(growable: false);
}

/// Menzildeki bütün noktalar, baktığın yöne göre sıralı.
///
/// Pusula bir **süzgeç değil rehberdir**: baktığın yöndeki nokta en üste
/// çıkar, ama görüş açısı dışındaki yakın noktalar listeden kaybolmaz.
/// Sıra: önce görüş açısı içindekiler (açı farkına göre), sonra kalanlar
/// (yine açı farkına göre). Eşitlikte mesafe belirler.
List<({Nokta nokta, double mesafe, double fark, bool onunde})>
yakinNoktalarSirali(
  double enlem,
  double boylam,
  double bakanYon,
  List<Nokta> noktalar, {
  double gorusAcisi = 60,
  double menzilM = 3000,
  int limit = 20,
}) {
  final yari = gorusAcisi / 2;
  final sonuc =
      <({Nokta nokta, double mesafe, double fark, bool onunde})>[];
  for (final n in noktalar) {
    final mesafe = mesafeMetre(enlem, boylam, n.enlem, n.boylam);
    if (mesafe > menzilM) continue;
    final fark =
        yonFarki(bakanYon, kuzeyAcisi(enlem, boylam, n.enlem, n.boylam));
    sonuc.add((
      nokta: n,
      mesafe: mesafe,
      fark: fark,
      onunde: fark.abs() <= yari,
    ));
  }
  sonuc.sort((a, b) {
    if (a.onunde != b.onunde) return a.onunde ? -1 : 1;
    final k = a.fark.abs().compareTo(b.fark.abs());
    return k != 0 ? k : a.mesafe.compareTo(b.mesafe);
  });
  return sonuc.take(limit).toList(growable: false);
}

/// Pusula sapması: sensörün okuduğu yönü gerçek kuzeye çevirir.
///
/// [sapma] cihazın bildirdiği manyetik sapma (doğu pozitif). Sensör zaten
/// gerçek kuzey veriyorsa 0 geçilir.
double gercekYon(double hamYon, double sapma) => (hamYon + sapma + 360) % 360;
