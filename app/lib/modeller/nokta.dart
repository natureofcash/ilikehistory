/// Tarihî nokta modeli. Sunucudan gelen JSON ile birebir eşleşir.
///
/// Alan adları `docs/veri-modeli.md` şemasındaki `nokta` + `icerik` tablolarıyla
/// aynıdır; uygulama yeniden adlandırma yapmaz.
class Nokta {
  final String id;

  /// Sunucudaki okunabilir kimlik; JSON'da yoksa boş.
  final String slug;
  final String ad;
  final double enlem;
  final double boylam;
  final String kategori;
  final String? donem;
  final String sehir;

  /// İlçe (`nokta.ilce`); bilinmiyorsa null. Paylaşım şablonunda alt satırda.
  final String? ilce;
  final int yuruyusYariCapiM;
  final int aracYariCapiM;
  final String? ozet;
  final String? aciklama;

  /// Anlatımın başlığı (`icerik.baslik`); JSON'da yoksa null.
  final String? icerikBaslik;

  /// Sesli anlatım süresi, saniye; yoksa null.
  final int? anlatimSuresiSn;

  /// OpenStreetMap kimliği, örn. `way/363095473`.
  final String? osmKimlik;

  /// `docs/veri-modeli.md` ile aynı: taslak | dogrulama | yayinda | arsiv
  final String yayinDurumu;

  /// İçerik doğrulama durumu: `dogrulanmis` | `onay_bekliyor` |
  /// `kaynak_dogrulanmali`. Belge bölüm 5'in üç renkli etiketi buradan
  /// beslenir. Varsayılan `kaynak_dogrulanmali`: kanıt yoksa kesin gerçek
  /// gibi sunulmaz.
  final String dogrulama;
  final List<String> onemliOlaylar;
  final List<Kaynak> kaynaklar;

  /// Gömülecek YouTube videosu; yoksa null. Yalnız gömme — indirme yok.
  final YoutubeRef? youtubeRef;

  /// Noktanın tüm doğrulanmış videoları. `youtubeRef` ilkini taşır.
  final List<YoutubeRef> youtube;

  /// Noktaya bağlı onaylı dış içerik: haber, belgesel, araştırma, etkinlik,
  /// arşiv, podcast. Onaysız satır JSON'a hiç girmez.
  final List<DisIcerik> disIcerik;

  /// Foto, ses, video, belge ve AR kayıtları; lisans künyesiyle.
  final List<Medya> medya;

  /// Anlatımın başlıklı dilimleri (`icerik.bolumler`). Boşsa metin tek
  /// parçadır; oynatıcı o zaman tek dosya çalar.
  final List<Bolum> bolumler;

  /// Dinlenebilir sesli anlatım: onaylanmış ilk `ses` kaydı; yoksa null.
  /// Bölümlü ses varsa ilk bölüm döner.
  Medya? get sesliAnlatim {
    for (final m in medya) {
      if (m.oynatilabilirSes) return m;
    }
    return null;
  }

  /// Bölüm sırasına göre onaylı ses kayıtları. Bölümlü ses yoksa boş liste.
  List<Medya> get sesBolumleri {
    final liste = medya
        .where((m) => m.oynatilabilirSes && m.bolumSira != null)
        .toList();
    liste.sort((a, b) => a.bolumSira!.compareTo(b.bolumSira!));
    return List.unmodifiable(liste);
  }

  /// Bölümlü ses var mı: en az iki onaylı bölüm sesi.
  bool get bolumluSes => sesBolumleri.length >= 2;

  /// Oynatıcının çalacağı parçalar: bölümlü ses varsa bölümler, yoksa tek ses.
  List<Medya> get sesParcalari {
    if (bolumluSes) return sesBolumleri;
    final tek = sesliAnlatim;
    return tek == null ? const [] : List.unmodifiable([tek]);
  }

  const Nokta({
    required this.id,
    this.slug = '',
    required this.ad,
    required this.enlem,
    required this.boylam,
    required this.kategori,
    required this.sehir,
    this.donem,
    this.yuruyusYariCapiM = 150,
    this.aracYariCapiM = 500,
    this.ozet,
    this.aciklama,
    this.icerikBaslik,
    this.anlatimSuresiSn,
    this.ilce,
    this.osmKimlik,
    this.yayinDurumu = 'taslak',
    this.dogrulama = 'kaynak_dogrulanmali',
    this.onemliOlaylar = const [],
    this.kaynaklar = const [],
    this.youtubeRef,
    this.youtube = const [],
    this.disIcerik = const [],
    this.medya = const [],
    this.bolumler = const [],
  });

