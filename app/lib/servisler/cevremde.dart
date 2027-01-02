/// "Çevremde" şeridi — mesafe, doğrulama ve içerik zenginliğini tek skorda
/// toplar.
///
/// **Neden üç ölçüt:** yalnız mesafeye göre sıralamak, yanı başındaki
/// fotoğrafsız ve anlatımsız bir noktayı en üste koyar. Kullanıcı oraya
/// gittiğinde eli boş döner. Doğrulama ve içerik zenginliği bu yüzden skora
/// girer.
///
/// **"Güncellik" gerçekte yok:** `Nokta` modelinde `guncelleme_at` alanı
/// yok; sunucu da taşımıyor. Bu yüzden "güncellik" yerine **içerik
/// zenginliği** kullanılır: anlatım süresi, bölümlü ses, dış içerik, YouTube,
/// fotoğraf. Gerçek bir "son güncellenme" için `nokta`/`icerik` tablosuna
/// sütun gerekir — şema değişikliği, kullanıcı kararı bekliyor.
library;

import '../modeller/nokta.dart';
import 'mesafe.dart';

/// Skorun ağırlıkları. Toplam 1.0.
class CevremdeAgirlik {
  const CevremdeAgirlik({
    this.mesafe = 0.50,
    this.dogrulama = 0.30,
    this.icerik = 0.20,
  });

  final double mesafe;
  final double dogrulama;
  final double icerik;

  double get toplam => mesafe + dogrulama + icerik;
}

/// Varsayılan ağırlıklar: mesafe yarısı, doğrulama üçte biri, içerik beşte
/// biri. Mesafe baskın ama tek başına belirleyici değil.
const CevremdeAgirlik varsayilanAgirlik = CevremdeAgirlik();

/// Şeritte gösterilecek en fazla nokta.
const int cevremdeVarsayilanLimit = 8;

/// Şeridin varsayılan yarıçapı (m).
const double cevremdeVarsayilanMenzilM = 3000;

/// Tek bir noktanın skoru ve bileşenleri.
///
/// `skor` 0–1 arasında; büyük olan önce gelir.
class CevremdeSonuc {
  const CevremdeSonuc({
    required this.nokta,
    required this.mesafeM,
    required this.mesafePuan,
    required this.dogrulamaPuan,
    required this.icerikPuan,
    required this.skor,
  });

  final Nokta nokta;
  final double mesafeM;
  final double mesafePuan;
  final double dogrulamaPuan;
  final double icerikPuan;
  final double skor;

  /// "350 m" veya "1,2 km" — şeritte tek satır.
  String get mesafeEtiketi => mesafeM < 1000
      ? '${mesafeM.round()} m'
      : '${(mesafeM / 1000).toStringAsFixed(1).replaceAll('.', ',')} km';
}

/// Mesafe puanı: menzilin içinde lineer azalır, menzilde 0.
///
/// Menzil dışı negatif olmasın diye 0'a kırpılır.
double mesafePuani(double mesafeM, double menzilM) {
  if (menzilM <= 0) return 0;
  final oran = mesafeM / menzilM;
  if (oran.isNaN || oran <= 0) return 1;
  if (oran >= 1) return 0;
  return 1 - oran;
}

/// Doğrulama puanı: doğrulanmış 1.0, inceleniyor 0.5, doğrulanmamış 0.15.
///
/// Doğrulanmamış sıfır değil: tamamen dışlamak, "rivayet" olarak
/// işaretlenmiş gerçek noktaları keşiften silmek olurdu. Plan belgesi de
/// bunların silinmesini değil rivayet olarak sunulmasını söylüyor.
double dogrulamaPuani(Nokta nokta) => switch (nokta.dogrulamaSeviyesi) {
      DogrulamaSeviyesi.dogrulanmis => 1.0,
      DogrulamaSeviyesi.inceleniyor => 0.5,
      DogrulamaSeviyesi.dogrulanmamis => 0.15,
    };

/// İçerik zenginliği puanı, 0–1.
///
/// Beş sinyal, her biri 0.2: anlatım süresi, bölümlü ses, fotoğraf, dış
/// içerik, YouTube. Böylece "her şeyi olan" nokta 1.0 alır.
double icerikPuani(Nokta nokta) {
  var puan = 0.0;
  if ((nokta.anlatimSuresiSn ?? 0) > 0) puan += 0.2;
  if (nokta.bolumluSes) puan += 0.2;
  if (nokta.fotograflar.isNotEmpty) puan += 0.2;
  if (nokta.disIcerik.isNotEmpty) puan += 0.2;
  if (nokta.youtube.isNotEmpty) puan += 0.2;
  return puan > 1 ? 1 : puan;
}

/// Tek noktanın skoru.
CevremdeSonuc cevremdeSkor(
  Nokta nokta, {
  required double mesafeM,
  double menzilM = cevremdeVarsayilanMenzilM,
  CevremdeAgirlik agirlik = varsayilanAgirlik,
}) {
  final m = mesafePuani(mesafeM, menzilM);
  final d = dogrulamaPuani(nokta);
  final i = icerikPuani(nokta);
  final toplam = agirlik.toplam == 0 ? 1.0 : agirlik.toplam;
  final skor =
      (m * agirlik.mesafe + d * agirlik.dogrulama + i * agirlik.icerik) / toplam;
  return CevremdeSonuc(
    nokta: nokta,
    mesafeM: mesafeM,
    mesafePuan: m,
    dogrulamaPuan: d,
    icerikPuan: i,
    skor: skor,
  );
}

/// Menzildeki noktaları skora göre sıralar.
///
/// Sıra: skor (büyük önce) → mesafe (yakın önce) → ad (alfabetik). Son iki
/// kıyas skoru eşit olanlarda kararlı sıra verir; aynı girdi her zaman aynı
/// çıktıyı üretir.
List<CevremdeSonuc> cevremdeSirala(
  double enlem,
  double boylam,
  List<Nokta> noktalar, {
  double menzilM = cevremdeVarsayilanMenzilM,
  int limit = cevremdeVarsayilanLimit,
  CevremdeAgirlik agirlik = varsayilanAgirlik,
}) {
  final sonuc = <CevremdeSonuc>[];
  for (final n in noktalar) {
    final m = mesafeMetre(enlem, boylam, n.enlem, n.boylam);
    if (m > menzilM) continue;
    sonuc.add(cevremdeSkor(n, mesafeM: m, menzilM: menzilM, agirlik: agirlik));
  }
  sonuc.sort((a, b) {
    final s = b.skor.compareTo(a.skor);
    if (s != 0) return s;
    final m = a.mesafeM.compareTo(b.mesafeM);
    if (m != 0) return m;
    return a.nokta.ad.compareTo(b.nokta.ad);
  });
  if (limit > 0 && sonuc.length > limit) {
    return sonuc.sublist(0, limit);
  }
  return sonuc;
}
