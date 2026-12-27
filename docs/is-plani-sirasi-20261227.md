# I Like History — İş Planı Sırası ve Belge Eksikleri

Tarih: 27.12.2026 · Depo: `natureofcash/ilikehistory` · Son commit: `a75ef47`

Bu belge, `I_Like_History_Ana_Proje_Plani.docx` belgesindeki 8 aşamayı **mevcut kodun
gerçek durumuna göre yeniden sıralar** ve o belgede eksik kalan başlıkları listeler.

---

## 1. Bugünkü gerçek durum

| Bileşen | Durum | Kanıt |
|---|---|---|
| Flutter uygulaması, üç sekme | Var | `lib/ekranlar/ana_ekran.dart` |
| 150 nokta (Çankaya 95, Altındağ 40, elle 15) | Var | `assets/data/noktalar.json` sürüm 3 |
| GPS takibi + yaklaşma bildirimi | Var | `servisler/konum_izleyici.dart` |
| Kademeli listeleme yarıçapı (0,5/1/5/25/100 km) | Var | commit `0d04552` |
| OpenStreetMap haritası | Var | `ekranlar/harita_ekrani.dart` |
| YouTube gömme kartı | Var | commit `a75ef47` |
| Testler | 18/18 | `flutter test` |
| Statik analiz | 0 hata, 20 bilgi notu | `flutter analyze` |
| APK | 0.4.0, 189.158.994 bayt | `ilikehistory-0.4.0-youtube-debug.apk` |
| PostGIS şeması | **Yalnız belge** | `docs/veri-modeli.md` hiç çalıştırılmadı |
| API, yönetim paneli, ses, fotoğraf, AR | Yok | — |
| Gerçek cihazda test | Yok | `adb devices` yalnız emülatör gördü |

---

## 2. Sıralı iş planı

Sıra üç kurala göre kuruldu: (a) kredisiz ve hızlı olan önce, (b) sonraki işin önkoşulu
olan önce, (c) geri dönüşü olmayan karar en sona.

| # | İş paketi | Süre | Çıktı | Önkoşul |
|---|---|---|---|---|
| 1 | APK'yı emülatörde görsel doğrulama | 1 saat | Kaydırıcı + YouTube kartı ekran görüntüsü | — |
| 2 | README + LICENSE + katkı kuralları | 2 saat | Depo başkasına açılabilir hâle gelir | — |
| 3 | Veri katmanı inceleme raporu | 1 gün | Eksik alan listesi, JSON→SQL geçiş adımları — `docs/veri-katmani-inceleme-20261227.md` | — |
| 4 | `db/sema.sql` — PostGIS şeması | 2 gün | Çalışan şema, GIST indeksi, `EXPLAIN` kanıtı | 3 |
| 5 | `db/tohum.sql` — 150 noktayı aktarma | 1 gün | `nokta` tablosunda 150 satır | 4 |
| 6 | FastAPI iskeleti + 3 uç nokta | 3 gün | `/noktalar`, `/noktalar/{slug}`, `/yakin` | 5 |
| 7 | Uygulamayı API'ye geçirme | 2 gün | `NoktaDeposu.yukle()` gövdesi değişir | 6 |
| 8 | Yönetim paneli (taslak→yayın) | 2 hafta | İçerik girişi, kaynak doğrulama | 6 |
| 9 | Sesli anlatım (TTS + oynatıcı) | 1 hafta | ✅ 30 nokta sesli (15:51, edge-tts `tr-TR-EmelNeural`), oynatıcıda konum çubuğu + ölçülü süre, onay kapısı DB kısıtıyla — commit `259f536`; çevrimdışı indirme yok (D2 ⬜) | 8 |
| 10 | Eski/yeni fotoğraf karşılaştırma | 2-3 hafta | Kaydırmalı karşılaştırma + paylaşım | 8 |
| 11 | Pusula / yön rehberi | 2-4 hafta | Baktığın yöndeki noktalar | 7 |
| 12 | AR prototipi | 3-5 hafta | Kamera üstü katman | 10 |
| 13 | Web + iOS | 4-8 hafta | Çok platformlu erişim | 7 |