  factory Nokta.fromJson(Map<String, dynamic> j, {String? medyaTaban}) {
    return Nokta(
      id: j['id'] as String,
      // Gömülü JSON'da `id` alanı slug'ı taşır (uuid yok); sunucu ikisini
      // ayrı verir. İkisi de tek alana okunur.
      slug: (j['slug'] as String?) ?? (j['id'] as String? ?? ''),
      ad: j['ad'] as String,
      enlem: (j['enlem'] as num).toDouble(),
      boylam: (j['boylam'] as num).toDouble(),
      kategori: (j['kategori'] as String?) ?? 'diger',
      donem: j['donem'] as String?,
      sehir: (j['sehir'] as String?) ?? 'Ankara',
      ilce: j['ilce'] as String?,
      yuruyusYariCapiM: (j['etkilesim_yari_capi_m'] as num?)?.toInt() ?? 150,
      aracYariCapiM: (j['arac_yari_capi_m'] as num?)?.toInt() ?? 500,
      ozet: j['ozet'] as String?,
      aciklama: j['aciklama'] as String?,
      icerikBaslik: j['icerik_baslik'] as String?,
      anlatimSuresiSn: (j['anlatim_suresi_sn'] as num?)?.toInt(),
      osmKimlik: (j['osm_kimlik'] ?? j['osm']) as String?,
      yayinDurumu: (j['yayin_durumu'] as String?) ?? 'taslak',
      dogrulama: (j['dogrulama'] as String?) ?? 'kaynak_dogrulanmali',
      onemliOlaylar: (j['onemli_olaylar'] as List?)
              ?.map((e) => e.toString())
              .toList() ??
          const [],
      kaynaklar: (j['kaynaklar'] as List?)
              ?.whereType<Map>()
              .map((e) => Kaynak.fromJson(Map<String, dynamic>.from(e)))
              .toList() ??
          const [],
      youtubeRef: j['youtube_ref'] is Map
          ? YoutubeRef.fromJson(
              Map<String, dynamic>.from(j['youtube_ref'] as Map))
          : null,
      youtube: (j['youtube'] as List?)
              ?.whereType<Map>()
              .map((e) => YoutubeRef.fromJson(Map<String, dynamic>.from(e)))
              .toList() ??
          const [],
      disIcerik: (j['dis_icerik'] as List?)
              ?.whereType<Map>()
              .map((e) => DisIcerik.fromJson(Map<String, dynamic>.from(e)))
              .toList() ??
          const [],
      medya: (j['medya'] as List?)
              ?.whereType<Map>()
              .map((e) => Medya.fromJson(Map<String, dynamic>.from(e),
                  taban: medyaTaban))
              .toList() ??
          const [],
      bolumler: (j['bolumler'] as List?)
              ?.whereType<Map>()
              .map((e) => Bolum.fromJson(Map<String, dynamic>.from(e)))
              .toList() ??
          const [],
    );
  }

  /// Fotoğraf kayıtları — ses ve diğer türler ayıklanır.
  List<Medya> get fotograflar =>
      medya.where((m) => m.fotograf).toList(growable: false);

  /// Güncel fotoğraflar: arşiv olmayanlar. Kartlar bunu gösterir.
  List<Medya> get guncelFotograflar =>
      fotograflar.where((m) => !m.arsiv).toList(growable: false);

  /// Arşiv fotoğrafları, çekim yılına göre eskiden yeniye (E1).
  List<Medya> get arsivFotograflari {
    final liste = fotograflar.where((m) => m.arsiv).toList();
    liste.sort((a, b) => (a.cekimYili ?? 0).compareTo(b.cekimYili ?? 0));
    return List.unmodifiable(liste);
  }

  /// Geçmiş–bugün karşılaştırması yapılabilir mi: en az bir arşiv fotoğrafı
  /// VE en az bir güncel fotoğraf olmalı. E3 ekranı bunu sorar.
  bool get karsilastirilabilir =>
      arsivFotograflari.isNotEmpty && guncelFotograflar.isNotEmpty;

  /// İçerik yayına çıkabilir mi: durum `yayinda` VE metin dolu olmalı.
  bool get yayinaHazir =>
      yayinDurumu == 'yayinda' && ozet != null && aciklama != null;

  /// Metin var ama uzman onayı yok: gösterilir, "onay bekliyor" rozetiyle.
  bool get onayBekliyor =>
      yayinDurumu == 'dogrulama' && ozet != null && aciklama != null;

