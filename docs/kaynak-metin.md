# I Like History — kaynak metin

> Kaynak: G:/ilikehistory.rtf (RTF, 55.265 bayt). RTF'ten düz metne çıkarıldı; Türkçe karakterler onarıldı.

Calibri;Calibri;
\*Riched20 10.0.19041

kısmı, ve senin algiladigin sekilde

Bu sunumu I Like History'nin bir yatırımcıya, yazılım ekibine veya potansiyel iş ortağına anlatılabilecek proje tanıtımı şeklinde hazırladım.

Projenin yalnızca ne yaptığını değil, nasıl çalışacağını, hangi teknolojilerle geliştirilebileceğini ve benim senin fikrinden anladığım asıl vizyonu da içeriyor. Görsel kullanmadım.

I LIKE HISTORY

Geçtiğin Her Yerin Bir Hikâyesi Var.

Konum Tabanlı Akıllı Tarih ve Kültür Keşif Platformu

1. PROJENİN FİKRİ

I Like History, insanların seyahat ederken, yürürken veya araçla bir şehirden geçerken çevrelerindeki tarihî ve kültürel değerleri kendiliğinden keşfetmelerini sağlayan mobil bir platformdur.

Projenin çıkış noktası basit bir düşüncedir:

İnsanlar çoğu zaman tarihin içinden geçer ama içinden geçtikleri yerin hikâyesini bilmezler.

Bir binanın önünden geçeriz. Bir meydanda yürürüz. Bir köprüden geçeriz. Belki yüzlerce yıllık bir olayın yaşandığı noktadayızdır. Ancak bunun farkında olmayız.

I Like History bu durumu değiştirmeyi amaçlar.

Telefon, kullanıcının konumunu takip eder. Kullanıcı tarihî veya kültürel açıdan önemli bir noktaya yaklaştığında kendisini bilgilendirir ve o yerin hikâyesini anlatmayı teklif eder.

Kullanıcı isterse dinler, izler ve keşfeder.

2. PROJENİN TEMEL ÇALIşMA PRENSİBİ

I Like History, kullanıcıdan sürekli bir işlem yapmasını beklemez. Keşif deneyimini kullanıcının bulunduğu konuma göre kendisi yönetir.

Çalışma sırası:

Kullanıcı uygulamayı açar ve konum erişimine izin verir.

Sistem kullanıcının bulunduğu bölgeyi belirler.

Yakındaki tarihî ve kültürel noktaları tarar.

Kullanıcı belirlenen bir noktaya yaklaştığında bildirim gönderir.

Kullanıcıya o yerin hikâyesini dinlemek isteyip istemediği sorulur.

Kullanıcı kabul ederse sesli anlatım başlar.

Anlatım sırasında ilgili tarihî fotoğraflar, belgeler, videolar veya canlandırmalar sunulur.

Kullanıcı yoluna devam ettiğinde sistem yeni keşif noktalarını takip eder.

Örnek bildirim:

"Yakınınızda tarihi bir yer var. Roma İmparatorluğu'nun bu şehirde bıraktığı izleri keşfetmek ister misiniz?"

Kullanıcı kabul ettiğinde anlatım başlar.

3. KULLANICI DENEYİMİ

Uygulama üç temel kullanım biçimine sahip olacaktır.

A. Yürüyüş Modu

Kullanıcı bir şehirde yürürken çevresindeki tarihî noktalar hakkında bilgilendirilir.

Yaklaştığı noktaya göre bildirim alır. İsterse hikâyeyi dinler, görselleri inceler ve çevresindeki diğer tarihî yerleri keşfeder.

B. Araç Modu

Kullanıcı otomobil veya toplu taşıma ile seyahat ederken sistem güzergâh üzerindeki önemli tarihî noktaları algılar.

Kullanıcının dikkatini dağıtmamak için sesli bildirim ve sesli anlatım öncelikli olur. Araç kullanırken etkileşim minimumda tutulur.

C. Serbest Keşif Modu

Kullanıcı herhangi bir rota seçmeden bulunduğu çevredeki tarihî noktaları keşfedebilir.

Uygulama yakınındaki yerleri listeler. Kullanıcı istediği hikâyeyi kendisi seçebilir.

4. KONUM ALGILAMA VE UYARI SİSTEMİ

Projenin en önemli teknik bileşenlerinden biri konum tabanlı tetikleme sistemidir.

Her tarihî nokta için bir coğrafi koordinat ve etkileşim alanı tanımlanır.

Örneğin:

Tarihî noktanın koordinatı kaydedilir.

Kullanıcıya bildirim gönderilecek mesafe belirlenir.

Telefonun GPS konumu düzenli aralıklarla kontrol edilir.

Kullanıcı belirlenen mesafeye girdiğinde sistem tetiklenir.

Aynı nokta için tekrar tekrar bildirim gönderilmesi engellenir.

Mesafe örnekleri:

Yürüyüş: 100-200 metre.

Araç: 300-700 metre.

Geniş tarihî alanlar: Özel tanımlanmış coğrafi bölgeler.

Bu mesafeler sabit olmak zorunda değildir. Yapının büyüklüğüne, şehir dokusuna, GPS doğruluğuna ve kullanıcının hareket hızına göre ayarlanabilir.

Sistem ayrıca kullanıcının hızını ve hareket yönünü dikkate alarak geçip gitmekte olduğu noktalarla gerçekten ziyaret edebileceği noktaları ayırt etmeye çalışır.

5. TEKNİK ALTYAPI VE MİMARİ

I Like History, mobil uygulama, konum servisleri, merkezi içerik veri tabanı ve medya sunucularından oluşan bir sistem olarak geliştirilecektir.

Mobil uygulama

Android ve iOS desteği.

