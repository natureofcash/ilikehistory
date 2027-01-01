# Dış içerik katmanı — `dis_icerik`

**Tarih:** 1 Ocak 2027 · **Göç:** `db/goc_dis_icerik.sql` · **Uç:** `GET /noktalar/{slug}/dis-icerik`

Bir tarihî noktaya bağlı haber, belgesel, araştırma, etkinlik, arşiv ve podcast
kayıtlarını tek tabloda tutar. Uygulamaya yalnız **onaydan geçmiş** satırlar gider.

---

## 1. Neden `kaynak` tablosu genişletilmedi

`kaynak` tablosu bir noktanın **tarihî iddiasını destekleyen** kaynaktır:
`icerik_id` ile içeriğe bağlıdır, `bagimsiz` alanı taşır, 49 satırı onaylıdır ve
`kaynak` satırı olmadan bir anlatım yayına giremez.

Dış içerik başka bir şeydir:

| | `kaynak` | `dis_icerik` |
|---|---|---|
| Neye bağlı | `icerik` (dil bazında metin) | `nokta` (doğrudan) |
| Amacı | Tarihî iddiayı doğrulamak | Noktayla ilgili dış yayın |
| Zamanla değişir mi | Hayır, sabit referans | Evet, güncel haber eklenir |
| Tarihi geçer mi | Hayır | Evet (haber eskir) |
| Yayın kapısı | `kaynak_dogrulayan_zorunlu` | `dis_icerik_dogrulayan_zorunlu` |

İkisini aynı tabloda tutmak "bu haber noktanın tarihini mi doğruluyor yoksa
sadece ilgili mi" sorusunu cevapsız bırakırdı. Ayrı tablo bu ayrımı koruyor.

## 2. Tablo yapısı

```
dis_icerik
  id             uuid    pk
  nokta_id       uuid    → nokta(id) ON DELETE CASCADE
  tur            text    haber | belgesel | arastirma | etkinlik | arsiv | podcast
  baslik         text    not null
  kaynak_ad      text    not null   -- yayıncı / kanal / kurum
  url            text    not null
  yayin_at       timestamptz        -- arşivde bilinmeyebilir
  dil            text    not null default 'tr'
  dogrulama      text    not null default 'bekliyor'
  dogrulayan     text
  dogrulama_at   timestamptz
  red_gerekcesi  text
  olusturma_at   timestamptz not null default now()
  guncelleme_at  timestamptz not null default now()
```

`kisi_nokta` ve `medya` ile aynı desen: noktaya doğrudan bağ, doğrulama alanları
C2'deki `medya`/`kaynak` ile birebir aynı adları taşır.

## 3. Kısıtlar — canlıda sınandı

| Kısıt | Ne yapıyor | Sınama sonucu |
|---|---|---|
| `dis_icerik_tur_kume` | `tur` kapalı küme | `'baska'` → **hata** |
| `dis_icerik_url_http` | `url` http(s) ile başlamalı | `'a.b/c'` → **hata** |
| `dis_icerik_dogrulayan_zorunlu` | onay/ret bir doğrulayan ister | `onaylandi` + boş → **hata** |
| `dis_icerik_red_gerekcesi_zorunlu` | ret gerekçesiz olamaz | `reddedildi` + boş → **hata** |
| `dis_icerik_nokta_url_tekil` | aynı noktaya aynı bağlantı iki kez | ikinci `INSERT` → **hata** |
| `dis_icerik_dil_bicim` | iki harfli ISO kodu | `'tur'` → **hata** |
| `dis_icerik_yayin_at_aralik` | 1800 – bugün+1 yıl | `now() + 3 year` → **hata** |
| — | geçerli satır | **1 satır** yazıldı, `ROLLBACK` sonrası tablo **0** |

Sınama betiği: `session-home/dis-icerik-kisit.sql`. Yedi ihlalin yedisi de
yakalandı, sekizinci blok geçti, `ROLLBACK` sonrası tablo boş kaldı.

