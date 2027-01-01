import 'package:flutter/material.dart';

import '../modeller/nokta.dart';
import '../tema.dart';

/// Bölümlü anlatımın başlık listesi.
///
/// Oynatıcıdan ayrı tutuldu: ses motoru (just_audio) platform kanalı ister,
/// bu widget yalnız veriyi çizer. Böylece liste testte sensörsüz/oynatıcısız
/// sınanabilir.
///
/// Dokunulan satır o bölümü çalar; çalan bölüm vurgulanır. Süre, bölüm ses
/// kaydının ölçülmüş `sure_sn` alanından gelir; ölçülmemişse yazılmaz.
class BolumListesi extends StatelessWidget {
  const BolumListesi({
    super.key,
    required this.bolumler,
    required this.parcalar,
    required this.secili,
    this.calisiyor = false,
    this.sec,
  });

  /// Metin bölümleri (`icerik.bolumler`).
  final List<Bolum> bolumler;

  /// Bölüm sırasına göre onaylı ses kayıtları; eksik bölüm olabilir.
  final List<Medya> parcalar;

  /// Çalan ya da seçili bölümün sırası (0 tabanlı).
  final int secili;

  /// Ses çalıyor mu; çalan satırda ekolayzır yerine dolu ikon gösterilir.
  final bool calisiyor;

  /// Satıra dokunulduğunda çağrılır; sıra numarası verilir.
  final void Function(int sira)? sec;

  static String sureMetni(int saniye) {
    final dk = saniye ~/ 60;
    final sn = saniye % 60;
    return '$dk:${sn.toString().padLeft(2, '0')}';
  }

  /// Bölümün ses kaydı var mı.
  Medya? _parca(int sira) {
    for (final p in parcalar) {
      if (p.bolumSira == sira) return p;
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    if (bolumler.length < 2) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (var i = 0; i < bolumler.length; i++)
          _satir(context, i, bolumler[i], _parca(i)),
      ],
    );
  }

  Widget _satir(BuildContext context, int sira, Bolum bolum, Medya? parca) {
    final aktif = sira == secili;
    final varMi = parca != null;
    final renk = aktif ? context.r.orman : context.r.murekkep;
    return InkWell(
      onTap: varMi && sec != null ? () => sec!(sira) : null,
      borderRadius: BorderRadius.circular(8),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 7, horizontal: 4),
        child: Row(
          children: [
            SizedBox(
              width: 26,
              child: aktif
                  ? Icon(
                      calisiyor ? Icons.graphic_eq : Icons.play_arrow,
                      size: 18,
                      color: context.r.orman,
                    )
                  : Text(
                      '${sira + 1}',
                      style: TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: varMi ? context.r.soluk : context.r.cizgi,
                      ),
                    ),
            ),
            Expanded(
              child: Text(
                bolum.baslik,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                  fontSize: 13,
                  fontWeight: aktif ? FontWeight.w600 : FontWeight.w400,
                  color: varMi ? renk : context.r.soluk,
                ),
              ),
            ),
            if (parca?.sureSn != null)
              Text(
                sureMetni(parca!.sureSn!),
                style: TextStyle(fontSize: 11, color: context.r.soluk),
              ),
            if (!varMi)
              Padding(
                padding: const EdgeInsets.only(left: 6),
                child: Text(
                  'ses yok',
                  style: TextStyle(fontSize: 10, color: context.r.cizgi),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
