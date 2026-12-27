/// Kategori süzgecinin saf mantığı.
///
/// Widget'tan ayrı tutulur: hem ekran hem testler aynı fonksiyonu kullanır,
/// böylece süzgeç davranışı arayüz kurulmadan doğrulanabilir.
library;

import '../modeller/nokta.dart';

/// Verilen noktaların kategori adları; çoktan aza, eşitlikte alfabetik.
List<String> kategoriler(List<Nokta> noktalar) {
  final sayim = <String, int>{};
  for (final n in noktalar) {
    sayim[n.kategori] = (sayim[n.kategori] ?? 0) + 1;
  }
  final adlar = sayim.keys.toList()
    ..sort((a, b) {
      final fark = sayim[b]!.compareTo(sayim[a]!);
      return fark != 0 ? fark : a.compareTo(b);
    });
  return adlar;
}

/// Kategoriye göre süz; [kategori] null ise liste olduğu gibi döner.
List<Nokta> kategoriyeGore(List<Nokta> noktalar, String? kategori) {
  if (kategori == null) return noktalar;
  return noktalar
      .where((n) => n.kategori == kategori)
      .toList(growable: false);
}

/// Seçili kategori hâlâ geçerli mi? Yarıçap değişince kategori düşebilir.
String? gecerliKategori(List<String> kategoriler, String? secili) {
  if (secili == null) return null;
  return kategoriler.contains(secili) ? secili : null;
}