GPS ve konum servisleri.

Arka planda konum takibi.

Bildirim yönetimi.

Sesli anlatım oynatıcı.

Fotoğraf ve video gösterimi.

Çevrimdışı içerik desteği.

Önerilen teknoloji: Flutter veya React Native.

Konum ve harita altyapısı

GPS ile koordinat belirleme.

Harita servisleri.

Coğrafi mesafe hesaplama.

Geofence (coğrafi sınır) sistemi.

Kullanıcının hareket yönü ve hızının değerlendirilmesi.

Önerilen teknolojiler: Google Maps, Mapbox, OpenStreetMap ve PostGIS.

Sunucu altyapısı

Merkezi sunucu bütün tarihî noktaları, anlatımları, medya içeriklerini ve kullanıcı tercihlerini yönetir.

Önerilen teknolojiler:

Python / FastAPI veya Django.

PostgreSQL.

PostGIS coğrafi veri eklentisi.

Redis ile önbellekleme.

Bulut tabanlı medya depolama.

CDN ile hızlı içerik dağıtımı.

İçerik yönetim paneli

Yönetici panelinden:

Yeni tarihî noktalar eklenebilir.

Koordinatlar belirlenebilir.

Tarihî açıklamalar girilebilir.

Ses dosyaları yüklenebilir.

Fotoğraf ve videolar eklenebilir.

Farklı dillerde anlatımlar hazırlanabilir.

Bildirim mesafeleri düzenlenebilir.

İçerikler güncellenebilir.

6. TARİHİ İÇERİK SİSTEMİ

Uygulamanın başarısı yalnızca konum algılamasına değil, sunduğu tarihî içeriğin kalitesine bağlıdır.

Her tarihî noktanın kendine ait bir içerik kaydı bulunacaktır.

Bir içerik kaydında:

Yer adı.

Coğrafi koordinatlar.

Tarihî dönem.

Tarihî açıklama.

Önemli olaylar.

Sesli anlatım.

Fotoğraf ve belgeler.

Video veya canlandırma.

Kaynak ve referanslar.

Dil seçenekleri.

Tahmini anlatım süresi.

bulunabilir.

İçerikler uzmanlar tarafından hazırlanabilir veya güvenilir kaynaklardan yararlanılarak editoryal denetimden geçirilmiş yapay zekâ desteğiyle üretilebilir.

Önemli kural: Yapay zekâ tarafından oluşturulan tarihî anlatımlar doğrulanmadan yayımlanmamalıdır. Tarihî gerçekler ile tahminler birbirinden ayrılmalıdır.

7. SESLİ ANLATIM VE YAPAY ZEKÂ

I Like History'nin en önemli özelliklerinden biri, tarihi yalnızca okunacak bilgi olmaktan çıkarıp dinlenebilir bir deneyime dönüştürmesidir.

Her tarihî nokta için profesyonel seslendirme veya yapay zekâ destekli seslendirme kullanılabilir.

Kullanıcıya farklı anlatım seçenekleri sunulabilir:

Kısa anlatım: 30-60 saniye.

Standart anlatım: 2-3 dakika.

Ayrıntılı tarih anlatımı: 5-10 dakika.

İlerleyen aşamada yapay zekâ destekli interaktif tarih anlatıcısı geliştirilebilir.

Kullanıcı anlatım sırasında veya sonrasında sorular sorabilir:

"Bu yapı neden inşa edildi?"

"Burada kimler yaşamıştı?"

"Bu olaydan sonra ne oldu?"

Sistem ilgili tarihî içeriklerden yararlanarak cevap verir.

Böylece uygulama sabit bir sesli rehber olmaktan çıkar ve kullanıcının sorularına cevap verebilen bir tarih asistanına dönüşür.

8. GÖRSEL VE VİDEO DENEYİMİ

I Like History yalnızca sesli anlatım üzerine kurulmayacaktır.

Tarihî yerler mümkün olduğunca görsel içeriklerle desteklenecektir.

Kullanılabilecek içerikler:

Eski tarihî fotoğraflar.

Arşiv görüntüleri.

Tarihî haritalar.

Belgesel videolar.

Dönemin mimarisini gösteren canlandırmalar.

Tarihî olayları anlatan kısa videolar.

Eski ve yeni görüntü karşılaştırmaları.

İleri aşamada artırılmış gerçeklik (AR) teknolojisi kullanılabilir.

Örneğin kullanıcı bugün gördüğü bir yapının geçmişteki görünümünü telefon ekranında inceleyebilir.

Bu özellik, gerçek tarihî kaynaklara dayalı üç boyutlu canlandırmalarla geliştirilebilir.

9. ÇEVRİMDIşI ÇALIşMA

Uygulamanın seyahatlerde kullanılacağı düşünüldüğünde internet bağlantısı her zaman bulunmayabilir.

Bu nedenle kullanıcıların gitmeden önce şehir veya bölge içeriklerini indirmesi sağlanabilir.

İndirilen paketler şunları içerebilir:

Tarihî noktaların koordinatları.

Metin anlatımları.

Ses dosyaları.

Fotoğraflar.

İsteğe bağlı videolar.

GPS internet bağlantısı olmadan da konum belirleyebilir. Böylece kullanıcı internet erişimi olmadan da temel keşif deneyimini yaşayabilir.

10. VERİTABANI VE İÇERİK YAPISI

Sistem temel olarak aşağıdaki veri gruplarından oluşacaktır:

Tarihî Noktalar

Nokta ID

Yer adı

Enlem ve boylam

Etkileşim yarıçapı

Tarihî dönem

Kategori

Tarihî İçerikler

İçerik ID

Nokta ID

Başlık

Açıklama

Dil

Kaynaklar

Yayın durumu

