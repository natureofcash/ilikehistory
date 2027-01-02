import 'dart:async';

import 'package:geolocator/geolocator.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../modeller/nokta.dart';
import 'bildirim.dart';
import 'mesafe.dart';
import 'nokta_deposu.dart';

/// Konum izleyici: izni yönetir, konumu dinler, tetiklenen noktayı bildirir.
///
/// Gizlilik kuralları (docs/proje-karti.md §7):
/// - İzin yalnız kullanıcı açıkça istediğinde istenir.
/// - Takip kullanıcı tarafından durdurulabilir.
/// - Konum geçmişi tutulmaz; yalnız "son bildirilen nokta" kimliği saklanır.
class KonumIzleyici {
  KonumIzleyici({
    required this.depo,
    required this.bildirim,
  });

  final NoktaDeposu depo;
  final BildirimServisi bildirim;

  StreamSubscription<Position>? _abonelik;
  static const _sonBildirimAnahtar = 'son_bildirim_nokta';
  static const _bildirimAraligiSaat = 24;

  /// Son okunan konum; hiç okunmadıysa null. Ekran listeyi buna göre süzer.
  Position? _sonKonum;
  Position? get sonKonum => _sonKonum;

  final _konumDenetleyici = StreamController<Position>.broadcast();

  /// Her yeni konumda bir kez yayın yapar; ekran `accuracy` ve merkezi buradan alır.
  Stream<Position> get konumAkisi => _konumDenetleyici.stream;

  bool get calisiyor => _abonelik != null;

  /// İzin durumunu döndürür; gerekirse ister.
  Future<KonumDurumu> izinDurumu({bool iste = false}) async {
    final acik = await Geolocator.isLocationServiceEnabled();
    if (!acik) return KonumDurumu.servisKapali;

    var izin = await Geolocator.checkPermission();
    if (izin == LocationPermission.denied && iste) {
      izin = await Geolocator.requestPermission();
    }
    switch (izin) {
      case LocationPermission.always:
      case LocationPermission.whileInUse:
        return KonumDurumu.izinli;
      case LocationPermission.deniedForever:
        return KonumDurumu.kaliciRed;
      default:
        return KonumDurumu.izinYok;
    }
  }

  Future<bool> baslat({HareketModu mod = HareketModu.yuruyus}) async {
    if (calisiyor) return true;
    final durum = await izinDurumu(iste: true);
    if (durum != KonumDurumu.izinli) return false;

    await bildirim.baslat();

    const ayar = LocationSettings(
      accuracy: LocationAccuracy.high,
      distanceFilter: 25, // 25 m'de bir güncelle: pil ve gürültü dengesi
    );
    _abonelik = Geolocator.getPositionStream(locationSettings: ayar)
        .listen((konum) => _degerlendir(konum, mod));

    // Akış yalnız hareket edince (25 m) yeni konum verir; ilk sabit konumu
    // ayrıca iste ki liste beklemeden doğru merkeze göre süzülsün.
    try {
      final ilk = await Geolocator.getCurrentPosition(
        desiredAccuracy: LocationAccuracy.high,
        timeLimit: const Duration(seconds: 20),
      );
      await _degerlendir(ilk, mod);
    } catch (_) {
      // İlk konum alınamazsa akıştan gelen ilk konumla devam edilir.
    }
    return true;
  }

  Future<void> durdur() async {
    await _abonelik?.cancel();
    _abonelik = null;
    _sonKonum = null;
  }

  Future<void> _degerlendir(Position konum, HareketModu mod) async {
    _sonKonum = konum;
    if (!_konumDenetleyici.isClosed) _konumDenetleyici.add(konum);
    final tahmin = modTahmin(konum.speed < 0 ? 0 : konum.speed);
    final s = depo.tetiklenen(konum.latitude, konum.longitude, tahmin);
    if (s == null) return;
    if (!await _bildirilebilir(s.nokta)) return;

    await bildirim.goster(
      id: s.nokta.id.hashCode & 0x7fffffff,
      baslik: s.nokta.ad,
      govde: s.nokta.yayinaHazir
          ? (s.nokta.ozet ?? 'Yakınında bir tarihî nokta var.')
          : 'Yakınında bir tarihî nokta var. Anlatımı henüz doğrulanmadı.',
    );
  }

  /// Aynı nokta 24 saat içinde bildirildiyse tekrar gösterme.
  Future<bool> _bildirilebilir(Nokta nokta) async {
    final onbellek = await SharedPreferences.getInstance();
    final ham = onbellek.getString(_sonBildirimAnahtar);
    if (ham == null) {
      await onbellek.setString(
          _sonBildirimAnahtar, '${nokta.id}|${DateTime.now().toIso8601String()}');
      return true;
    }
    final parcalar = ham.split('|');
    if (parcalar.length != 2) return true;
    if (parcalar[0] != nokta.id) {
      await onbellek.setString(
          _sonBildirimAnahtar, '${nokta.id}|${DateTime.now().toIso8601String()}');
      return true;
    }
    final son = DateTime.tryParse(parcalar[1]);
    if (son == null) return true;
    if (DateTime.now().difference(son).inHours >= _bildirimAraligiSaat) {
      await onbellek.setString(
          _sonBildirimAnahtar, '${nokta.id}|${DateTime.now().toIso8601String()}');
      return true;
    }
    return false;
  }

  Future<void> kapat() async {
    await durdur();
    await bildirim.temizle();
  }

  /// Denetleyiciyi kapatır; widget `dispose` içinde çağırır.
  Future<void> eldenCikar() async {
    await durdur();
    await _konumDenetleyici.close();
  }
}

enum KonumDurumu { izinli, izinYok, kaliciRed, servisKapali }

/// Liste merkezi: konum okunduysa o, okunmadıysa Ankara Kale.
///
/// Saf fonksiyon: sensör ve widget gerektirmez, testte doğrudan sınanır.
({double enlem, double boylam}) listeMerkezi({
  double? enlem,
  double? boylam,
}) {
  const varsayilanEnlem = 39.9417;
  const varsayilanBoylam = 32.8644;
  return (
    enlem: enlem ?? varsayilanEnlem,
    boylam: boylam ?? varsayilanBoylam,
  );
}
