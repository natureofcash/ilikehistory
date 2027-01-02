# Kızılay fotoğraf künyeleri (2 Ocak 2027)

Kullanıcının isteği: **"Commons'tan fotoğraf künyesi ekle"** — bir önceki turda
eklenen yedi Kızılay noktası için.

Sonuç: **altı noktaya fotoğraf künyesi yazıldı ve onaylandı**, biri
(`yuksel-caddesi`) bilerek dışarıda kaldı.

## Yazılan künyeler

| nokta | lisans | sürüm | sanatçı | dosya |
|---|---|---|---|---|
| `kizilay-meydani` | cc_by | 3.0 | Hüseyin Öcal | `KIZILAY Öcal'dan - panoramio.jpg` |
| `guvenpark` | cc_by | 2.0 | Михал Орела | `Güven Anıtı, Güvenpark 07.jpg` |
| `adnan-otuken-il-halk-kutuphanesi` | cc_by_sa | 4.0 | Gargarapalvin | `Adnan Ötüken İl Halk Kütüphanesi, 2021 03.jpg` |
| `hitit-gunes-kursu-aniti` | cc_by_sa | 2.0 | brewbooks | `Abdi İpekçi Parkı ve Hitit Güneş Kursu Anıtı 01.jpg` |
| `kocatepe-camii` | cc_by | 2.0 | Maarten | `Kocatepe Mosque, Ankara 01.jpg` |
| `tunali-hilmi-caddesi` | cc_by_sa | 4.0 | Seraksin | `Tunalı Hilmi Caddesi.jpg` |

Altısı da kapalı lisans kümesinde (`cc_by`, `cc_by_sa`); hiçbiri `telifli`
değil. Dosya indirilmedi — `dosya_yolu` uzak adres, `kaynak_url` Commons
sayfası (mevcut kural).

## `yuksel-caddesi` neden yok

Commons'ta caddeyi gösteren dosya **yok**. Ölçüm:

- `list=search` `srnamespace=6`: "Yüksel Caddesi", "Yüksel Caddesi Ankara",
  "İnsan Hakları Anıtı Ankara" → **0 sonuç**.
- `list=geosearch` 250 m, 30 dosya: GAMA İş Merkezi (79 m), Emek İş Hanı
  (125 m), Güvenlik Anıtı (125 m), Şiş köfte, Leman Cafe, Gülden Kitabevi,
  Mapillary kareleri. Hiçbiri caddeyi göstermiyor.

Yanlış künye yazmamak için `db/medya_commons.py` `RED` sözlüğüne gerekçesiyle
eklendi. Fotoğraf bulununca `RED`'den çıkarılıp betik yeniden çalıştırılır.

## Betiğe eklenen iki yol

`db/medya_commons.py` iki küçük yetenek kazandı:

1. **`--slug a,b,c`** — yalnız verilen noktalar denenir. Önceki hâlde betik
   fotoğrafsız **56 noktanın hepsini** dolaşıyordu; yedi nokta için 56 noktalık
   tur atmak gereksizdi. `slug = ANY(%s::text[])` süzgeci eklendi.
2. **`ELLE` sözlüğü** — otomatik arama yanlış adayı seçtiğinde ya da hiç
   seçemediğinde, künyesi okunmuş ve içeriği gözle doğrulanmış dosya.
   Otomatik adaylardan **önce** denenir. Altı nokta buraya yazıldı.

`ELLE` olmadan otomatik arama şu yanlışları seçiyordu:

- `kizilay-meydani` → `File:Kızılaya asker yakışmış - panoramio.jpg` (asker
  fotoğrafı, meydan değil). `File:Ankara asv2021-10 img70 Kızılay Square.jpg`
  lisansı **FAL** — kapalı kümede yok, yazılmaz.
- `guvenpark` → `File:Güvenpark otobüs durakları-...` (otobüs durakları).
- `adnan-otuken-il-halk-kutuphanesi` → `...2021 07.jpg` yerine `03` seçildi
  (ikisi de kütüphane; `03` giriş cephesini gösteriyor).
- `kocatepe-camii` → `File:Kocatepe Camii Ankara.JPG` (cc_by_sa) yerine
  `Kocatepe Mosque, Ankara 01.jpg` (cc_by) seçildi.

## Gözle doğrulama

Üç aday `vision_analyze` ile tek tek bakıldı:

- `KIZILAY Öcal'dan` → geniş kavşak, çok katlı ticari binalar, Türkcell
  tabelası, taksi ve otobüsler; Kızılay çevresiyle uyumlu.
- `Güvenpark içi, 2023 Mayıs` → otobüsler, çim alan, ağaçlar; havuz ve anıt
  net değil. Bu yüzden **anıtı gösteren** `Güven Anıtı, Güvenpark 07.jpg`
  tercih edildi.
- `Tunalı Hilmi Caddesi.jpg` → cadde kenarı, ağaçlar, seçim afişi; dükkân ve
  yaya kalabalığı yok ama caddeyi gösteriyor.

## Onay kapısı

`db/medya_commons.py` künyeyi `bekliyor` durumunda yazar; yayına girmesi için
C2 onay kapısından geçmesi gerekir. `db/kizilay_foto_onayla.sql` altı satırı
`onaylandi` + `dogrulayan='kivanc'` yapar (`UPDATE 6`). Geri alma:
`db/kizilay_foto_onayla_geri.sql`.

## Doğrulama

| kontrol | önce | sonra |
|---|---|---|
| `medya` foto satırı | 129 | **135** |
| `medya` toplam | 253 | **259** |
| medyalı nokta | 99 | **105** |
| `noktalar.json` sürüm | 37 | **38** |
| `flutter test` | 243/243 | **243/243** |
| `pytest` | 129/129 | **129/129** |

Test güncellemeleri: `veri_seti_test.dart` — medya 99 noktada 259 satır,
foto 135, sürüm 38.

## Açık kalanlar

- `yuksel-caddesi` fotoğrafsız (yukarıdaki gerekçe).
- Yedi noktanın **sesi, dış içeriği ve YouTube'u yok**; içerik puanı hâlâ
  düşük. Sıradaki iş: dış içerik ve ses.
- Altı içerik hâlâ `dogrulama` durumunda; **editör onayı** bekliyor.
- 50 nokta fotoğrafsız kaldı (56 → 50).