Medya İçerikleri

Fotoğraflar

Ses dosyaları

Videolar

Belgeler

AR modelleri

Kullanıcı Verileri

Kullanıcı tercihleri

Dil seçimi

Ses tercihleri

İndirilen bölgeler

Daha önce keşfedilen noktalar

Keşif Geçmişi

Keşfedilen tarihî noktalar

Dinlenen anlatımlar

Favori noktalar

Konum geçmişinin sürekli olarak merkezi sunucuya gönderilmesi zorunlu olmamalıdır. Mümkün olduğunca konum değerlendirmesi cihaz üzerinde yapılmalı ve kullanıcı gizliliği korunmalıdır.

11. GÜVENLİK VE GİZLİLİK

Konum verisi hassas bir kullanıcı verisidir.

Bu nedenle:

Konum izni açık kullanıcı onayıyla alınmalıdır.

Arka plan konum takibi açıkça anlatılmalıdır.

Kullanıcı istediği zaman takibi durdurabilmelidir.

Gereksiz konum geçmişi tutulmamalıdır.

Kişisel konum bilgileri korunmalıdır.

Araç kullanırken ekrana bakmayı teşvik eden etkileşimlerden kaçınılmalıdır.

Android ve iOS işletim sistemlerinin arka plan konum ve pil tasarrufu kısıtlamaları dikkate alınarak geliştirme yapılmalıdır.

12. GELİşTİRME AşAMALARI

Aşama 1: Temel uygulama (MVP)

Android ve iOS uygulaması.

GPS konum algılama.

Yakındaki tarihî noktaları bulma.

Yaklaşınca bildirim gönderme.

Kullanıcı onayıyla sesli anlatım.

Fotoğraf ve metin gösterimi.

Yönetim paneli.

İlk şehir için içerik veri tabanı.

İlk sürümde tek bir şehirde kaliteli bir deneyim oluşturulması hedeflenir.

Aşama 2: İçerik ve deneyim geliştirme

Video anlatımları.

Çoklu dil desteği.

Çevrimdışı çalışma.

Kullanıcı favorileri.

Araç ve yürüyüş modları.

Yapay zekâ destekli soru-cevap.

Aşama 3: İleri teknoloji

Artırılmış gerçeklik.

Tarihî yapıların 3D canlandırılması.

Kişiselleştirilmiş tarih anlatımı.

Kullanıcının ilgi alanlarına göre keşif.

Gelişmiş rota ve gezi önerileri.

13. İş MODELİ VE GELİR OLANAKLARI

I Like History hem bireysel kullanıcılara hem de kurumsal müşterilere hizmet verebilecek bir platform olarak düşünülebilir.

Olası gelir modelleri:

Ücretsiz temel kullanım.

Premium sesli ve görsel içerikler.

şehir bazlı özel tarih paketleri.

Müze ve kültür kurumlarıyla iş birlikleri.

Belediyeler ve turizm kuruluşlarına kurumsal lisans.

Profesyonel tarih ve kültür turları.

Çok dilli uluslararası içerik paketleri.

Tarihî ve kültürel içeriklerin bir kısmı ücretsiz tutularak geniş kullanıcı kitlesine ulaşılması hedeflenebilir.

14. HEDEF KİTLE

şehir gezginleri.

Yerli ve yabancı turistler.

Tarih meraklıları.

Öğrenciler ve eğitim kurumları.

Aileler.

Araçla seyahat edenler.

Kültür ve tarih turizmi kuruluşları.

Belediyeler ve müzeler.

15. PROJENİN FARKI VE VİZYONU

I Like History'nin amacı insanlara yalnızca tarihî yerlerin listesini sunmak değildir.

Amaç, insanların yaşadıkları veya ziyaret ettikleri çevreyle tarih üzerinden bağ kurmasını sağlamaktır.

Geleneksel gezi rehberinde kullanıcı bir yer seçer, bilgi arar ve anlatımı başlatır.

I Like History'de ise sistem kullanıcının bulunduğu çevreyi tanır, önemli bir noktaya yaklaştığını fark eder ve hikâyeyi keşfetmesi için davette bulunur.

Kullanıcı bir turist olmak zorunda değildir. Her gün işe giderken bile yeni bir tarih öğrenebilir.

Bir sokak, bir köprü, bir meydan veya sıradan görünen bir bina, geçmişin önemli bir hikâyesini taşıyor olabilir.

I Like History, coğrafyayı tarih ile birleştiren, konuma duyarlı bir keşif platformudur.

16. PROJENİN SLOGANI

I LIKE HISTORY

Geçtiğin her yerin bir hikâyesi var.

Tarih sadece kitaplarda değildir.

Bazen yanından geçip gittiğin bir binada, bazen yürüdüğün bir sokakta, bazen de farkında olmadan üzerinden geçtiğin bir köprünün altında saklıdır.

I Like History, o hikâyeleri seninle buluşturur.

Proje özeti:

I Like History; GPS tabanlı konum algılama, coğrafi veri sistemleri, mobil bildirimler, sesli anlatım, tarihî medya içerikleri ve yapay zekâ teknolojilerini bir araya getiren mobil tarih ve kültür keşif platformudur.

Temel yaklaşım: Kullanıcı tarihi aramak zorunda kalmaz. Tarih, kullanıcıya yaklaşır.

Benim teknik değerlendirmem

Bu projede en önemli karar, ilk günden her şeyi yapmaya çalışmamak.

Ben ilk sürümü şu şekilde tasarlardım:

İlk sürümün teknik omurgası

Mobil uygulama

GPS, bildirim, sesli anlatım ve medya oynatımı.

Konum motoru

Kullanıcının yakınındaki tarihî noktaları bulur ve bildirim zamanını belirler.