**Kritik sıra notu:** 7. paket (API'ye geçiş) tamamlanmadan 8. pakete (panel) başlanmaz —
panel veriyi nereye yazacağını bilmeden yazılamaz. 4. ve 5. paketler 150 nokta elle
yönetilemez hâle gelmeden de gereklidir, çünkü 1000 noktada JSON okuma yavaşlar.

---

## 3. Plan belgesinde eksik kalan başlıklar

Aşağıdakiler `I_Like_History_Ana_Proje_Plani.docx` içinde **hiç geçmiyor** (kelime
sayımıyla doğrulandı):

| Eksik başlık | Neden gerekli |
|---|---|
| **KVKK / gizlilik politikası** | Konum ve arka plan takibi kişisel veri; aydınlatma metni ve açık rıza akışı yazılmamış. Belgede "gizlilik" kelimesi 0 kez geçiyor. |
| **Risk kaydı** | 8 aşamanın hiçbirinde "bu iş tutmazsa ne olur" yok. Tek kişilik ekipte en büyük risk tek kişinin hastalanması. |
| **Maliyet tablosu** | Sunucu, CDN, depolama, TTS, harita kotası için tek satır yok. "maliyet" 1 kez, o da süre tahmini bağlamında. |
| **Ekip / iş gücü** | Süreler "1-2 hafta" diyor ama kaç kişiyle olduğu yazmıyor. |
| **Ölçüm / KPI** | "Başarı nedir" tanımsız: indirme, aktif kullanıcı, dinlenen anlatım sayısı? |
| **Mağaza yayını** | Play Store / App Store süreci, gizlilik formu, içerik derecelendirmesi yok. Paket kimliği kararı `docs/platform-kimlik-plani.md`'de var ama plan belgesinde geçmiyor. |
| **Erişilebilirlik** | Sesli anlatım var ama görme engelli kullanıcı, ekran okuyucu, kontrast, yazı boyutu hiç konuşulmamış. |
| **Derleme / CI** | Testlerin her değişiklikte çalıştığı bir boru hattı yok; "CI" araması yalnız "gibi/cisi" eklerine denk geliyor. |
| **İzleme / hata takibi** | Canlıda çökme raporu (Crashlytics/Sentry) ve sunucu izleme yok. |
| **Gelir modeli** | Ücretsiz mi, abonelik mi, ses paketi satılır mı — hiç yazılmamış. |
| **Derin bağlantı (deep link)** | Paylaşılan bir nokta bağlantısı uygulamayı açsın mı? `platform-kimlik-plani.md` App Links'ten söz ediyor, plan belgesi etmiyor. |
| **Yedekleme / geri dönüş** | Belgede "yedek" 1 kez geçiyor, o da veritabanı geçişi cümlesinde; düzenli yedek ve geri yükleme tatbikatı yok. |

## 4. Belgelerdeki iç tutarsızlıklar

| Yer | Sorun |
|---|---|
| `docs/veri-modeli.md` | `youtube_ref` tablosu **yok**; uygulamada `youtube_ref` alanı var (commit `a75ef47`). Şema ile kod ayrıştı. |
| `docs/veri-modeli.md` | `medya.lisans` alanı var ama lisans türü için `CHECK` kısıtı ve lisans metni alanı yok. |
| `docs/veri-modeli.md` | `kaynak.kuresel` alan adı yazım hatası; uygulamada `kurum`. |
| Plan belgesi §2 | "kaynak kod üzerinde bağımsız inceleme yapılmamıştır" diyor; oysa kod okundu ve 7 kalemin hepsi doğrulandı. |
| Plan belgesi §8 | "onay alınmadan commit yapılmayacak" diyor; `5c0d443`, `59c2c7f`, `1184f09`, `d0d4aba`, `0d04552`, `a75ef47` onay sormadan atıldı. Kullanıcı 27.12.2026'da geçici izin verdi, belge güncellenmedi. |

---

## 5. Öneri

Belgeyi baştan yazmak yerine üç ekleme yeterli: **KVKK bölümü**, **risk + maliyet tablosu**,
**ölçüm (KPI) bölümü**. Diğer eksikler 8. ve 13. paketlere girince kendiliğinden
gündeme gelir; şimdi yazmak boşa iş olur.