  /// Doğrulama seviyesi (belge bölüm 5): üç durum, üç renk.
  ///
  /// `dogrulanmis` → yeşil, `onay_bekliyor` → sarı, `kaynak_dogrulanmali`
  /// → kırmızı. Bilinmeyen değer "doğrulanmamış" sayılır: kanıt yoksa
  /// kesin gerçek gibi sunulmaz.
  ///
  /// Sunucu `/veri-seti` ucu bu alanı `editor` / `kaynak_dogrulanmali`
  /// olarak veriyor (kim doğruladı); `editor` de doğrulanmış sayılır.
  DogrulamaSeviyesi get dogrulamaSeviyesi => switch (dogrulama) {
        'dogrulanmis' || 'editor' => DogrulamaSeviyesi.dogrulanmis,
        'onay_bekliyor' => DogrulamaSeviyesi.inceleniyor,
        _ => DogrulamaSeviyesi.dogrulanmamis,
      };

  /// Hiç içerik yok: yalnız "kaynak doğrulanmalı" kutusu çıkar.
  bool get icerikYok => !yayinaHazir && !onayBekliyor;
}

/// İçerik kaynağı. `docs/veri-modeli.md` `kaynak` tablosuyla aynı alanlar.
class Kaynak {
  final String tur;
  final String kurum;
  final String baslik;
  final int? yil;
  final String? url;

  const Kaynak({
    required this.tur,
    required this.kurum,
    required this.baslik,
    this.yil,
    this.url,
  });

  factory Kaynak.fromJson(Map<String, dynamic> j) => Kaynak(
        tur: (j['tur'] as String?) ?? 'website',
        kurum: (j['kurum'] as String?) ?? '',
        baslik: (j['baslik'] as String?) ?? '',
        yil: (j['yil'] as num?)?.toInt(),
        url: j['url'] as String?,
      );
}

/// Medya kaydı. `docs/veri-modeli.md` `medya` tablosuyla aynı alanlar.
///
/// Lisans kapalı kümedir; künye olmadan fotoğraf gösterilmez.
class Medya {
  final String tur;

  /// `bekliyor` | `onaylandi` | `reddedildi` — C2 doğrulama kuyruğu.
  final String dogrulama;
  final String dosyaYolu;
  final String lisans;
  final String? lisansSurum;
  final String lisansMetni;
  final String? lisansUrl;
  final String? kaynakUrl;
  final String? yukleyen;

  /// Çekim tarihi (ISO 8601). Arşiv fotoğrafında dolu; E1/E2.
  final String? cekimAt;

  /// `null` = güncel fotoğraf, `arsiv` = tarihî arşiv görseli.
  final String? arsivTuru;

  /// Fotoğrafın çekildiği kamera yönü, 0–360 derece. Bilinmiyorsa `null`;
  /// E2 — açı eşleşmesi bu alandan hesaplanır.
  final double? kameraYonu;

  /// Ses kaydının ait olduğu bölüm sırası (0 tabanlı). Tek parça seste null.
  final int? bolumSira;

  /// Ses kaydının bölüm başlığı; `bolumSira` doluysa dolu.
  final String? bolumBaslik;

  /// Ses kaydının süresi, saniye; ölçülmemişse null.
  final int? sureSn;

  const Medya({
    required this.tur,
    required this.dosyaYolu,
    required this.lisans,
    required this.lisansMetni,
    this.dogrulama = 'bekliyor',
    this.lisansSurum,
    this.lisansUrl,
    this.kaynakUrl,
    this.yukleyen,
    this.cekimAt,
    this.arsivTuru,
    this.kameraYonu,
    this.bolumSira,
    this.bolumBaslik,
    this.sureSn,
  });

  factory Medya.fromJson(Map<String, dynamic> j, {String? taban}) {
    final ham = (j['dosya_yolu'] as String?) ?? '';
    return Medya(
      tur: (j['tur'] as String?) ?? 'foto',
      // Sunucu göreli adres döner (`/medya-dosya/x.mp3`); oynatıcı mutlak
      // adres ister. Gömülü JSON'da adres zaten https olduğu için dokunulmaz.
      dosyaYolu: ham.startsWith('/') && taban != null ? '$taban$ham' : ham,
      lisans: (j['lisans'] as String?) ?? 'bilinmiyor',
      dogrulama: (j['dogrulama'] as String?) ?? 'bekliyor',
      lisansSurum: j['lisans_surum'] as String?,
      lisansMetni: (j['lisans_metni'] as String?) ?? '',
      lisansUrl: j['lisans_url'] as String?,
      kaynakUrl: j['kaynak_url'] as String?,
      yukleyen: (j['sanatci'] as String?) ?? (j['yukleyen'] as String?),
      cekimAt: j['cekim_at'] as String?,
      arsivTuru: j['arsiv_turu'] as String?,
      kameraYonu: (j['kamera_yonu'] as num?)?.toDouble(),
      bolumSira: (j['bolum_sira'] as num?)?.toInt(),
      bolumBaslik: j['bolum_baslik'] as String?,
      sureSn: (j['sure_sn'] as num?)?.toInt(),
    );
  }

