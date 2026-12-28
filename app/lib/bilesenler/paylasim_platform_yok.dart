import 'dart:typed_data';

/// Web dışı platformlarda paylaşım yolu yok.
///
/// Android ve iOS için `share_plus` gerekir; o paket bu turda eklenmedi.
/// Çağıran taraf `paylasilamaz` sonucunu kullanıcıya yazar.
Future<String> paylasBayt(
  Uint8List bayt,
  String dosyaAdi,
  String baslik,
  String metin,
) async {
  return 'paylasilamaz';
}