Tarih veri tabanı

İlk aşamada Ankara için 200-500 doğrulanmış tarihî nokta.

İçerik yönetim paneli

Anlatımlar, fotoğraflar, sesler ve koordinatlar buradan yönetilir.

Sesli anlatım

Kullanıcı onay verdiğinde ilgili hikâyeyi oynatır.

Özellikle bir teknik konuya dikkat çekmek istiyorum: Telefonun GPS ile sürekli takip edilmesi pil tüketir. Ayrıca Android ve iOS arka plan uygulamalarını sınırlar. Bu nedenle yalnızca GPS'i sürekli çalıştırmak yerine geofence, hareket sensörleri ve akıllı konum güncellemelerini birlikte kullanmak gerekir.

Benim gözümde I Like History'nin asıl iddiası şu:

Google Maps sana nereye gideceğini gösterir. I Like History ise oraya neden bakman gerektiğini anlatır.

Bu iki ürün aynı işi yapmıyor. I Like History'nin kendine ait bir ürün kategorisi ve marka kimliği oluşturma şansı burada yatıyor.

Bu da ilgini çekebilir.

Reklam

domain boşmu?

ilikehistory.com boş değil. Mevcut kayıt bilgilerine göre 23 Ocak 2017'den beri kayıtlı ve satışta. HugeDomains üzerinden satılıyor. 

IPAddress.com

ilikehistory.com

Dolu

Satışta

Kayıt bitiş tarihi: 23 Ocak 2027 olarak listelenmiş.

Domain satış sayfasını incele

Ben şu alternatifleri de kontrol ederdim:

ilikehistory.app

ilikehistory.net

ilikehistory.co

ilikehistory.org

ilikehistory.com.tr

ilikehistory.ai

Benim önerim: Marka adını değiştirme. Önce ilikehistory.com sahibinin satış fiyatını öğren. 2009'dan beri düşündüğün isim, proje açısından marka değeri taşıyor. Sırf domain dolu diye yeni isim aramak gereksiz.

Diğer uzantıların güncel kayıt durumunu henüz doğrulamadım.

Bu da ilgini çekebilir.

Reklam

ilikehistory.app

ilikehistory.net

ilikehistory.co

ilikehistory.org

ilikehistory.com.tr

ilikehistory.ai com yerine bunlari kullansam problem olurmu

Hayır, hiçbir teknik veya ticari engel yok. I Like History markasını .com yerine bu uzantılardan biriyle kullanabilirsin. Uygulama mağazalarında yayınlamak, uluslararası kullanıcıya ulaşmak veya Google'da görünmek açısından .com zorunluluğu bulunmuyor.

Ancak uzantıların marka algısı farklı. Ben şöyle değerlendiriyorum:

Uzantıların karşılaştırması

Domain

Marka algısı

Benim değerlendirmem

ilikehistory.app

Mobil uygulama

Çok uygun

ilikehistory.net

Teknoloji / internet

Uygun

ilikehistory.co

Startup / şirket

Çok uygun

ilikehistory.org

Eğitim / kültür kuruluşu

Dikkat

ilikehistory.com.tr

Türkiye merkezli marka

Uygun

ilikehistory.ai

Yapay zekâ

Uygun

Benim sıralamam

1. ilikehistory.app

Birinci tercihim

Projenin mobil uygulama karakterini doğrudan anlatıyor. Kullanıcıya da ne tür bir ürünle karşılaşacağını hissettiriyor.

2. ilikehistory.co

Uluslararası bir şirket ve marka oluşturmak için iyi bir alternatif. Ancak insanlar bazen yanlışlıkla .com yazabilir.

3. ilikehistory.com.tr

Türkiye'de başlayacaksan kurumsal kimlik açısından mantıklı. Uluslararası büyüme hedefinde tek domain olarak bunu seçmezdim.

4. ilikehistory.ai

Yapay zekâ projenin önemli bir parçası olabilir ama I Like History'nin özü yapay zekâ değil, tarih keşfi.

SEO açısından sorun olur mu?

Hayır. Google, alan adı uzantısı nedeniyle .com sitelere otomatik sıralama avantajı sağlamıyor. İçerik kalitesi, kullanıcı deneyimi, teknik SEO ve güvenilirlik daha önemli. 

Zoho

+1

Yalnızca iki noktaya dikkat et:

.app için HTTPS zorunludur.

.ai uzantısında kayıt ve yenileme maliyetleri daha yüksek olabilir. 

Zoho Domains

+1

Ben olsam ne yapardım?

I Like History'yi uluslararası bir marka olarak tasarlardım.

Ana domain: ilikehistory.app

Mümkünse marka koruması için: ilikehistory.co

Türkiye pazarı için: ilikehistory.com.tr

Diğer domainleri ana siteye yönlendirirdim.

Bir önemli not: Bunların hangilerinin şu anda boşta olduğunu henüz doğrulamadık. Satın almadan önce kayıt durumlarını ve yenileme ücretlerini kontrol etmek gerekiyor.

Benim tercihim açık: I Like History için .app oldukça güçlü bir seçim. 2009'da düşündüğün projenin bugünkü mobil ürün kimliğiyle de örtüşüyor.

Bu da ilgini çekebilir.

Reklam

bunu app ve web sayfası olarak yapmak gerekir dimi...surec zorlu olurmu .app icin ne kadarlık yatırım gerekir kod haric

Evet. Ben I Like History'yi mobil uygulama + web sitesi + merkezi içerik yönetim sistemi olarak tasarlardım.

Hatta üçünü birbirinden bağımsız projeler olarak değil, aynı altyapıyı kullanan tek bir platform olarak geliştirmek gerekir.

