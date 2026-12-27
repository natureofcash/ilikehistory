# Katkı kuralları

Bu depo I Like History projesine aittir. Katkı göndermeden önce bu sayfayı
okuyun.

## Değiştirmeden önce

1. `docs/durum-20261227.md` — nerede kalındığı.
2. `docs/kabul-tablosu-20261227.md` — 44 maddelik kabul durumu.
3. `docs/veri-modeli.md` — tablolar ve alan sözleşmesi.

Bir işe başlamadan önce hangi kabul maddesine dokunduğunuzu bilin. Belgede
karşılığı olmayan bir iş yapıyorsanız önce belgeye satır ekleyin.

## Değişmez kurallar

- **Doğrulanmamış tarihî bilgi yayına girmez.** Kaynağı gösterilemeyen bilgi
  içeriğe yazılmaz; yazılabiliyorsa `kaynak_dogrulanmali` olarak işaretlenir.
- **Tarihî gerçek ile tahmin ayrı işaretlenir.** Bir yıl, bir bani veya bir olay
  kesin değilse metinde bunu söyleyin.
- **`icerik` ile `nokta` ayrımı korunur.** Özet ve açıklama dil bazında
  `icerik` tablosundadır; `nokta` yalnız konum ve sınıflandırma taşır.
- **Yayın durumu veritabanı kısıtıyla korunur.** `bekliyor | onaylandi |
  reddedildi` kapalı kümesi; onay ve ret için `dogrulayan`, ret için
  `red_gerekcesi` zorunlu.
- **Onaysız ses oynatılmaz.** `Medya.oynatilabilirSes` kapısı ile DB kısıtı
  aynı kuralı tutar.

## Kod

- Python: `server/` altında FastAPI. Okuma sorguları `sorgula()`, yazma
  `calistir()`. `sorgula()` salt okuma sözleşmesini korur.
- Güncelleme fonksiyonları beyaz liste ile çalışır; yalnız izinli alanları
  yazar.
- Flutter: `app/`. Süzgeç ve hesap mantığı widget'tan ayrı, `lib/servisler/`
  altında saf fonksiyon olarak durur ve birim testiyle sınanır.
- Yeni bir SQL parametresi `%(ad)s` biçiminde yazılır. `IS NULL`
  karşılaştırmalarında `::text` cast'i zorunludur (psycopg
  `AmbiguousParameter` hatası).

## Testler

Değişiklikten sonra ikisi de çalıştırılır:

```sh
cd app && C:/Users/Kıvanç/tools/fl test          # flutter test
cd server && .venv/Scripts/python.exe -m pytest tests -q
```

Bir kabul maddesi ancak çalıştığı kanıtlanmışsa ✅ olur. Kod yazıldı ama
cihazda denenmediyse 🟡 ya da ⬜ kalır.

## Commit

- Türkçe, emir kipi, tek satır başlık; gövdede ne ve neden.
- Bir commit bir işi anlatır. Belge güncellemesi ayrı commit olabilir.
- Commit sonrası `docs/kabul-tablosu-20261227.md` ve
  `docs/kontrol-listesi-20261227.md` sayaçları güncellenir.

## Dosya düzeni

- `app/assets/data/noktalar.json` sürümlenir (`.gitignore` istisnası).
  `data/` sürümlenmez.
- `server/yuklemeler/` depoya girmez.
- Üretilen APK, derleme çıktısı ve günlük dosyaları depoya eklenmez.

## Lisans

Kod MIT (bkz. `LICENSE`). İçerik lisansı ayrıdır: Vikipedi metinleri CC BY-SA
4.0, Commons fotoğrafları kendi lisanslarıyla. Künyeyi korumadan içerik
yeniden yayımlanamaz.
