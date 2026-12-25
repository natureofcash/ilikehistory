import 'dart:math' as math;

/// İki koordinat arasındaki mesafe (metre). Haversine.
double mesafeMetre(double enlem1, double boylam1, double enlem2, double boylam2) {
  const dunyaYariCapi = 6371000.0;
  final dEnlem = (enlem2 - enlem1) * math.pi / 180.0;
  final dBoylam = (boylam2 - boylam1) * math.pi / 180.0;
  final a = math.sin(dEnlem / 2) * math.sin(dEnlem / 2) +
      math.cos(enlem1 * math.pi / 180.0) *
          math.cos(enlem2 * math.pi / 180.0) *
          math.sin(dBoylam / 2) *
          math.sin(dBoylam / 2);
  final c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a));
  return dunyaYariCapi * c;
}

/// Kullanıcının hızına göre hangi modda olduğunu tahmin eder.
/// 2 m/s altı yürüyüş, üstü araç kabul edilir (kaba eşik, saha ölçümüyle ayarlanır).
enum HareketModu { yuruyus, arac }

HareketModu modTahmin(double hizMps) =>
    hizMps <= 2.0 ? HareketModu.yuruyus : HareketModu.arac;