Burada önemli bir avantaj var: Web sitesi ve mobil uygulama aynı tarihî veri tabanını kullanır. Bir tarihî nokta sisteme bir kez eklenir, hem web sitesinde hem mobil uygulamada görüntülenebilir.

1. Nasıl bir sistem kurmalıyız?

I LIKE HISTORY WEB

Tanıtım, keşif haritası, tarihî içerikler ve kullanıcı hesabı

iOS uygulaması

GPS, bildirim, ses ve video

Android uygulaması

GPS, bildirim, ses ve video

ORTAK MERKEZİ SİSTEM

API · Kullanıcılar · Konum motoru · İçerik veri tabanı · Medya

YÖNETİM PANELİ

Tarihî yer ekleme · Koordinat · Anlatım · Fotoğraf · Video · Ses

Web sitesi ne işe yarayacak?

Web sitesi sadece şirket tanıtım sayfası olmamalı.

Dünya haritası üzerinden tarihî yerleri keşfetme.

şehir ve ülke bazında tarihî içerik görüntüleme.

Tarihî yerlerin hikâyelerini okuma.

Sesli anlatımları dinleme.

Mobil uygulamaya yönlendirme.

Üyelik ve premium paketler.

Kurumsal iş birlikleri.

Mobil uygulama ne işe yarayacak?

Projenin asıl ürünü burası.

Arka planda konum algılama.

Yaklaşınca bildirim gönderme.

Kullanıcı onayıyla sesli anlatım.

Tarihî fotoğraf ve video gösterimi.

Araç ve yürüyüş modu.

Çevrimdışı kullanım.

Yapay zekâlı tarih asistanı.

Önemli karar: İlk sürümde web sitesi, Android ve iOS için ayrı ayrı üç farklı sistem yazdırmak yerine ortak bir backend ve mümkünse Flutter tabanlı tek mobil uygulama kullanmak maliyeti kontrol altında tutar.

2. Süreç ne kadar zor?

Ben zorluk seviyesini şöyle değerlendiriyorum:

Bölüm

Zorluk

Tanıtım web sitesi

Kolay

Tarihî içerik veri tabanı

Orta

Yönetim paneli

Orta

Harita ve konum sistemi

Orta

GPS ile yaklaşma uyarısı

Zor

Android arka plan takibi

Orta-zor

iOS arka plan takibi

Zor

Sesli anlatım ve medya

Orta

Çevrimdışı çalışma

Orta-zor

Yapay zekâlı tarih asistanı

Orta-zor

En zor bölüm GPS değil, telefon uygulamasının arka planda güvenilir çalışmasıdır.

Örneğin kullanıcı uygulamayı açtıktan sonra ekranı kapatacak, telefonu cebine koyacak ve yürümeye devam edecek.

Uygulama:

Pil tüketimini kontrol etmeli.

Konum değişikliklerini algılamalı.

Aynı tarihî yer için tekrar tekrar bildirim göndermemeli.

İnternet kesildiğinde çalışabilmeli.

iOS ve Android'in arka plan izinlerine uymalı.

Bunlar çözülebilir teknik sorunlar. Ancak geliştirme ve gerçek cihaz testleri gerektirir.

3. Kodlama hariç ne kadar yatırım gerekir?

Burada iki farklı maliyet var:

Uygulamanın yayına alınması için gerekli sabit giderler.

Uygulamanın içini dolduracak tarihî içerik ve medya üretim giderleri.

İkinci kalem genellikle gözden kaçıyor. Oysa I Like History'de asıl emek, yüzlerce tarihî noktayı kaliteli hikâyelere dönüştürmekte.

A. Zorunlu teknik giderler

Gider

Yaklaşık maliyet

.app domain

15-23 USD/yıl

Apple Developer

99 USD/yıl

Google Play geliştirici hesabı

25 USD tek sefer

İlk sunucu ve altyapı

10-40 USD/ay

Yedekleme ve medya depolama

5-30 USD/ay

SSL sertifikası

Ücretsiz seçenek mevcut

Domain yenileme fiyatları için Dynadot ve Namecheap fiyatlarına bakabilirsin. Apple üyeliği yıllık 99 USD, Google Play kaydı ise tek seferlik 25 USD. 

Apple Developer

+1

Google Maps kullanılırsa kullanım miktarına göre ek ücret çıkabilir. Yeni müşteriler için 300 USD deneme kredisi ve bazı servislerde aylık ücretsiz kullanım limitleri bulunuyor. 

Subscriptions and Pay as you go

Seslendirme için yapay zekâ servisleri kullanılabilir. Örneğin Google Cloud Text-to-Speech karakter sayısına göre ücretlendirme yapıyor. 

Google Cloud

+1

B. Tarihî içerik üretim maliyeti

Bence asıl bütçeyi buraya ayırmalıyız.

İçerik türü

Yapılacak iş

Tarih araştırması

Güvenilir kaynaklardan bilgi toplama

Editörlük

Tarihî doğrulama ve hikâyeleştirme

Seslendirme

Profesyonel veya yapay zekâ sesi

Fotoğraf

Tarihî fotoğraf ve arşiv araştırması

Video

Kısa tarihî canlandırmalar

Çeviri

İngilizce ve diğer diller

Örneğin ilk şehir Ankara olsun.

100 tarihî nokta.

Her nokta için 2-3 dakikalık anlatım.

Her nokta için 3-5 fotoğraf.

Seçili noktalar için kısa video.

Türkçe ve İngilizce içerik.

İlk sürüm için bütün noktalara video hazırlamak zorunda değiliz. Ses ve fotoğrafla başlamak ciddi tasarruf sağlar.

C. Benim önerdiğim başlangıç bütçesi

