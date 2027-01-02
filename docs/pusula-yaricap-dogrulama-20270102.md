# Pusula, ortak yarıçap ve doğrulama etiketleri — 2 Ocak 2027

Birinci dalga: üç iş paketi. Belge, ne yapıldığını ve neyin bilerek yapılmadığını
kaydeder.

## 1. Pusula düzeltmesi

Eski kodda beş ayrı sorun vardı. Beşi de kapatıldı.

| # | Sorun (eski) | Düzeltme | Kanıt |
|---|---|---|---|
| 1 | `gercekYon(ham, 0)` — manyetik sapma sıfır | `ankaraSapma = 6.0` sabiti, `gercekYon(ham, ankaraSapma)` | `yon.dart`, `pusula_karti.dart` |
| 2 | `CompassEvent.accuracy` hiç okunmuyordu | `YonGuvenilirligi` sınıfı + kartta uyarı satırı | `yonGuvenilirligi()`, 6 test |
| 3 | `FlutterCompass.events?.listen(...)` aboneliği saklanmıyordu | `StreamSubscription<CompassEvent>? _abonelik` + `dispose()` iptali | `pusula_karti.dart` |
| 4 | Yumuşatma yok, iğne titriyordu | `yonYumusat()` alçak geçiren süzgeç, kısa yay üzerinden | 4 test |
| 5 | `baktiginYonde()` ±30° koni dışındakini **gizliyordu** | `yakinNoktalarSirali()`: öne çıkarır, gizlemez | 5 test |

Beşinci madde belgeyle çelişen tek yerdi: `docs/ar-degerlendirme-20261227.md`
pusulayı "süzgeç değil rehber" diye tanımlıyor, kod ise süzgeç gibi davranıyordu.
Artık kod belgeye uyuyor. `baktiginYonde()` silinmedi — testleri duruyor, koni
davranışı isteyen başka bir çağıran için korundu; pusula kartı artık onu
kullanmıyor.

Sapma değeri **6° doğu** olarak sabit yazıldı. Kaynak: Ankara için manyetik sapma
tahmini (namazvakti.com 2027 tablosu). WMM/IGRF modeliyle doğrulanamadı: NCEI
uç noktası anahtar istedi. Değer sabit olduğu için yıllık kayması (yaklaşık
0,1°/yıl) ihmal edildi; ileride cihazdan veya modelden okunacaksa
`ankaraSapma` tek yerden değiştirilir.

Uyarı eşikleri: `≤15°` iyi, `≤30°` orta, üstü kötü. Android'de `accuracy`
çoğu zaman sabit kodlanmış gelir; bu yüzden uyarı "sensör kesin bozuk" demiyor,
"yön yaklaşıktır" diyor.

## 2. Ortak yarıçap

Üç ayrı yarıçap sistemi vardı:

| Yer | Eski değer | Yeni |
|---|---|---|
| `ana_ekran.dart` keşif kademesi | `[0.5, 1, 5, 25, 100]` km | aynı kaldı, artık **kaynak** |
| `harita_ekrani.dart` | sabit `menzilM: 3000` | `menzilM` parametresi |
| `pusula_karti.dart` | varsayılan `menzilM = 3000` | parametre, haritadan gelir |

Bağ: `_KesfetSekmesi.onYaricap` geri çağrısı → `_AnaEkranState._haritaMenzilM`
→ `HaritaEkrani.menzilM` → `PusulaKarti.menzilM`. Kaydırıcı oynadığında harita
ve pusula aynı değeri kullanır. Varsayılan 3000 m, belgenin önerdiği geniş çevre
keşfiyle uyumlu.

`pusula_karti.dart` varsayılanı **değiştirilmedi** (3000 m): kart tek başına
kullanıldığında da makul bir değer versin.

## 3. Doğrulama etiketleri

Belge bölüm 5: doğrulanmamış içerik yasak değil, ama kesin tarihsel gerçek gibi
sunulmaz.

| Durum | Etiket | Renk | Anlam |
|---|---|---|---|
| `dogrulanmis` | Doğrulanmış | yeşil (yosun) | güvenilir kaynaklarla teyit |
| `onay_bekliyor` | İnceleniyor | sarı (kehribar) | kaynak araştırması sürüyor |
| `kaynak_dogrulanmali` | Doğrulanmamış | kırmızı (kiremit) | rivayet, iddia, kanıtlanmamış |

- `Nokta.dogrulama` alanı modele eklendi (varsayılan `kaynak_dogrulanmali`).
- `Nokta.dogrulamaSeviyesi` getter'ı üç duruma eşler. **Bilinmeyen değer
  doğrulanmamış sayılır**: kanıt yoksa kesin gerçek gibi sunulmaz.
- Sunucunun `/veri-seti` ucu bu alanı `editor` / `kaynak_dogrulanmali` olarak
  veriyor (kim doğruladı). `editor` de doğrulanmış sayılır — eşleme bunu
  kapsıyor, sunucu değiştirilmedi.
- `DogrulamaEtiketi` bileşeni: renk + ikon + etiket + tek satır açıklama. Renk
  tek başına anlam taşımaz, yanında yazı da var (renk körlüğü).
- Nokta detay ekranında dönem/kategori satırının altına yerleştirildi.

## Ölçüm

- `flutter analyze`: **0 hata** (yalnız `youtube_listesi.dart` içinde önceden
  var olan `unused_local_variable` uyarısı).
- `flutter test`: **173/173** (önceki 151 → +22 yeni test).
  - `test/yon_test.dart`: 29 test (önceki 12 → +17).
  - `test/dogrulama_test.dart`: 12 test (yeni dosya).
- `pytest`: değişmedi, sunucu tarafına dokunulmadı.

## Bilerek yapılmayanlar

- `headingForCameraMode` kullanılmadı: kart ekran yönünü bilmiyor, sabit portre
  varsayımı yanlış olurdu.
- Pusula kartına ayar düğmesi eklenmedi; sapma sabit.
- Doğrulama etiketi liste kartlarına (Keşfet/Hikayeler) eklenmedi — yalnız detay
  ekranında. Liste kartları zaten `_OnayBekliyor` rozetiyle ayrı bir kapı taşıyor.
- `docs/kabul-tablosu-20261227.md` sayısı değişmedi (45 madde): bu dalga mevcut
  maddeleri iyileştirdi, yeni madde açmadı.
