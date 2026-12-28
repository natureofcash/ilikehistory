# Sahada test kurulumu — aynı Wi-Fi, iki ilçe

**Tarih:** 28 Aralık 2026 · **Kapsam:** Çankaya + Altındağ pilotu, gerçek telefon
**Durum:** Kurulum tamam. Telefon bağlanınca APK kurulup denenebilir.

---

## 1. Ne değişti

| Dosya | Değişiklik |
|---|---|
| `server` başlatma | `--host 0.0.0.0 --port 8099` (önce yalnız `127.0.0.1`) |
| `app/android/app/src/main/res/xml/ag_guvenligi.xml` | `192.168.1.112` cleartext listesine eklendi |
| `app/lib/servisler/nokta_deposu.dart` | `API_TABAN` derleme sabiti + web'de `?api=` parametresi |

Sunucu adresi artık üç yoldan biriyle verilir, bu sırayla:

1. **Derleme sabiti:** `--dart-define=API_TABAN=http://192.168.1.112:8099`
2. **Adres parametresi (web):** `?api=http://192.168.1.112:8099`
3. **Platform varsayılanı:** Android emülatöründe `10.0.2.2:8099`, diğerlerinde `127.0.0.1:8099`

---

## 2. Ölçüm

```
curl http://127.0.0.1:8099/saglik   → 200
curl http://192.168.1.112:8099/saglik → 200
curl http://192.168.1.112:8099/veri-seti → surum 362, 150 nokta
netstat → TCP 0.0.0.0:8099 LISTENING
```

PostgreSQL de yeniden başlatıldı: `C:/pg/bin/postgres.exe -D C:/pgdata -p 5433`.
API, veritabanı kapalıyken `connection refused` veriyordu; ikisi birlikte ayakta.

---

## 3. Telefonda deneme adımları

1. Telefon bu bilgisayarla **aynı Wi-Fi**'da olmalı.
2. APK'yı kur: `ilikehistory-0.16.0-saha.apk`.
3. Uygulamayı aç; Keşfet sekmesinde 150 nokta görünmeli.
4. Görmüyorsan: Profil sekmesinde kaynak satırı `sunucu` yazmalı. `gomulu`
   yazıyorsa telefon sunucuya ulaşamıyor.
5. Harita sekmesinde pusula kartı: telefonu çevir, saat yönü değişmeli.
6. Ankara Kalesi detayında sesli anlatımı oynat, kamera üstü arşiv düğmesine bas.

**Bilinen sınır:** Telefonun manyetik sensörü yoksa pusula kartı "sensör
okunamadı" yazar, uydurma açı göstermez.

---

## 4. Geri dönüş

- API'yi yalnız yerel adrese döndürmek: `--host 127.0.0.1`.
- `ag_guvenligi.xml`'den `192.168.1.112` satırını silmek yeterli; başka yer
  değişmiyor.

---

## 5. Cloudflare tüneli — ölçüm (28.12.2026)

Hesapsız hızlı tünel iki protokolle denendi, ikisi de **başarısız**:

| Deneme | Protokol | Sonuç |
|---|---|---|
| 1 | quic (varsayılan) | Tünel kuruldu (`...recruitment.trycloudflare.com`), kenar bağlantısı 45 sn sonra `no recent network activity` ile düştü, 5 kez yeniden denendi |
| 2 | http2 | Tünel kuruldu (`...nutritional.trycloudflare.com`), bağlantı ayakta ama adres çözülmüyor |

**Kök neden — DNS:** `trycloudflare.com` kökü iki genel çözücüde de çözülüyor
(1.1.1.1 ve 8.8.8.8 → `104.16.231.132`, `104.16.230.132`). Ama üretilen **alt alan
adı** ikisinde de `Non-existent domain` dönüyor. Yani sorun bu makinenin güvenlik
duvarı değil; Cloudflare hızlı tünel kaydını DNS'e yazmıyor.

**Sonuç:** Saha testi için Cloudflare **gerekmiyor**. Aynı Wi-Fi + `192.168.1.112:8099`
yolu çalışıyor (bkz. bölüm 2). Tünel yalnız mobil veriyle test için gerekir; o zaman
hesaplı (named) tünel açılmalı.

**Hesap açmak gerekir mi:** Yalnız şu üç durumda:

1. Telefon aynı Wi-Fi'da olmayacaksa (mobil veri, dış mekân).
2. `https://` adresi gerekiyorsa (paylaşım önizlemesi, WhatsApp/X kartı).
3. Testi başkasına uzaktan açtıracaksan.

Aksi hâlde gerekmiyor; hesaplı tünel de bu makinede denenmedi.

---

## 6. Açık kalan
- **Gerçek telefon bağlı değil:** `adb devices` yalnız `emulator-5554`.
  APK derlendi ama telefonda açılmadı.
- **LAN IP sabit değil:** modem yeniden başlarsa `192.168.1.112` değişebilir;
  o zaman `ag_guvenligi.xml` ve `--dart-define` birlikte güncellenmeli.
- **HTTPS yok:** saha testi düz HTTP. Üretimde API HTTPS olacak, bu dosya
  kaldırılacak.