Bunlar Türkiye'de dışarıdan hizmet alınması varsayımıyla hazırladığım yaklaşık planlama tahminleridir. Piyasa teklifi veya kesin fiyat değildir.

Seçenek 1: Ekonomik başlangıç

75.000-150.000 TL

Kodlama hariç, ilk yayın hazırlığı

50-100 tarihî nokta.

Yapay zekâ seslendirmesi.

Lisanslı veya kullanım izni alınmış fotoğraflar.

Temel sunucu ve harita giderleri.

Uygulama mağazası hesapları.

Seçenek 2: Daha profesyonel başlangıç

200.000-400.000 TL

Kodlama hariç, daha zengin içerik üretimi

100-200 tarihî nokta.

Profesyonel seslendirme.

Özgün tarihî video ve canlandırmalar.

Türkçe ve İngilizce içerik.

Daha kapsamlı medya arşivi.

Hukuki ve kurumsal hazırlık.

Seçenek 3: Büyük ölçekli başlangıç

400.000 TL üzeri

Birden fazla şehir.

Zengin video arşivi.

Çok dilli içerik.

Profesyonel tarih danışmanlığı.

Lansman ve pazarlama bütçesi.

Bu tahminlerde yazılım geliştirme bedeli yoktur. Reklam harcaması ve şirket kuruluş giderleri de ayrıca değerlendirilmelidir.

4. Ben olsam nasıl başlardım?

İlk günden bütün Türkiye'yi veya dünyayı kapsamaya çalışmazdım.

Ankara'da küçük ama kaliteli bir başlangıç yapardım.

I Like History ilk yayın hedefi

100

Tarihî nokta

2

Dil

2-3 dk

Ortalama anlatım

2

Mobil platform

İlk içerik bölgeleri

Ankara Kalesi ve çevresi

Ulus ve eski Ankara

Roma dönemi Ankara

Anıtkabir ve Cumhuriyet tarihi

Hamamönü ve tarihî sokaklar

5. Projeyi büyütürken önemli bir fırsat

Bence I Like History'nin gelecekteki gelir modeli yalnızca bireysel abonelik olmamalı.

Örneğin:

Belediyeler kendi şehirlerinin tarihini platforma ekleyebilir.

Müzeler ziyaretçilerine sesli rehber sunabilir.

Turizm kuruluşları özel tarih rotaları hazırlayabilir.

Oteller misafirlerine çevredeki tarihî yerleri keşfettirebilir.

Ülkeler kendi kültürel miraslarını uluslararası ziyaretçilere anlatabilir.

Böylece hem bireysel hem kurumsal müşterilere hizmet veren bir platform olur.

6. Sana özel değil, proje açısından önemli bir stratejik karar

Ben üç aşamalı ilerlerdim:

Önce web sitesi ve içerik yönetim paneli.

Sonra Android ve iOS uygulamasıyla GPS tabanlı keşif.

Son olarak yapay zekâ, video canlandırma ve AR özellikleri.

Bu sırayla ilerlemek gereksiz teknoloji yatırımlarını önler.

Son değerlendirmem: I Like History teknik açıdan yapılabilir, fakat basit bir mobil uygulama değildir. Konum motoru, içerik veri tabanı ve medya altyapısı birlikte düşünülmelidir.

2009'da bu fikri gerçekleştirmek oldukça zahmetliydi. Bugün ise doğru kapsamla, kontrollü bir bütçeyle başlamak mümkün.

Benim ilk hedefim pahalı bir uygulama çıkarmak değil, Ankara'da 100 noktada gerçekten çalışan ve insanlara yeni bir şey öğreten bir deneyim oluşturmak olurdu.

Bu da ilgini çekebilir.

Reklam

peki ai bunlari toplayacak bir veri tabanında duracak degilmi..her seferinde ai srogulamaycak

Kesinlikle. Hatta sistemi bu şekilde kurmak en doğrusu. Yapay zekâ her kullanıcı için her seferinde sıfırdan tarih araştırması yapmamalı. Bu hem maliyeti artırır hem de cevapların tutarlılığını riske atar.

I Like History için benim önerdiğim mimari şu:

1. Yapay zekâ içerikleri hazırlar, veri tabanı saklar

YAPAY ZEKÂ ARAşTIRMA VE İÇERİK MOTORU

Tarihî kaynakları inceler, hikâyeleri oluşturur, görselleri ve anlatımları hazırlar.

Editoryal kontrol ve onay

MERKEZİ TARİH VERİ TABANI

Onaylanmış tarihî noktalar, koordinatlar, metinler, sesler, fotoğraflar ve videolar.

Mobil uygulama

Web sitesi

Kullanıcılar hazır içerikleri veri tabanından alır. Her seferinde araştırma yapılmaz.

2. Örneğin Ankara için nasıl çalışacak?

Yapay zekâya bir görev veriyoruz:

"Ankara'nın tarihî ve kültürel açıdan önemli noktalarını araştır. Koordinatlarını, tarihî dönemlerini, olaylarını ve kaynaklarını belirle."

Yapay zekâ şu kayıtları oluşturur:

Tarihî nokta

İçerik

Ankara Kalesi

Tarihçe, ses, fotoğraf

Augustus Tapınağı

Roma dönemi, ses, fotoğraf

Roma Hamamı

Roma dönemi, ses, görsel

Anıtkabir

Cumhuriyet tarihi, ses, video

Hacı Bayram Camii

Osmanlı dönemi, ses, fotoğraf

Bunlar kontrol edilir ve veri tabanına kaydedilir.

Sonrasında kullanıcı Ankara Kalesi'ne yaklaştığında:

Telefon konumu algılar.

Sistem Ankara Kalesi'ni bulur.

Hazır içeriği veri tabanından getirir.

Kullanıcıya dinlemek isteyip istemediğini sorar.

