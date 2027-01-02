import 'package:flutter/material.dart';

import '../bilesenler/dis_icerik_karti.dart';
import '../bilesenler/dogrulama_etiketi.dart';
import '../bilesenler/karsilastirma_karti.dart';
import '../bilesenler/medya_karti.dart';
import '../bilesenler/model_karti.dart';
import '../bilesenler/paylasim_sayfasi.dart';
import '../bilesenler/ses_karti.dart';
import '../bilesenler/youtube_karti.dart';
import '../bilesenler/youtube_listesi.dart';
import '../modeller/nokta.dart';
import '../tema.dart';
import 'ar_ekrani.dart';

/// Nokta detay ekranı. İçerik doğrulanmadıysa bunu açıkça yazar; uydurma
/// tarihî metin göstermez.
class NoktaDetay extends StatelessWidget {
  const NoktaDetay({
    super.key,
    required this.nokta,
    this.baslangicKarsilastirma,
  });

  /// `?karsilastirma=bolunmus` adres parametresi bunu doldurur; ekran
  /// görüntüsü ve paylaşılan bağlantı için. `null` ise kayıtlı tercih geçerli.
  final KarsilastirmaModu? baslangicKarsilastirma;
  final Nokta nokta;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(nokta.ad, maxLines: 1),
        actions: [
          IconButton(
            tooltip: 'Kamera üstü tarihî görsel',
            onPressed: () => ArEkrani.ac(context, nokta),
            icon: const Icon(Icons.view_in_ar_outlined),
          ),
          IconButton(
            tooltip: 'Paylaşım kartı',
            onPressed: () => PaylasimSayfasi.ac(context, nokta),
            icon: const Icon(Icons.ios_share),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
        children: [
          MvKart(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(
                          color: context.r.kehribar,
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: Text(nokta.donem ?? 'Dönem belirtilmemiş',
                            style: TextStyle(
                                fontSize: 11,
                                color: context.r.murekkep,
                                fontWeight: FontWeight.w600)),
                      ),
                      const Spacer(),
                      Text(nokta.kategori,
                          style: TextStyle(
                              fontSize: 11, color: context.r.soluk)),
                    ],
                  ),
                  const SizedBox(height: 8),
                  DogrulamaEtiketi(seviye: nokta.dogrulamaSeviyesi),
                  const SizedBox(height: 14),
                  if (nokta.yayinaHazir) ...[
                    Text(nokta.ozet!,
                        style: const TextStyle(
                            fontSize: 15, fontWeight: FontWeight.w600)),
                    const SizedBox(height: 10),
                    Text(nokta.aciklama!,
                        style: const TextStyle(fontSize: 13, height: 1.5)),
                  ] else if (nokta.onayBekliyor) ...[
                    Text(nokta.ozet!,
                        style: const TextStyle(
                            fontSize: 15, fontWeight: FontWeight.w600)),
                    const SizedBox(height: 10),
                    Text(nokta.aciklama!,
                        style: const TextStyle(fontSize: 13, height: 1.5)),
                    const SizedBox(height: 12),
                    const _OnayBekliyor(),
                  ] else
                    const _Dogrulanmadi(),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          MvKart(
            child: ListTile(
              leading: const Icon(Icons.my_location),
              title: const Text('Konum'),
              subtitle: Text(
                '${nokta.enlem.toStringAsFixed(5)}, ${nokta.boylam.toStringAsFixed(5)}'
                '\nYürüyüş yarıçapı ${nokta.yuruyusYariCapiM} m · '
                'Araç ${nokta.aracYariCapiM} m',
                style: const TextStyle(fontSize: 12),
              ),
            ),
          ),
          const SizedBox(height: 12),
          if (nokta.karsilastirilabilir) ...[
            KarsilastirmaKarti(
              nokta: nokta,
              baslangicModu: baslangicKarsilastirma,
            ),
            const SizedBox(height: 12),
          ],
          if (nokta.medya.isNotEmpty) ...[
            MedyaKarti(medya: nokta.medya),
            const SizedBox(height: 12),
          ],
          if (nokta.kaynaklar.isNotEmpty) ...[
            _KaynakKart(kaynaklar: nokta.kaynaklar),
            const SizedBox(height: 12),
          ],
          if (nokta.youtubeRef != null) ...[
            YoutubeListesiKarti(
              videolar: nokta.youtube.isNotEmpty
                  ? nokta.youtube
                  : [nokta.youtubeRef!],
              gomulu: YoutubeKarti(ref: nokta.youtubeRef!, kart: false),
            ),
            const SizedBox(height: 12),
          ],
          if (nokta.disIcerik.isNotEmpty) ...[
            DisIcerikKarti(nokta: nokta),
            const SizedBox(height: 12),
          ],
          const SizedBox(height: 12),
          SesKarti(nokta: nokta),
          const SizedBox(height: 14),
          ModelKarti(nokta: nokta),
        ],
      ),
    );
  }
}

class _KaynakKart extends StatelessWidget {
  const _KaynakKart({required this.kaynaklar});

  final List<Kaynak> kaynaklar;

  @override
  Widget build(BuildContext context) {
    return MvKart(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.menu_book_outlined, color: context.r.yosun, size: 18),
              SizedBox(width: 8),
              Text('Kaynak künyesi',
                  style: TextStyle(
                      fontSize: 13, fontWeight: FontWeight.w700)),
            ],
          ),
          const SizedBox(height: 10),
          for (final k in kaynaklar) ...[
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    [k.kurum, k.yil?.toString()]
                        .whereType<String>()
                        .where((e) => e.isNotEmpty)
                        .join(' · '),
                    style: TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: context.r.yosun),
                  ),
                  const SizedBox(height: 2),
                  Text(k.baslik,
                      style: TextStyle(
                          fontSize: 12, height: 1.35, color: context.r.murekkep)),
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _OnayBekliyor extends StatelessWidget {
  const _OnayBekliyor();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: context.r.kagit,
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.fact_check_outlined, color: context.r.yosun, size: 18),
          SizedBox(width: 9),
          Expanded(
            child: Text(
              'Metin editör onayı bekliyor. Kaynak künyesi aşağıda; onay '
              'verilmeden yayına alınmaz.',
              style: TextStyle(fontSize: 11.5, color: context.r.soluk),
            ),
          ),
        ],
      ),
    );
  }
}

class _Dogrulanmadi extends StatelessWidget {
  const _Dogrulanmadi();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFFF3E4DC),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.verified_outlined, color: context.r.kiremit, size: 20),
          SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Kaynak doğrulanmalı',
                    style: TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                        color: context.r.kiremit)),
                SizedBox(height: 4),
                Text(
                  'Bu noktanın anlatımı henüz iki bağımsız kaynakla '
                  'doğrulanmadı. Doğrulanmadan tarihî metin yayımlanmaz.',
                  style: TextStyle(fontSize: 12, color: context.r.murekkep),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
