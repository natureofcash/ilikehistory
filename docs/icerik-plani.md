# I Like History — İçerik Planı (ilk şehir)

> Sürüm: 25 Aralık 2026 · Durum: öneri, karar bekliyor.

## 1. İlk şehir önerisi

**İstanbul (tarihî yarımada), pilot bölge: Sultanahmet – Sirkeci – Eminönü aksı.**

Gerekçe:
- Nokta yoğunluğu yürüyüş moduna uygun: 100–200 m tetikleme ile art arda keşif mümkün.
- Kurum envanteri erişilebilir: Kültür ve Turizm Bakanlığı tescil kayıtları, Vakıflar
  Genel Müdürlüğü arşivi, İstanbul Büyükşehir Belediyesi kültür envanteri yayınları,
  Kültür Varlıkları ve Müzeler Genel Müdürlüğü verileri.
- Yerli ve yabancı turist aynı anda hedef kitlede; çok dilli içerik için gerçek talep var.
- Ulaşım kolay: saha doğrulaması tek günde yapılabilir.

Alternatifler: **Ankara** (Roma–Selçuklu–Cumhuriyet katmanları, daha az kalabalık),
**Şanlıurfa** (Göbeklitepe aksı, güçlü anlatı), **İzmir** (Efes bağlantısı).

## 2. MVP nokta sayısı

| Aşama | Nokta | İçerik | Süre |
|---|---|---|---|
| Pilot | 15 nokta | 15 Türkçe anlatım + 15 İngilizce | 4–6 hafta |
| MVP | 40 nokta | aynı + 10 kısa anlatım (30–60 sn) | 8–10 hafta |
| Genişleme | 100+ nokta | ikinci şehir | 6 ay |

Pilot 15 nokta ile başlama gerekçesi: bir şehirde "kaliteli deneyim" iddiası 15
doğrulanmış noktayla test edilebilir; 40 nokta yayına kadar içerik borcu birikmez.

## 3. Nokta seçim ölçütleri

1. Yürüme mesafesinde kümelenmiş olmalı (tek rotada 5+ nokta).
2. Kamuya açık, giriş ücreti gerektirmeyen veya ücretsiz saatleri olan yer.
3. Güvenilir kaynakta tanımlı: tescil kaydı, kurum envanteri veya akademik yayın.
4. Görsel arşiv mevcut (eski fotoğraf varsa eski-yeni karşılaştırma yapılabilir).
5. Anlatılacak net bir olay veya kişi var; "genel bilgi" değil hikâye.

## 4. İçerik üretim akışı

```
1. Nokta listesi (editör)            → nokta + koordinat + kategori
2. Kaynak toplama (araştırmacı)      → en az 2 bağımsız kaynak
3. Metin yazımı                      → ozet (bildirim) + aciklama + önemli olaylar
4. Doğrulama (uzman/editoryal)       → yayin_durumu: dogrulama → yayinda
5. Seslendirme                       → kisa / standart / ayrintili
6. Görsel eşleştirme                 → arşiv fotoğrafı + lisans kaydı
7. Saha testi                        → GPS doğruluğu, tetikleme mesafesi, süre
```

Yapay zekâ 3. adımda taslak üretebilir; **4. adım atlanamaz.** Kaynağı gösterilemeyen
cümle metinden çıkarılır.

## 5. Doğrulama kuralları

- Her içerikte en az **iki bağımsız kaynak**; biri kurum envanteri veya akademik yayın.
- Tarih, kişi adı ve olay yılı kaynaktan birebir doğrulanır.
- Tartışmalı konularda "tahmin" veya "tartışmalı" ibaresi zorunlu; iki görüş varsa ikisi de yazılır.
- Efsane/anlatı ile tarihî kayıt ayrı başlıkta verilir.
- Doğrulayan kişi ve tarih `icerik.dogrulayan` / `icerik.dogrulama_at` alanına yazılır.

## 6. Seslendirme

| Tür | Süre | Kullanım |
|---|---|---|
| Kısa | 30–60 sn | Bildirim sonrası ilk temas |
| Standart | 2–3 dk | Varsayılan anlatım |
| Ayrıntılı | 5–10 dk | Müze, uzun ziyaret, eğitim |

Başlangıç: TTS ile üret, uzman onayından geçir; pilot sonunda en çok dinlenen 5 nokta
profesyonel seslendirmeye alınır.

## 7. Maliyet kalemleri (tutar yok — ölçüm gerekiyor)

- Seslendirme: dakika başına stüdyo ücreti
- Arşiv fotoğraf lisansı: kurum bazlı
- Harita API kotası: istek başına
- Sunucu + nesne depolama + CDN: trafik bazlı
- Editoryal denetim: kişi/gün

> Hiçbir tutar ölçüm yapılmadan yazılmaz.

## 8. Karar bekleyenler

1. İlk şehir: İstanbul pilot mu, Ankara mı?
2. Pilot nokta sayısı: 15 mi, 40 mı?
3. Doğrulayıcı kim: içeride mi, dışarıdan uzman mı?
4. İngilizce içerik pilotta olsun mu, Aşama 2'ye mi kalsın?
