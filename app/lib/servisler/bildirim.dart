import 'package:flutter_local_notifications/flutter_local_notifications.dart';

/// Yerel bildirim köprüsü. Yaklaşınca uyarı buradan çıkar.
///
/// Kural: aynı nokta için tekrar bildirim `KonumIzleyici` tarafından
/// engellenir; bu sınıf yalnız gösterir.
class BildirimServisi {
  static const _kanalId = 'yaklasma';
  static const _kanalAd = 'Yaklaşma bildirimleri';

  final _eklenti = FlutterLocalNotificationsPlugin();
  bool _hazir = false;

  Future<void> baslat() async {
    if (_hazir) return;
    const android = AndroidInitializationSettings('@mipmap/ic_launcher');
    const ayar = InitializationSettings(android: android);
    await _eklenti.initialize(ayar);

    final kanal = _eklenti
        .resolvePlatformSpecificImplementation<
            AndroidFlutterLocalNotificationsPlugin>();
    await kanal?.createNotificationChannel(
      const AndroidNotificationChannel(
        _kanalId,
        _kanalAd,
        description: 'Yakınındaki tarihî nokta için tek seferlik uyarı.',
        importance: Importance.high,
      ),
    );
    await kanal?.requestNotificationsPermission();
    _hazir = true;
  }

  /// `id` nokta kimliğinden türetilir: aynı nokta aynı bildirim yuvasını kullanır.
  Future<void> goster({
    required int id,
    required String baslik,
    required String govde,
  }) async {
    if (!_hazir) await baslat();
    await _eklenti.show(
      id,
      baslik,
      govde,
      const NotificationDetails(
        android: AndroidNotificationDetails(
          _kanalId,
          _kanalAd,
          channelDescription: 'Yakınındaki tarihî nokta için tek seferlik uyarı.',
          importance: Importance.high,
          priority: Priority.high,
          styleInformation: BigTextStyleInformation(''),
        ),
      ),
    );
  }

  Future<void> temizle() => _eklenti.cancelAll();
}
