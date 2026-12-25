# I Like History — Anlatım Üretim Planı (yazılı + sesli)

> Sürüm: 25 Aralık 2026 · Durum: **taslak plan, tutar yok**.
> Kural: hiçbir cümle iki bağımsız kaynakla doğrulanmadan yayına girmez
> (`docs/icerik-plani.md` §6).

## 1. İki ayrı iş, tek kaynak metin

Yazılı ve sesli anlatım iki ayrı metin değil. **Tek bir kaynak metin** yazılır,
seslendirme ondan üretilir. Böylece dinleyen ile okuyan aynı şeyi duyar; metin
düzeltilince ses de yeniden üretilir.

```
kaynak metin (tek)  ──►  yazılı anlatım  (ekranda)
                    └──►  sesli anlatım   (dosyaya okunur)
```

Ses dosyası metinden bağımsız düzenlenmez. Metin değişirse `ses_surum` artar,
eski ses arşivlenir.

## 2. Yazılı anlatım — alanlar ve sınırlar

`docs/veri-modeli.md` içindeki `icerik` tablosu zaten bu iş için kurulmuş:

| Alan | Ne yazar | Sınır |
|---|---|---|
| `baslik` | Noktanın tam adı | 60 karakter |
| `ozet` | Bildirim metni, 1–2 cümle | 90–140 karakter |
| `aciklama` | Ana anlatım | 300–400 kelime (standart) |
| `onemli_olaylar` | Madde listesi, yıl + olay | 3–6 madde |
| `anlatim_suresi_sn` | Okuma süresi tahmini | 120–180 (standart) |

Süre ↔ kelime ilişkisi **tahmindir**: Türkçe sakin anlatımda dakikada ~130–150
kelime. 2–3 dakika = yaklaşık 300–400 kelime. Bu sayı ölçümle doğrulanacak
(pilot seslendirmede gerçek süre ölçülür, tabloya yazılır).

### Yazım kuralları

1. **Birinci cümle noktayı görünür kılar**: "Şu an baktığın surların…" gibi.
2. **Tarih, kişi, yıl kaynaktan birebir.** Yuvarlama yok ("yaklaşık 1400'ler" gibi
   ifade kaynakta yoksa yazılmaz).
3. **Efsane ile kayıt ayrı başlık.** `onemli_olaylar` yalnız kayıtlı olayları alır.
4. **Tartışmalı konuda iki görüş de yazılır**, "tartışmalı" ibaresi zorunlu.
5. **Sıfat yığını yok.** "Muhteşem, büyüleyici" gibi değerlendirme yerine olgu.
6. **Kaynağı gösterilemeyen cümle metinden çıkarılır.** Cümle silinir, kaynak
   uydurulmaz.

## 3. Üretim akışı (yazılı)

```
1. Nokta + koordinat        editör
2. Kaynak toplama           araştırmacı — en az 2 bağımsız kaynak
3. Taslak metin             yazar veya yapay zekâ taslağı
4. Doğrulama                uzman/editoryal — yayin_durumu: dogrulama
5. Yayın                    yayin_durumu: yayinda
```

Yapay zekâ **3. adımda** taslak üretebilir. 4. adım atlanamaz. Doğrulayan kişi ve
tarih `icerik.dogrulayan` / `icerik.dogrulama_at` alanına yazılır — yazar ile
onaylayan aynı kişi olamaz.

## 4. Sesli anlatım — üç kademe

`docs/icerik-plani.md` §7 kararı: **pilot TTS ile başlar**, en çok dinlenen 5 nokta
profesyonel seslendirmeye alınır.

| Kademe | Ne zaman | Nasıl |
|---|---|---|
| **1. TTS** | Pilot 15 nokta | Metin → nöral TTS → MP3/Opus. Uzman metni onaylar, sesi dinler |
| **2. Profesyonel** | Pilot sonu, en çok dinlenen 5 | Stüdyo, tek anlatıcı, aynı ton |
| **3. Ayrıntılı** | MVP | Müze ve eğitim için 5–10 dk sürüm |

