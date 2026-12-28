/// E6 — sosyal medya paylaşım kuralı.
///
/// Sunucudaki `server/app/sosyal.py` ile aynı kuralı yazar; iki taraf ayrı
/// ayrı sınanır (`test_sosyal.py`, `sosyal_test.dart`). Ağ isteği yok.
///
/// Doğruluk kuralı (plan satır 187): metin "karşılaştırma" demez; arşiv
/// fotoğrafı kendi yılıyla anılır.
library;

/// Paylaşım bağlantısına eklenen kanal etiketi.
const String sosyalUtm =
    'utm_source={kanal}&utm_medium=social&utm_campaign=ilikehistory';

/// Adrese kanal etiketi ekler; adreste zaten varsa dokunmaz.
String kampanyali(String url, String kanal) {
  if (url.contains('utm_source=')) return url;
  final ayrac = url.contains('?') ? '&' : '?';
  return '$url$ayrac${sosyalUtm.replaceAll('{kanal}', kanal)}';
}

/// Kart ve paylaşım başlığı: yer adı, ilçe, varsa fotoğrafın yılı.
String baslikMetni(String ad, {String? ilce, int? yil}) {
  final parcalar = <String>[ad];
  if (ilce != null && ilce.isNotEmpty) parcalar.add(ilce);
  if (yil != null) parcalar.add('$yil');
  return parcalar.join(' · ');
}

/// Sosyal medya gövde metni. Arşivde "yılında çekilmiş fotoğraf" denir;
/// "o gün ile bugün karşılaştırması" denmez.
String paylasimMetni(
  String ad, {
  String? ilce,
  int? yil,
  bool arsiv = false,
}) {
  final yer = ilce == null || ilce.isEmpty ? ad : '$ad, $ilce';
  final String ilk;
  if (arsiv && yil != null) {
    ilk = '$yer — $yil yılında çekilmiş bir fotoğraf.';
  } else if (yil != null) {
    ilk = '$yer — $yil yılından bir kare.';
  } else {
    ilk = '$yer.';
  }
  return '$ilk Geçtiğin her yerin bir hikâyesi var. '
      '#ILikeHistory #Ankara #Tarih';
}

/// Lisansın istediği atıf satırı: sanatçı · lisans · lisans adresi.
String kunyeMetni(String? sanatci, String? lisansMetni, String? lisansUrl) {
  final parcalar = <String>[
    if (sanatci != null && sanatci.isNotEmpty) sanatci,
    if (lisansMetni != null && lisansMetni.isNotEmpty) lisansMetni,
  ];
  var satir = parcalar.isEmpty ? 'Kaynak bilinmiyor' : parcalar.join(' · ');
  if (lisansUrl != null && lisansUrl.isNotEmpty) satir = '$satir ($lisansUrl)';
  return satir;
}

/// Metin+bağlantı paylaşım adresi sunmayan kanallar: gönderi yalnız
/// uygulamadan yüklenir. Bu iki kanalda metin panoya kopyalanır, site açılır.
const List<String> elleKanallar = ['instagram', 'tiktok'];

/// Kanal başına paylaşım adresi.
Map<String, String> baglantilar(
  String url,
  String baslik,
  String metin, {
  String? gorsel,
  String? video,
}) {
  final kaliplar = <String, String>{
    'x': 'https://twitter.com/intent/tweet?text={t}&url={u}',
    'whatsapp': 'https://wa.me/?text={t}%20{u}',
    'telegram': 'https://t.me/share/url?url={u}&text={t}',
    'facebook': 'https://www.facebook.com/sharer/sharer.php?u={u}',
    'linkedin': 'https://www.linkedin.com/sharing/share-offsite/?url={u}',
    'reddit': 'https://www.reddit.com/submit?url={u}&title={t}',
    'eposta': 'mailto:?subject={t}&body={m}%20{u}',
    // TikTok ve Instagram metin+bağlantı paylaşım adresi sunmuyor: gönderi
    // yalnız uygulamadan yüklenir. Bu iki kanalda metin panoya kopyalanır ve
    // site açılır; kullanıcı yapıştırır.
    'instagram': 'https://www.instagram.com/',
    'tiktok': 'https://www.tiktok.com/upload?lang=tr',
  };
  final cikti = <String, String>{};
  for (final giris in kaliplar.entries) {
    final hedef = kampanyali(url, giris.key);
    cikti[giris.key] = giris.value
        .replaceAll('{u}', Uri.encodeComponent(hedef))
        .replaceAll('{t}', Uri.encodeComponent(baslik))
        .replaceAll('{m}', Uri.encodeComponent(metin));
  }
  if (gorsel != null && gorsel.isNotEmpty) cikti['gorsel'] = gorsel;
  if (video != null && video.isNotEmpty) cikti['video'] = video;
  return cikti;
}
