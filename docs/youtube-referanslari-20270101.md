# YouTube referansları — 12 video, 4 nokta

**Tarih:** 1 Ocak 2027 · **Betik:** `db/youtube_doldur.py` · **Doğrulama:** `db/youtube_dogrula.py`

`youtube_ref` tablosu bugüne kadar **0 satırdı**. Bu iş paketi tabloyu doldurdu
ve detay ucuna noktanın tüm videolarını ekledi.

---

## 1. Doğrulama yöntemi

Video kimliği elle yazılmadı. Her aday YouTube **oembed** ucundan geçirildi:

```
GET https://www.youtube.com/oembed?format=json&url=<video adresi>
```

Dönen `title` ve `author_name` doğrudan tabloya yazıldı; başlık uydurulmadı.
oembed 200 dönmezse satır yazılmadı. 12 adayın **12'si** de geçti.

| Nokta | Video | Kanal | Başlık |
|---|---|---|---|
| `ankara-kalesi` | `PUZTemh-2yk` | shadow gamer TR | Ankara Kalesi Belgeseli |
| `ankara-kalesi` | `7hOTuCWw2Qs` | Mehmet Gündüz | Ankaranin tasina bak |
| `ankara-kalesi` | `iN_rsfIfIgc` | iFaruk | ANKARA KALESİ - 4K |
| `ankara-kalesi` | `xWor3MDx4S0` | 3Bilen1Gezen | Ankara Kalesi - Havadan Çekim, Gezi Rehberi |
| `anadolu-medeniyetleri-muzesi` | `meKQO4p2r9s` | TRT 2 | Anadolu Medeniyetleri Müzesi \| Müzelerin Yıldızları \| 2. Bölüm |
| `anadolu-medeniyetleri-muzesi` | `NC_rLfNczCU` | Senem Güler | Anadolu Medeniyetleri Müzesi: 10 Bin Yıllık Tarihin Buluşma Noktası |
| `anadolu-medeniyetleri-muzesi` | `ctGaTvD6zGw` | AAD Kanal | ANADOLU MEDENİYETLERİ MÜZESİ |
| `augustus-tapinagi` | `sVVZ3s0ADkM` | HAMZA BOZKURT | Ankara'daki tarihi imparator Agustus tapınağı |
| `augustus-tapinagi` | `ShRPqhMbxTg` | Numan Koçak | Tarihi Ankara Augustus Tapınağı |
| `augustus-tapinagi` | `dq3oXR6ssqU` | Bülent Hikmet Acar | Augustus Tapınağı; Ankara |
| `haci-bayram-camii` | `caj2js5b_bM` | Numan Koçak | Hacı Bayram Veli Camii ve Türbesi \| Ankara - Ulus |
| `haci-bayram-camii` | `wfUsfr18M_4` | Nil Ceren Ulusoy | Ankara'nın Gizlenen Tarihi: Hacı Bayram Veli Camii'nin Altındaki 2000 Yıllık Sır |

Toplam: **12 satır, 4 nokta**, hepsi `dogrulandi = true`.

## 2. Tablo durumu

```
youtube_ref: 12 satır, 4 farklı nokta, dogrulandi 12/12
```

Kısıtlar yerinde duruyor: `video_id ~ '^[A-Za-z0-9_-]{11}$'`, `UNIQUE (nokta_id, video_id)`.
`db/youtube_doldur.py` `ON CONFLICT (nokta_id, video_id) DO UPDATE` ile yazıyor,
ikinci çalıştırma satır çoğaltmıyor.

## 3. API değişikliği

Detay ucu (`GET /noktalar/{slug}`) artık iki alan taşıyor:

| Alan | Ne | Kaynak |
|---|---|---|
| `youtube_ref` | Tek video (eski alan, korundu) | `dogrulandi DESC, yil DESC NULLS LAST LIMIT 1` |
| `youtube` | **Yeni:** noktanın tüm doğrulanmış videoları | `WHERE dogrulandi ORDER BY yil DESC NULLS LAST, baslik` |

`youtube_ref` geriye dönük uyumluluk için duruyor; `nokta_detay.dart` onu
kullanmaya devam ediyor. Yeni `youtube` listesi uygulama tarafında henüz
okunmuyor.

Ölçüm (canlı, `0.0.0.0:8099`):

```
GET /noktalar/ankara-kalesi
  youtube_ref    PUZTemh-2yk
  youtube        4 video — iN_rsfIfIgc, xWor3MDx4S0, PUZTemh-2yk, 7hOTuCWw2Qs
```

## 4. Testler

`server/tests/test_api.py` — 3 yeni test, `pytest` **122/122**:

| Test | Ne doğruluyor |
|---|---|
| `test_youtube_ref_dolu` | `ankara-kalesi` detayında `youtube_ref` dolu, kimlik 11 karakter, `dogrulandi` true, `youtube` listesinde `youtube_ref` de var |
| `test_youtube_ref_olmayan_nokta` | videosu olmayan noktada `youtube_ref` None, `youtube` boş |
| `test_youtube_dogrulanmamis_gelmez` | `dogrulandi = false` satır listeye ve `youtube_ref`'e girmiyor |

Testler kendi satırını kurar, `finally`'de siler.

## 5. Açık kalan

- **Uygulama `youtube` listesini okumuyor.** `nokta.dart` yalnız `youtube_ref`
  okuyor; çoklu video şeridi eklenmedi.
- **`noktalar.json` youtube taşımıyor.** Gömülü JSON'da `youtube` alanı yok
  (0 nokta); çevrimdışı modda video kartı çıkmıyor.
- **146 noktada video yok.** Yalnız 4 nokta dolduruldu; kalanı arama + oembed
  turu gerektiriyor.
- **`yil` alanı boş.** oembed yıl döndürmüyor; tabloda `yil` NULL, sıralama
  `baslik`'a düşüyor.
- **Lisans/gömme izni denetlenmedi.** YouTube Developer Policies gereği yalnız
  gömme oynatıcı kullanılıyor (`youtube-nocookie`), indirme yok; ama videonun
  üçüncü taraf gömeye açık olup olmadığı ayrı kontrol edilmedi.