TTS'in sınırı: tonlama düz olur, özel adları yanlış okuyabilir. Bu yüzden TTS
çıktısı **dinlenerek** onaylanır; yanlış okunan adlar için okunuş sözlüğü tutulur
(`Ayasofya` değil `Hacı Bayram Veli` gibi örneklerde heceleme denemesi).

### Ses dosyası kuralları

| Öğe | Kural | Gerekçe |
|---|---|---|
| Biçim | Opus (`.opus`) ana, AAC (`.m4a`) yedek | Opus aynı kalitede ~%40 küçük; Android destekli |
| Örnekleme | 48 kHz, mono | Konuşma için stereo gereksiz |
| Bit hızı | 32–48 kbps (Opus), 64 kbps (AAC) | 3 dk anlatım ≈ 0,7–1,4 MB |
| Baş/son sessizlik | En çok 300 ms | Bildirim sonrası bekleme olmasın |
| Dosya adı | `<nokta_slug>-<dil>-<tur>-v<surum>.opus` | `ankara-kalesi-tr-standart-v1.opus` |
| Yer | Nesne depolama; `medya.dosya_yolu` anahtarı | `medya` tablosu zaten var |
| Dil | `medya.dil` | Çok dilli içerik ayrı satır |

Ses dosyası `medya` tablosunda `tur = 'ses'`, `sure_sn`, `lisans` ve
`kaynak_kurum` alanlarıyla durur. TTS ise `kaynak_kurum` = kullanılan TTS sağlayıcısı,
`lisans` = sağlayıcının ticari kullanım izni.

## 5. Uygulama tarafı

| Konu | Karar |
|---|---|
| Oynatıcı | `just_audio` (pubspec'te yorum satırında, ses dosyaları gelince açılır) |
| Önbellek | Dinlenen ses cihazda tutulur, tekrar indirilmez |
| Çevrimdışı | `bolge_paketi` içinde ses dosyaları da iner (Ankara paketi) |
| Veri | Yalnız Wi-Fi'de indirme seçeneği |
| Arka plan | Ekran kapanınca ses devam eder; bildirimden kilit ekranı kontrolleri |
| Okuma hızı | 0,8× / 1,0× / 1,25× — pilotta yalnız 1,0× |
| Altyazı | Ses dosyasıyla aynı metin; `aciklama` alanından gelir |

Ses çalarken ekranda metin de durur: kullanıcı hem dinler hem okur. Metin ile ses
aynı kaynaktan geldiği için kayma olmaz.

## 6. Maliyet kalemleri (tutar yok)

- TTS: karakter veya dakika başına
- Profesyonel seslendirme: dakika başına stüdyo + anlatıcı
- Ses mastering / gürültü temizliği: dosya başına
- Nesne depolama + CDN: trafik bazlı
- Editoryal denetim: kişi/gün

> Hiçbir tutar ölçüm yapılmadan yazılmaz (`docs/icerik-plani.md` §8).

## 7. Kararlar

**Verilen**

1. Tek kaynak metin; ses metinden üretilir.
2. Pilot TTS, en çok dinlenen 5 nokta profesyonel seslendirme.
3. Biçim Opus (ana) + AAC (yedek), mono, 48 kHz.
4. Metin onaylanmadan ses üretilmez.

**Bekleyen**

1. TTS sağlayıcısı: bulut TTS mi, cihaz üstü TTS mi? Ticari kullanım izni?
2. Anlatıcı sesi: kadın/erkek, ton (nötr mü anlatı mı)?
3. Okunuş sözlüğünü kim tutacak?
4. Ses dosyaları bölge paketine mi girecek, ayrı mı indirilecek?
5. Profesyonel seslendirme bütçesi ve anlatıcı seçimi.