## 4. API ucu

```
GET /noktalar/{slug}/dis-icerik?tur=haber
```

- Yalnız `dogrulama = 'onaylandi'` satırlar döner — onaysız haber uygulamaya gitmez.
- `tur` isteğe bağlı; verilmezse hepsi gelir.
- Sıralama `yayin_at DESC NULLS LAST, baslik`.
- Nokta yoksa **404**.

Ölçüm (canlı, `0.0.0.0:8099`):

| İstek | Sonuç |
|---|---|
| `GET /saglik` | **200** |
| `GET /noktalar/ankara-kalesi/dis-icerik` | **200**, `[]` |
| `GET /noktalar/olmayan-nokta/dis-icerik` | **404** |

Tablo şu an boş: uç çalışıyor, içerik henüz yok.

## 5. Testler

`server/tests/test_api.py` — 4 yeni test, `pytest` **119/119**:

| Test | Ne doğruluyor |
|---|---|
| `test_dis_icerik_bos` | içeriksiz noktada `[]` |
| `test_dis_icerik_404` | olmayan noktada 404 |
| `test_dis_icerik_yalniz_onayli_doner` | onaylı görünür, `bekliyor` görünmez |
| `test_dis_icerik_tur_suzgeci` | `?tur=belgesel` yalnız belgeseli döndürür |

Testler kendi satırını kurar ve `finally` bloğunda siler; gerçek veriye dokunmaz.

## 6. Uygulama tarafı — bağlandı

`db/medya_json.py` deseni izlendi: tablo → JSON → model → kart.

| Katman | Ne |
|---|---|
| `db/dis_icerik_json.py` | `dis_icerik` + `youtube_ref` → `noktalar.json`; yalnız `onaylandi` / `dogrulandi` satır yazılır |
| `Nokta.disIcerik` | JSON `dis_icerik` dizisi; alan yoksa boş liste |
| `Nokta.youtube` | JSON `youtube` dizisi; `youtubeRef` ilkini taşır (geriye dönük uyumluluk) |
| `DisIcerikKarti` | Detay ekranında "Çevremde" kartı; tür rozeti + künye + başlık, dokununca tarayıcı |
| `YoutubeListesiKarti` | İlk video gömülü oynatıcı, kalanı liste satırı |

Kapı modelde de var: `DisIcerik.gecerli` (başlık dolu + `http` adres) ve
`YoutubeRef.gecerli` (11 karakter kimlik + başlık) geçmeyen satır çizilmez.
Onaysız dış içerik JSON'a hiç yazılmadığı için uygulamaya da gelmiyor.

`surum` 27 → **28**. `flutter test` **133/133**, `pytest` **122/122**,
`flutter analyze` 0 hata. Sürüm `0.16.0+16`.

Ölçüm (`http://127.0.0.1:58049/?nokta=ankara-kalesi`): detay ekranında
"Videolar · 4 video" kartı, ilk video gömülü, kalan üçü liste satırı.

## 7. Açık kalan

- **İçerik yok.** Tablo boş; doldurulması editör işi. Otomatik haber çekimi
  yapılmadı: bağlantılar ölür, telif ve yanlış eşleşme riski gelir.
- **`youtube_ref` hâlâ 0 satır.** Video için ayrı tablo var, doldurulmadı.
- **`guncelleme_at` otomatik güncellenmiyor.** Tetikleyici yok; yazma yolu
  açıldığında `now()` verilmesi gerekiyor.
- **Yönetim ekranı yok.** Onay kuyruğu `/yonetim/dogrulama` yalnız medya ve
  kaynağı gösteriyor; dış içerik kuyruğu eklenmedi.
- **Kabul tablosuna satır eklenmedi.** Tablo 45 madde; bu iş için yeni madde
  eklemek sayıyı değiştirir, kullanıcı kararı bekliyor.