  bool get fotograf => tur == 'foto' && dosyaYolu.startsWith('http');

  /// Oynatılabilir ses: tür `ses`, adres dolu, doğrulama `onaylandi`.
  ///
  /// Onaylanmamış ses çalınmaz: `bekliyor` ya da `reddedildi` satır oynatıcıya
  /// hiç gitmez.
  bool get oynatilabilirSes =>
      tur == 'ses' &&
      dosyaYolu.isNotEmpty &&
      dogrulama == 'onaylandi';

  /// Künyede görünen tek satır: sanatçı · lisans.
  String get kunye =>
      [yukleyen, lisansMetni].whereType<String>().where((e) => e.isNotEmpty).join(' · ');

  /// Arşiv görseli mi — karşılaştırma ekranı bunu arar (E1).
  bool get arsiv => arsivTuru == 'arsiv';

  /// Çekim yılı. Tarih yoksa `null`; yıl uydurulmaz.
  int? get cekimYili {
    final ham = cekimAt;
    if (ham == null || ham.length < 4) return null;
    return int.tryParse(ham.substring(0, 4));
  }

  /// Kartlarda kullanılacak küçük görsel adresi.
  ///
  /// Wikimedia tam boy görseli 6 MB'a çıkabiliyor; kart 168 px yüksekliğinde,
  /// tam boyu indirmek boşuna. Commons küçük boy adresi
  /// `/thumb/<a>/<ab>/<ad>/500px-<ad>` biçiminde ve yalnız belirli
  /// genişlikleri kabul ediyor (250/330/500); 512 ve üstü 400 dönüyor.
  /// Wikimedia dışı adresler olduğu gibi döner.
  String get kucukAdres {
    final u = Uri.tryParse(dosyaYolu);
    if (u == null || u.host != 'upload.wikimedia.org') return dosyaYolu;
    final parcalar = u.path.split('/');
    // `/wikipedia/commons/<a>/<ab>/<ad>` — zaten `thumb` içereni yeniden kurma.
    if (parcalar.length < 6 || parcalar.contains('thumb')) return dosyaYolu;
    final ad = parcalar.last;
    final onek = parcalar.sublist(0, parcalar.length - 3).join('/');
    final a = parcalar[parcalar.length - 3];
    final ab = parcalar[parcalar.length - 2];
    return '${u.scheme}://${u.host}$onek/thumb/$a/$ab/$ad/500px-$ad';
  }
}

/// Anlatımın başlıklı bir dilimi (`icerik.bolumler`).
///
/// Bölümler tam metnin dilimleridir; ayrı yazılmış ikinci bir metin yoktur.
/// Ses her bölümden ayrı üretilir, oynatıcı bölümleri sırayla çalar.
class Bolum {
  final String baslik;
  final String metin;

  const Bolum({required this.baslik, required this.metin});

  factory Bolum.fromJson(Map<String, dynamic> j) => Bolum(
        baslik: (j['baslik'] as String?) ?? '',
        metin: (j['metin'] as String?) ?? '',
      );

  bool get gecerli => baslik.isNotEmpty && metin.isNotEmpty;
}

/// Belge bölüm 5: içerik doğrulama seviyesi.
///
/// Doğrulanmamış içerik yasak değil; yalnızca kesin tarihsel gerçek gibi
/// sunulmaz. Rivayet, iddia veya kanıtlanmamış anlatı olarak işaretlenir.
enum DogrulamaSeviyesi {
  dogrulanmis,
  inceleniyor,
  dogrulanmamis;

  /// Kullanıcıya gösterilen kısa etiket.
  String get etiket => switch (this) {
        DogrulamaSeviyesi.dogrulanmis => 'Doğrulanmış',
        DogrulamaSeviyesi.inceleniyor => 'İnceleniyor',
        DogrulamaSeviyesi.dogrulanmamis => 'Doğrulanmamış',
      };