Kabul ederse kayıtlı ses dosyasını oynatır.

Bu işlem için yapay zekâya yeni bir sorgu gönderilmez.

3. Peki yapay zekâ hiç çalışmayacak mı?

Üç durumda devreye girer:

İşlem

AI gerekli mi?

Hazır tarihî hikâyeyi oynatmak

Hayır

Fotoğraf ve video göstermek

Hayır

Kullanıcının özel sorusunu cevaplamak

Evet

Yeni tarihî içerik hazırlamak

Evet

İçeriği farklı dile çevirmek

Hazırlık sırasında

Yeni tarihî noktalar eklemek

Evet

Örneğin kullanıcı şöyle sorarsa:

"Ankara Kalesi ile Roma dönemindeki Ankara arasında nasıl bir bağlantı var?"

Bu soru için yapay zekâ devreye girer. Ancak cevabı yalnızca doğrulanmış tarihî veri tabanındaki bilgilerden üretmesini isteriz.

Buna RAG (Retrieval-Augmented Generation) mimarisi denir.

4. Bir de önemli bir maliyet avantajı var

İçerikleri bir kere hazırlayıp binlerce kullanıcıya sunabiliriz.

Örneğin:

1.000 tarihî nokta.

Her biri için bir sesli anlatım.

Her biri için 4 fotoğraf.

Seçili noktalarda video.

Bu içerikler bir kez üretilir ve saklanır. Binlerce kişi aynı noktayı ziyaret ettiğinde aynı ses dosyasını dinleyebilir.

Maliyet esas olarak depolama, internet üzerinden medya dağıtımı ve sunucu işletimi olur. Her dinleme için AI üretim ücreti ödemezsin.

5. Benim önerdiğim önemli bir özellik daha var

I Like History kendi kendini geliştiren bir içerik platformu olmalı.

Yönetim panelinde bir içerik geliştirme motoru bulunabilir.

Örneğin:

Ankara'da yeni 50 tarihî nokta araştır.

İstanbul'un Bizans dönemini kapsayan noktalarını bul.

İzmir'in antik tarihini kapsayan bir içerik paketi hazırla.

Mevcut içeriklerde eksik kaynakları tespit et.

İngilizce anlatımları oluştur.

AI bunları hazırlar, editör kontrol eder ve onaylanan içerikler veri tabanına eklenir.

Benim mimari kararım şu olurdu:

I Like History'nin merkezinde yapay zekâ değil, büyük ve güvenilir bir tarihî bilgi veri tabanı bulunmalı. Yapay zekâ bu veri tabanını oluşturan, geliştiren ve gerektiğinde kullanıcıyla etkileşime giren yardımcı motor olmalı.

Böyle kurarsak hem maliyetleri kontrol ederiz hem de uygulama büyüdükçe her kullanıcı için yeniden tarih araştıran pahalı bir sisteme dönüşmez.

Bu da ilgini çekebilir.

Reklam

MERKEZİ TARİH VERİ TABANI

Onaylanmış tarihî noktalar, koordinatlar, metinler, sesler, fotoğraflar ve videolar. bunun onaylanmıs güveniligi onanmıs, kullanılmıs vs bir data mevcutmu su anda

Evet. Üstelik I Like History açısından oldukça önemli bir keşif var: Bu veri tabanını tamamen sıfırdan oluşturmak zorunda değiliz.

Dünyada tarihî yapılar, arkeolojik alanlar, kültürel miras noktaları, koordinatlar, tarihî belgeler ve fotoğraflar için hazırlanmış büyük veri kaynakları bulunuyor.

Ancak önemli bir ayrım var:

Tarihî noktanın gerçekten var olduğunun doğrulanması.

Tarihî bilgilerinin akademik olarak doğrulanması.

Fotoğraf ve videoların kullanım izninin bulunması.

Sesli anlatımın editoryal olarak onaylanması.

Bunlar birbirinden farklı doğrulama süreçleri. Tek bir veri kaynağı bunların hepsini garanti etmiyor.

1. Kullanabileceğimiz mevcut veri kaynakları

1. UNESCO World Heritage veri tabanı

Resmî ve güvenilir kaynak

UNESCO Dünya Mirası açık veri tabanı

Dünya çapındaki UNESCO miras alanları.

Kültürel ve doğal miras sınıflandırması.

Ülke ve konum bilgileri.

Listeye alınma yılı.

Koruma ve miras kriterleri.

UNESCO'nun açık veri tabanında 1.273 kayıt bulunuyor. CC BY-SA 4.0 lisansıyla sunuluyor. 

UNESCO DataHub

+1

Ayrıca UNESCO Sites Navigator var. Burada UNESCO tarafından doğrulanmış coğrafi sınırlar bulunuyor. 

UNESCO World Heritage Centre

+1

Değerlendirmem: I Like History'nin temel güvenilir veri kaynaklarından biri olmalı.

2. OpenStreetMap tarihî yerler veri tabanı

Geniş coğrafi kapsama

OpenStreetMap

Dünyanın birçok yerindeki tarihî yapılar ve kültürel noktalar harita üzerinde işaretlenmiş durumda.

Örneğin:

Kaleler.

Camiler.

Kiliseler.

Antik kentler.

Tarihî köprüler.

Müzeler.

Arkeolojik alanlar.

Tarihî anıtlar.

Veriler geliştiriciler tarafından alınarak kendi veri tabanına aktarılabilir. Ancak topluluk katkısıyla oluşturulduğu için her kaydın doğruluğu aynı seviyede değildir.

Ayrıca ODbL lisansının atıf ve türetilmiş veri tabanıyla ilgili yükümlülükleri var. 

OpenStreetMap

+1

