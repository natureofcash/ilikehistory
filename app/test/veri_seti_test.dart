import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';
import 'package:ilikehistory/modeller/nokta.dart';
import 'package:ilikehistory/servisler/nokta_deposu.dart';

/// Paket içindeki gerçek veri setini okuyan sözleşme testleri.
///
/// Önbellek hatası (cihazda 15 nokta görünmesi) bu testlerle yakalanır:
/// veri seti 150 nokta olmalı ve yarıçap süzgeci JSON ile uyuşmalı.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  const kaleEnlem = 39.9417;
  const kaleBoylam = 32.8644;

  late List<Nokta> noktalar;
  late List<Map<String, dynamic>> ham;

  setUpAll(() async {
    final metin = await rootBundle.loadString('assets/data/noktalar.json');
    final veri = jsonDecode(metin) as Map<String, dynamic>;
    ham = (veri['noktalar'] as List<dynamic>)
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList(growable: false);
    noktalar = ham
        .map((e) => Nokta.fromJson(e))
        .toList(growable: false);
  });

  test('veri seti 157 nokta ve surum 38', () async {
    final metin = await rootBundle.loadString('assets/data/noktalar.json');
    final veri = jsonDecode(metin) as Map<String, dynamic>;
    expect(veri['surum'], 38);
    expect(noktalar.length, 157);
  });

  test('ilçe dağılımı Çankaya 103 + Altındağ 54, boş yok', () {
    final sayim = <String, int>{};
    for (final n in ham) {
      final anahtar = (n['ilce'] as String?) ?? 'elle';
      sayim[anahtar] = (sayim[anahtar] ?? 0) + 1;
    }
    expect(sayim['Çankaya'], 103);
    expect(sayim['Altındağ'], 54);
    expect(sayim.containsKey('elle'), isFalse,
        reason: 'ilçesi boş nokta kalmamalı: db/ilce_duzelt.sql');
  });

  test('kimlik tekrarı yok', () {
    final kimlikler = noktalar.map((n) => n.id).toSet();
    expect(kimlikler.length, noktalar.length);
  });

  test('koordinatlar Ankara sınırında', () {
    // En güneydeki nokta Gökçehüyük (39.6659) — Gölbaşı yönünde.
    for (final n in noktalar) {
      expect(n.enlem, inInclusiveRange(39.6, 40.1), reason: n.ad);
      expect(n.boylam, inInclusiveRange(32.5, 33.1), reason: n.ad);
    }
  });

  test('yarıçap süzgeci JSON ile uyuşuyor', () {
    final depo = NoktaDeposu(baslangic: noktalar);
    expect(depo.yaricapIcinde(kaleEnlem, kaleBoylam, 500, limit: 500).length, 19);
    expect(depo.yaricapIcinde(kaleEnlem, kaleBoylam, 1000, limit: 500).length, 53);
    expect(depo.yaricapIcinde(kaleEnlem, kaleBoylam, 5000, limit: 500).length, 110);
    expect(
        depo.yaricapIcinde(kaleEnlem, kaleBoylam, 25000, limit: 500).length, 156);
    expect(depo.yaricapIcinde(kaleEnlem, kaleBoylam, 100000, limit: 500).length,
        157);
  });

  test('1 km içindeki ilk üç nokta ve mesafeleri', () {
    final depo = NoktaDeposu(baslangic: noktalar);
    final liste = depo.yaricapIcinde(kaleEnlem, kaleBoylam, 1000, limit: 500);
    expect(liste[0].nokta.ad, 'Ankara Kalesi');
    expect(liste[0].mesafe.round(), 0);
    expect(liste[1].nokta.ad, 'Akkale');
    expect(liste[1].mesafe.round(), 107);
    expect(liste[2].nokta.ad, 'Ahi Elvan Camii');
    expect(liste[2].mesafe.round(), 161);
  });

  test('mesafe sıralaması artan', () {
    final depo = NoktaDeposu(baslangic: noktalar);
    final liste = depo.yaricapIcinde(kaleEnlem, kaleBoylam, 5000, limit: 500);
    for (var i = 1; i < liste.length; i++) {
      expect(liste[i].mesafe >= liste[i - 1].mesafe, isTrue,
          reason: '${liste[i].nokta.ad} sırayı bozuyor');
    }
  });

  test('kategori alanı boş değil', () {
    for (final n in noktalar) {
      expect(n.kategori.isNotEmpty, isTrue, reason: n.ad);
    }
  });

  test('yazılmış anlatım 47 noktada; 30 yayında, 17 doğrulamada', () {
    final yazili = noktalar.where((n) => n.ozet != null && n.aciklama != null);
    expect(yazili.length, 47);
    for (final n in yazili) {
      expect(n.ozet!.length, greaterThan(40), reason: n.ad);
      expect(n.aciklama!.length, greaterThan(150), reason: n.ad);
    }
    final yayinda = noktalar.where((n) => n.yayinaHazir).toList();
    expect(yayinda.length, 30);
    for (final n in yayinda) {
      expect(n.onayBekliyor, isFalse, reason: '${n.ad} hâlâ onay bekliyor');
    }
    final dogrulamada = noktalar.where((n) => n.onayBekliyor).toList();
    expect(dogrulamada.length, 17);
  });

  test('anlatımı olmayan nokta 110 tane ve içeriksiz', () {
    final bos = noktalar.where((n) => n.icerikYok);
    expect(bos.length, 110);
    for (final n in bos) {
      expect(n.ozet, isNull, reason: n.ad);
      expect(n.aciklama, isNull, reason: n.ad);
    }
  });

  test('yayındaki 30 noktanın kaynak künyesi var', () {
    final yazili = noktalar.where((n) => n.yayinaHazir).toList();
    expect(yazili.length, 30);    for (final n in yazili) {
      expect(n.kaynaklar.isNotEmpty, isTrue, reason: '${n.ad} kaynaksız');
      for (final k in n.kaynaklar) {
        expect(k.kurum.isNotEmpty, isTrue, reason: n.ad);
        expect(k.baslik.isNotEmpty, isTrue, reason: n.ad);
      }
    }
  });

  test('medya künyesi 105 noktada ve 259 satır', () {
    final medyali = noktalar.where((n) => n.medya.isNotEmpty).toList();
    expect(medyali.length, 105);
    final satir = noktalar.fold<int>(0, (t, n) => t + n.medya.length);
    expect(satir, 259);
    for (final n in medyali) {
      for (final m in n.medya) {
        if (m.tur != 'foto') continue;
        expect(m.fotograf, isTrue, reason: n.ad);
        expect(m.lisans.isNotEmpty, isTrue, reason: n.ad);
        expect(m.lisansUrl, isNotNull, reason: n.ad);
      }
    }
  });

  test('ses kaydi modelde taniniyor, onaylanmadan oynatilmiyor', () {
    var sesli = 0;
    for (final n in noktalar) {
      for (final m in n.medya) {
        if (m.tur != 'ses') continue;
        sesli++;
        expect(m.dosyaYolu.isNotEmpty, isTrue,
            reason: '${n.ad}: ses adresi bos');
        expect(m.dogrulama, isNotEmpty,
            reason: '${n.ad}: ses dogrulama alani bos');
        if (m.dogrulama != 'onaylandi') {
          expect(m.oynatilabilirSes, isFalse,
              reason: '${n.ad}: onaylanmamis ses oynatilabilir gorunuyor');
        }
      }
      if (!n.medya.any((m) => m.oynatilabilirSes)) {
        expect(n.sesliAnlatim, isNull, reason: '${n.ad}: sesliAnlatim dolu');
      }
    }
    // 120 bölüm sesi (onaylı); tek parça ses satırları silindi.
    expect(sesli, 120);
  });

  test('bölümlü anlatım 30 noktada dört bölüm', () {
    final bolumlu = noktalar.where((n) => n.bolumler.isNotEmpty).toList();
    expect(bolumlu.length, 30);
    var bolum = 0;
    var sesliBolum = 0;
    for (final n in bolumlu) {
      expect(n.bolumler.length, 4, reason: n.ad);
      bolum += n.bolumler.length;
      for (final b in n.bolumler) {
        expect(b.baslik.isNotEmpty, isTrue, reason: n.ad);
        expect(b.metin.isNotEmpty, isTrue, reason: n.ad);
      }
      final parcalar = n.sesParcalari;
      expect(parcalar.length, 4, reason: '${n.ad}: ses parçası');
      expect([for (final p in parcalar) p.bolumSira], [0, 1, 2, 3],
          reason: n.ad);
      for (final p in parcalar) {
        expect(p.sureSn, isNotNull, reason: '${n.ad}: bölüm süresi');
        sesliBolum++;
      }
      final toplam =
          parcalar.fold<int>(0, (t, p) => t + (p.sureSn ?? 0));
      expect(toplam, n.anlatimSuresiSn, reason: '${n.ad}: süre toplamı');
    }
    expect(bolum, 120);
    expect(sesliBolum, 120);
  });

  test('sesli anlatimi olan nokta sayisi 30 ve sureleri olculu', () {
    final sesli = noktalar.where((n) => n.sesliAnlatim != null).toList();
    expect(sesli.length, 30);
    for (final n in sesli) {
      expect(n.sesliAnlatim!.dosyaYolu, isNotEmpty, reason: n.ad);
      expect(n.anlatimSuresiSn, isNotNull, reason: '${n.ad}: sure yok');
      expect(n.anlatimSuresiSn! >= 20 && n.anlatimSuresiSn! <= 600, isTrue,
          reason: '${n.ad}: sure ${n.anlatimSuresiSn} aralik disi');
    }
  });

  test('her medya satirinda dogrulama alani kapali kumeden', () {
    var satir = 0;
    for (final n in noktalar) {
      for (final m in n.medya) {
        satir++;
        expect(
          ['bekliyor', 'onaylandi', 'reddedildi'].contains(m.dogrulama),
          isTrue,
          reason: '${n.ad}: gecersiz dogrulama "${m.dogrulama}"',
        );
      }
    }
    expect(satir, 259);
  });

  test('fotograf kunyesi onayli ve kaynak adresi tasiyor', () {
    var foto = 0;
    for (final n in noktalar) {
      for (final m in n.medya) {
        if (m.tur != 'foto') continue;
        foto++;
        expect(m.dogrulama, 'onaylandi', reason: '${n.ad}: kunye onaysiz');
        expect(m.kaynakUrl ?? m.lisansUrl, isNotNull,
            reason: '${n.ad}: atif adresi yok');
        expect(m.kunye, isNotEmpty, reason: '${n.ad}: kunye satiri bos');
      }
    }
    expect(foto, 135);
  });
}
