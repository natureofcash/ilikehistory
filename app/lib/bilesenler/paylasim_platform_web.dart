import 'dart:js_interop';
import 'dart:typed_data';

import 'package:web/web.dart' as web;

/// Web'de paylaşım: Web Share API dosya paylaşımını destekliyorsa sistem
/// paylaşım sayfası açılır; desteklemiyorsa PNG indirilir.
///
/// Dönen değerler: `paylasildi` · `indirildi` · `paylasilamaz`.
Future<String> paylasBayt(
  Uint8List bayt,
  String dosyaAdi,
  String baslik,
  String metin,
) async {
  final navigator = web.window.navigator;
  try {
    final dosya = web.File(
      [bayt.toJS].toJS,
      dosyaAdi,
      web.FilePropertyBag(type: 'image/png'),
    );
    final veri = web.ShareData(
      files: [dosya].toJS,
      title: baslik,
      text: metin,
    );
    if (navigator.canShare(veri)) {
      await navigator.share(veri).toDart;
      return 'paylasildi';
    }
  } catch (_) {
    // Kullanıcı iptal etti ya da tarayıcı reddetti: indirmeye düşülür.
  }
  _indir(bayt, dosyaAdi);
  return 'indirildi';
}

void _indir(Uint8List bayt, String ad) {
  final blob = web.Blob(
    [bayt.toJS].toJS,
    web.BlobPropertyBag(type: 'image/png'),
  );
  final url = web.URL.createObjectURL(blob);
  final bag = web.document.createElement('a') as web.HTMLAnchorElement
    ..href = url
    ..download = ad;
  bag.click();
  web.URL.revokeObjectURL(url);
}