  /// Tek satırlık açıklama; kart altında görünür.
  String get aciklama => switch (this) {
        DogrulamaSeviyesi.dogrulanmis =>
          'Güvenilir kaynaklarla teyit edilmiş bilgi.',
        DogrulamaSeviyesi.inceleniyor =>
          'Kaynak araştırması sürüyor; belirsizlik açıkça anlatılır.',
        DogrulamaSeviyesi.dogrulanmamis =>
          'Rivayet, iddia veya kanıtlanmamış anlatı; kesin gerçek değildir.',
      };
}

/// Dış içerik kaydı: bir noktaya bağlı haber, belgesel, araştırma, etkinlik,
/// arşiv veya podcast. `dis_icerik` tablosuyla aynı alanlar.
///
/// Yalnız onaydan geçmiş satır uygulamaya gelir; `dogrulama` alanı JSON'da
/// taşınmaz çünkü onaysız satır hiç yazılmaz.
class DisIcerik {
  /// `haber` | `belgesel` | `arastirma` | `etkinlik` | `arsiv` | `podcast`
  final String tur;
  final String baslik;

  /// Yayıncı, kanal veya kurum adı.
  final String kaynakAd;
  final String url;

  /// Yayın tarihi (ISO 8601); arşivde bilinmeyebilir.
  final String? yayinAt;
  final String dil;

  const DisIcerik({
    required this.tur,
    required this.baslik,
    required this.kaynakAd,
    required this.url,
    this.yayinAt,
    this.dil = 'tr',
  });

  factory DisIcerik.fromJson(Map<String, dynamic> j) => DisIcerik(
        tur: (j['tur'] as String?) ?? 'haber',
        baslik: (j['baslik'] as String?) ?? '',
        kaynakAd: (j['kaynak_ad'] as String?) ?? '',
        url: (j['url'] as String?) ?? '',
        yayinAt: j['yayin_at'] as String?,
        dil: (j['dil'] as String?) ?? 'tr',
      );

  bool get gecerli => baslik.isNotEmpty && url.startsWith('http');

  /// Yayın yılı; tarih yoksa null. Yıl uydurulmaz.
  int? get yayinYili {
    final ham = yayinAt;
    if (ham == null || ham.length < 4) return null;
    return int.tryParse(ham.substring(0, 4));
  }

  /// Türün Türkçe etiketi; rozetlerde görünür.
  String get turEtiketi {
    switch (tur) {
      case 'haber':
        return 'Haber';
      case 'belgesel':
        return 'Belgesel';
      case 'arastirma':
        return 'Araştırma';
      case 'etkinlik':
        return 'Etkinlik';
      case 'arsiv':
        return 'Arşiv';
      case 'podcast':
        return 'Podcast';
      default:
        return 'İçerik';
    }
  }

  /// Künyede görünen tek satır: kaynak · yıl.
  String get kunye =>
      [kaynakAd, yayinYili?.toString()].whereType<String>().where((e) => e.isNotEmpty).join(' · ');
}

/// YouTube başvurusu. Yalnız gömme oynatılır; indirme, önbellek veya
/// çevrimdışı paket yok (YouTube Developer Policies).
class YoutubeRef {
  /// Video kimliği, örn. `dQw4w9WgXcQ`.
  final String videoId;

  /// Künyede görünen başlık.
  final String baslik;

  /// Kanal veya yayıncı adı.
  final String? kanal;

  /// Yayın yılı.
  final int? yil;

  /// Videoda anlatılan konunun zaman aralığı, serbest metin.
  final String? donem;

  const YoutubeRef({
    required this.videoId,
    required this.baslik,
    this.kanal,
    this.yil,
    this.donem,
  });

  factory YoutubeRef.fromJson(Map<String, dynamic> j) => YoutubeRef(
        videoId: (j['video_id'] as String?) ?? '',
        baslik: (j['baslik'] as String?) ?? '',
        kanal: j['kanal'] as String?,
        yil: (j['yil'] as num?)?.toInt(),
        donem: j['donem'] as String?,
      );

  bool get gecerli => videoId.isNotEmpty && baslik.isNotEmpty;

  /// Künyede gösterilecek tek satır: kanal · yıl · dönem.
  String get kunye =>
      [kanal, yil?.toString(), donem].whereType<String>().join(' · ');

  /// Tarayıcıda açılacak adres.
  String get izlemeAdresi => 'https://www.youtube.com/watch?v=$videoId';
}
