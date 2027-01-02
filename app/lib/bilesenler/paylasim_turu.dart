import '../modeller/nokta.dart';

/// Madde 9 — paylaşım türü.
///
/// Nokta detayında tek düğme durur; türü bu sayfa seçtirir. Her tür aynı
/// 1080×1080 kartı üretir, yalnız içeriği değişir.
///
/// **Kapsam sınırı:** backlog'da yedi tür yazılı (fotoğraf, video, AR
/// geçmiş–bugün, sesli anı, kişisel hikâye, gezi rotası, keşif kartı). Hesap
/// gerektirenler (sesli anı, kişisel hikâye, gezi rotası) bu turda yok:
/// `kullanici` tablosu boş, yükleme ucu yok. Video da yok: sunucudaki iki
/// MP4 yalnız iki noktaya ait ve uygulamada oynatıcı yok.
///
/// **Karar korundu:** paylaşım kartı "karşılaştırma" sunmaz (E4 kararı,
/// `docs/kabul-tablosu-20261227.md`). Arşiv + güncel yan yana koyulmaz;
/// karşılaştırma yalnız uygulama içinde `KarsilastirmaKarti` ile yapılır.
enum PaylasimTuru {
  /// Tek fotoğraf: seçilen arşiv veya güncel fotoğraf, künyesiyle.
  fotograf,

  /// Keşif kartı: fotoğraf olmadan nokta adı, özet ve doğrulama durumu.
  kesif,

  /// AR karesi: kullanıcının o an çektiği kare + arşiv katmanı.
  ar;

  String get etiket => switch (this) {
        PaylasimTuru.fotograf => 'Fotoğraf',
        PaylasimTuru.kesif => 'Keşif kartı',
        PaylasimTuru.ar => 'AR karesi',
      };

  String get aciklama => switch (this) {
        PaylasimTuru.fotograf =>
          'Seçilen fotoğraf, çekim yılı ve kaynak künyesiyle.',
        PaylasimTuru.kesif =>
          'Fotoğraf olmadan: nokta adı, ilçe, kategori ve doğrulama durumu.',
        PaylasimTuru.ar =>
          'Kendi karen ile arşiv fotoğrafı tek karede. Kareye konum yazılmaz.',
      };

  /// Bu noktada bu tür kullanılabilir mi?
  ///
  /// `ar` her zaman açık: kamera yoksa paylaşım sayfası arşivle devam eder
  /// ve bunu yazar. `fotograf` için en az bir fotoğraf gerekir; yoksa tür
  /// listede görünmez. `kesif` her zaman açık.
  bool uygun(Nokta nokta) => switch (this) {
        PaylasimTuru.fotograf =>
          nokta.arsivFotograflari.isNotEmpty ||
              nokta.guncelFotograflar.isNotEmpty,
        PaylasimTuru.kesif => true,
        PaylasimTuru.ar => true,
      };

  /// Noktaya göre kullanılabilir türler, bu sırayla.
  static List<PaylasimTuru> uygunlar(Nokta nokta) =>
      values.where((t) => t.uygun(nokta)).toList(growable: false);

  /// Varsayılan tür: fotoğraf varsa fotoğraf, yoksa keşif kartı.
  static PaylasimTuru varsayilan(Nokta nokta) =>
      PaylasimTuru.fotograf.uygun(nokta)
          ? PaylasimTuru.fotograf
          : PaylasimTuru.kesif;
}