3. Europeana dijital tarih arşivi

Görsel arşiv açısından değerli

Europeana dijital arşivi

Bence I Like History için çok önemli bir kaynak.

Avrupa'nın müze, kütüphane, arşiv ve kültür kurumlarının dijital koleksiyonlarını bir araya getiriyor.

Tarihî fotoğraflar.

Eski şehir görüntüleri.

Tarihî haritalar.

Belgeler.

Sanat eserleri.

Arşiv materyalleri.

Metadata bilgileri CC0 ile sunuluyor. Fakat önemli bir ayrıntı var: Metadata'nın serbest olması, içindeki bütün fotoğraf ve videoların serbestçe kullanılabileceği anlamına gelmiyor. Her eserin kendi hak durumunu kontrol etmek gerekiyor. 

Europeana

4. Getty Vocabularies

Getty açık kültürel miras veri tabanları

Bu kaynak daha çok tarihî ve kültürel kavramların standartlaştırılmasında işe yarar.

Örneğin:

Tarihî dönemler.

Mimari türler.

Sanat ve eser sınıflandırmaları.

Coğrafi isimler.

Sanatçı ve kurum kimlikleri.

Verileri CC0 lisansıyla kullanılabiliyor. Ancak bu bir tarihî hikâye veya kapsamlı eser kataloğu değil, yardımcı bir referans kaynağıdır. 

Getty Tools & Databases

+1

2. Türkiye için durum nasıl?

Burada önemli bir kaynak var:

Türkiye Kültür Varlıkları Envanter Sistemi.

Kültür ve Turizm Bakanlığı bünyesinde yürütülüyor.

Ancak yaptığım araştırmada bu envanterin tamamının herkese açık, indirilebilir bir veri tabanı olarak sunulduğunu doğrulayamadım.

Bakanlığın açıklamasına göre envanter bilgileri tez, akademik araştırma ve bilimsel çalışma gibi belirli amaçlarla resmî başvuru üzerinden talep edilebiliyor. 

KVMGM

Kültür Varlıkları ve Müzeler Genel Müdürlüğü açıklaması

Ben olsam I Like History için Bakanlığa ayrıca veri kullanım izni ve teknik erişim imkânı konusunda başvuru yapardım.

3. I Like History için nasıl bir güvenilirlik sistemi kurmalıyız?

Bence mevcut kaynakları birleştirip kendi merkezi veri tabanımızı oluşturmalıyız.

Ama her veriye aynı güven seviyesini vermemeliyiz.

Önerdiğim sınıflandırma:

A seviyesi

Resmî olarak doğrulanmış

UNESCO, Bakanlık, müze veya yetkili kurum kayıtlarıyla desteklenen noktalar.

B seviyesi

Akademik olarak doğrulanmış

Üniversite yayınları, bilimsel araştırmalar ve güvenilir tarih kaynaklarıyla desteklenen bilgiler.

C seviyesi

Kaynak kontrolü gerekli

Açık harita verileri, kullanıcı katkıları ve henüz akademik doğrulaması tamamlanmamış kayıtlar.

D seviyesi

Yayıma uygun değil

Kaynağı belirsiz, çelişkili veya doğrulanamayan bilgiler.

Bir tarihî noktanın veri tabanında bulunması, anlatımının otomatik olarak yayımlanacağı anlamına gelmemeli.

Her kaydın şu bilgileri olmalı:

Veri alanı

Açıklama

Kaynak

Bilginin alındığı kurum

Kaynak bağlantısı

Orijinal belge veya yayın

Koordinat

Konumun doğruluğu

Tarihsel doğrulama

Bilginin kontrol durumu

Görsel lisansı

Kullanım izni

Son kontrol

En son doğrulama tarihi

Yayın durumu

Onaylı / beklemede / reddedildi

4. Asıl yapmak istediğim şey

I Like History için bir çeşit Global Historical Knowledge Database oluşturmak.

I LIKE HISTORY

Global Historical Knowledge Database

Dünya tarihî ve kültürel miras veri tabanı

UNESCO kayıtları

Resmî kaynak

Ülke kültür envanterleri

Resmî kaynak

Akademik yayınlar

Bilimsel kaynak

Dijital arşivler

Koleksiyon

Açık coğrafi veriler

Kontrol gerekli

Sonuçta oluşturulacak içerik:

Doğrulanmış tarihî noktalar.

Koordinatlar ve coğrafi sınırlar.

Kaynaklandırılmış tarihî hikâyeler.

Lisans bilgisi bulunan fotoğraflar.

Sesli anlatımlar.

Videolar ve tarihî canlandırmalar.

5. Bence en önemli stratejik avantaj

Bu projeyi sadece bir mobil uygulama olarak görmemek gerekiyor.

Zaman içerisinde I Like History'nin kendi tarihî veri tabanı, uygulamanın kendisinden bile daha değerli bir varlığa dönüşebilir.

Çünkü:

Aynı veriyi Android kullanır.

Aynı veriyi iOS kullanır.

Web sitesi kullanır.

Yapay zekâ tarih asistanı kullanır.

İleride müzeler ve turizm kuruluşları kullanabilir.

Benim önerim: Önce dünya genelindeki mevcut açık ve resmî veri kaynaklarını birleştiren bir veri toplama altyapısı kurmak. Ardından yapay zekâyla kayıtları sınıflandırmak, kaynaklarını ilişkilendirmek ve doğrulanmış içerikleri yayımlamak.

Böylece 100 tarihî noktayla başlayan sistem, yıllar içinde yüz binlerce noktaya genişleyebilir.

Ve en önemlisi, her seferinde yeniden araştırma yapan bir uygulama değil, sürekli büyüyen kendi bilgi hazinesine sahip bir platform olur.

 
