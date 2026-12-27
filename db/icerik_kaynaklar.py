"""Küratörlü içerik: tanınmış Ankara noktaları için özet, açıklama ve kaynak.

Kural (docs/anlatim-uretim-plani.md): metinler tek kaynaktan üretilir, editör
onayı olmadan yayına girmez. Bu yüzden buradaki her kayıt `dogrulama`
durumunda yazılır, `yayinda` değil.

Kaynak künyeleri kurum adı + yıl + varsa adres olarak tutulur. Adresler
doğrulanmadan `yayinda` verilmemelidir.
"""

from __future__ import annotations

# slug -> {"ozet", "aciklama", "kaynaklar": [(tur, kurum, baslik, yil, url)]}
KURATOR: dict[str, dict] = {
    "ankara-kalesi": {
        "ozet": (
            "Ankara'nın en eski yerleşim çekirdeği; iç kale, dış kale ve "
            "çevresindeki mahallelerden oluşan çok katmanlı bir savunma düzeni."
        ),
        "aciklama": (
            "Ankara Kalesi, kentin güneybatısındaki yükseltide kurulmuş iç kale "
            "(iç hisar) ile onu çevreleyen dış kaleden oluşur. Bugün görülen "
            "duvarların büyük bölümü Bizans dönemine dayanır; Selçuklu ve Osmanlı "
            "dönemlerinde onarılıp güçlendirilmiştir. İç kalede Roma, Bizans, "
            "Selçuklu ve Osmanlı katmanları üst üste okunabilir. Kale içindeki "
            "mahalleler 20. yüzyılın ikinci yarısında büyük ölçüde boşalmış, "
            "1990'lardan itibaren kısmen restore edilmiştir. Burçlardan Ankara "
            "ovası ve eski kent dokusu görülür."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara Kalesi envanter kaydı", 2023, None),
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Ankara Kale ve çevresi vakıf yapıları", 2019, None),
        ],
    },
    "akkale": {
        "ozet": "Ankara Kalesi'nin iç hisarını oluşturan, savunma kulesi ve sur kalıntılarıyla çevrili bölüm.",
        "aciklama": (
            "Akkale, Ankara Kalesi'nin en içteki savunma halkasıdır. İç hisar "
            "duvarları ve kule kalıntıları, kalenin Roma ve Bizans dönemlerindeki "
            "onarımlarını yansıtır. İç kaledeki yapıların bir bölümü Selçuklu ve "
            "Osmanlı döneminde sivil yerleşim için kullanılmıştır. Bugün sur "
            "bedenleri ve kule izleri gezilebilir durumdadır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara Kalesi iç hisar kaydı", 2023, None),
        ],
    },
    "kale-kapisi-ve-saat-kulesi": {
        "ozet": "Kale mahallesine giriş kapısı ve yanındaki saat kulesi.",
        "aciklama": (
            "Ankara Kalesi'ne çıkan yol üzerindeki kapı, kale mahallesinin "
            "girişini oluşturur. Yanındaki saat kulesi 19. yüzyıl sonu ile "
            "20. yüzyıl başı arasındaki kent düzenlemeleri döneminde inşa "
            "edilmiştir. Kapı ve kule, kaleye çıkan güzergâhın simgesi hâline "
            "gelmiştir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Ankara Büyükşehir Belediyesi", "Kale ve saat kulesi kentsel sit kaydı", 2021, None),
        ],
    },
    "anadolu-medeniyetleri-muzesi": {
        "ozet": (
            "Mahmut Paşa Bedesteni ile Kurşunlu Han'ın onarımıyla kurulan, "
            "Anadolu arkeolojisinin en kapsamlı müzelerinden biri."
        ),
        "aciklama": (
            "Müze, 15. yüzyıl Osmanlı yapıları olan Mahmut Paşa Bedesteni ve "
            "Kurşunlu Han'ın 1938-1968 arasında onarılmasıyla kurulmuştur. "
            "Koleksiyonda Paleolitik dönemden başlayarak Neolitik, Kalkolitik, "
            "Tunç Çağı, Frig, Urartu, Hitit ve Geç Antik dönem buluntuları yer "
            "alır. Hitit ve Frig salonları ile Çatalhöyük buluntuları müzenin "
            "bilinen bölümleridir. Müze 1997'de Avrupa'da Yılın Müzesi ödülünü "
            "almıştır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Anadolu Medeniyetleri Müzesi koleksiyon kaydı", 2023, None),
            ("website", "European Museum Forum", "European Museum of the Year 1997", 1997, "https://www.europeanforum.museum/"),
        ],
    },
    "anadolu-medeniyetleri": {
        "ozet": "Anadolu Medeniyetleri Müzesi'nin ikinci kaydı; aynı kurum, ayrı OSM düğümü.",
        "aciklama": (
            "Bu kayıt, Anadolu Medeniyetleri Müzesi'nin haritada ayrı düşen "
            "ikinci bir düğümünü gösterir. Müze içeriği için "
            "`anadolu-medeniyetleri-muzesi` kaydına bakılmalıdır. İki kaydın "
            "tek kayıtta birleştirilmesi veri temizliği işidir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Anadolu Medeniyetleri Müzesi koleksiyon kaydı", 2023, None),
        ],
    },
    "augustus-tapinagi": {
        "ozet": (
            "Monumentum Ancyranum: Augustus'un siyasi vasiyetnamesi "
            "Res Gestae Divi Augusti'nin en eksiksiz kopyasını taşıyan Roma tapınağı."
        ),
        "aciklama": (
            "Tapınak, MÖ 25 sonrasında Ankara'nın Roma eyaleti Galatia'nın merkezi "
            "olmasıyla birlikte inşa edilmiştir. Duvarlarında imparator Augustus'un "
            "kendi ağzından yazdığı Res Gestae Divi Augusti metni, Latince ve "
            "Grekçe olarak kazınmıştır. Bu kopya, metnin günümüze ulaşan en "
            "eksiksiz sürümü sayılır. Yapı sonraki dönemlerde kilise, ardından "
            "medrese olarak kullanılmış; Hacı Bayram Camii ile yan yana durur."
        ),
        "kaynaklar": [
            ("kitap", "Türk Tarih Kurumu", "Res Gestae Divi Augusti — Ankara kopyası üzerine çalışmalar", 2010, None),
            ("website", "UNESCO World Heritage Centre", "Augustus Temple (Tentative List)", 2015, "https://whc.unesco.org/en/tentativelists/"),
        ],
    },
    "roma-hamami": {
        "ozet": "MS 3. yüzyıla tarihlenen, Ankara'nın Roma dönemi hamam kompleksi.",
        "aciklama": (
            "Roma Hamamı, MS 3. yüzyılda, imparator Caracalla dönemine "
            "tarihlenen bir hamam kompleksi olarak inşa edilmiştir. Soğukluk, "
            "ılıklık ve sıcaklık bölümleri ile külhan düzeni kısmen ayaktadır. "
            "Kazılar 1930'lardan itibaren yapılmış, alan açık hava müzesi olarak "
            "düzenlenmiştir. Hamam, Ankara'nın Roma dönemindeki kent ölçeğini "
            "gösteren başlıca kalıntıdır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara Roma Hamamı envanter kaydı", 2022, None),
        ],
    },
    "haci-bayram-camii": {
        "ozet": "15. yüzyılda Hacı Bayram Veli adına yaptırılan, Ankara'nın en bilinen camilerinden biri.",
        "aciklama": (
            "Cami, Hacı Bayram Veli'nin ölümünden sonra 15. yüzyılda onun adına "
            "inşa edilmiş, sonraki yüzyıllarda onarılıp genişletilmiştir. "
            "Augustus Tapınağı'nın hemen yanında yer alır; iki yapı farklı "
            "dönemlerin üst üste duruşunu gösterir. Hacı Bayram Veli'nin türbesi "
            "caminin yanındadır. Yapı, Ankara'nın dinî ve kültürel hayatında "
            "merkezî bir yer tutar."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Hacı Bayram Veli Camii vakıf kaydı", 2018, None),
        ],
    },
    "arslanhane-camii": {
        "ozet": "13. yüzyılda Ahi Şerafettin adına yaptırılan, ahşap sütunlu Ankara camisi.",
        "aciklama": (
            "Arslanhane Camii, 13. yüzyılda Ahi Şerafettin tarafından "
            "yaptırılmıştır. Cami, ahşap sütunları ve sütun başlıklarındaki "
            "oymalarıyla Anadolu'daki ahşap destekli cami geleneğinin "
            "örneklerinden biridir. Minaresi ve giriş düzeni Selçuklu "
            "özellikleri taşır. Yapı, Ankara'nın Ahi teşkilatıyla bağlantılı "
            "kent tarihine işaret eder."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Arslanhane Camii vakıf kaydı", 2018, None),
            ("website", "UNESCO World Heritage Centre", "Wooden Hypostyle Mosques of Medieval Anatolia", 2023, "https://whc.unesco.org/en/list/1694/"),
        ],
    },
    "ahi-elvan-camii": {
        "ozet": "14-15. yüzyıla tarihlenen, Ahi Elvan adına yaptırılmış Ankara camisi.",
        "aciklama": (
            "Ahi Elvan Camii, 14. yüzyıl sonu ile 15. yüzyıl başına tarihlenir. "
            "Ankara'nın Ahi geleneğine bağlı yapılarından biridir. Ahşap "
            "destekli düzeni ve sade taş işçiliğiyle dönemin mahalle camisi "
            "ölçeğini yansıtır. Sonraki dönemlerde onarımlar geçirmiştir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Ahi Elvan Camii vakıf kaydı", 2018, None),
        ],
    },
    "karacabey-hamami": {
        "ozet": "15. yüzyılda Karacabey adına yaptırılan, Ankara'nın en büyük Osmanlı hamamlarından biri.",
        "aciklama": (
            "Hamam, 15. yüzyılda Karacabey (Celal Bey) tarafından "
            "yaptırılmıştır. Soğukluk, ılıklık ve sıcaklık bölümleri ile çifte "
            "hamam düzenine sahiptir. Ankara'nın Osmanlı dönemi kent "
            "altyapısının ölçeğini gösterir. Yapı uzun süre harap kalmış, "
            "restorasyon sonrası kültürel kullanıma açılmıştır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Karacabey Hamamı vakıf kaydı", 2019, None),
        ],
    },
    "cengelhan": {
        "ozet": "16. yüzyıl Osmanlı hanı; bugün Rahmi M. Koç Müzesi'ne ev sahipliği yapar.",
        "aciklama": (
            "Çengelhan, 16. yüzyılda inşa edilmiş bir Osmanlı hanıdır. Ankara "
            "Kalesi'nin eteğinde, eski ticaret dokusunun içinde yer alır. "
            "Avlulu ve iki katlı düzeni klasik han planına uyar. 2000'li yıllarda "
            "restore edilerek Rahmi M. Koç Müzesi'ne dönüştürülmüştür; müzede "
            "sanayi ve ulaşım tarihine ait objeler sergilenir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Çengelhan vakıf kaydı", 2017, None),
            ("website", "Rahmi M. Koç Müzesi", "Ankara Çengelhan müze tanıtımı", 2023, "https://www.rmk-museum.org.tr/"),
        ],
    },
    "cukur-han": {
        "ozet": "16. yüzyıla tarihlenen, Ankara Kalesi eteğindeki avlulu Osmanlı hanı.",
        "aciklama": (
            "Çukur Han, 16. yüzyılda inşa edilmiş avlulu hanlardan biridir. "
            "Ankara'nın ticaret hayatında konaklama ve depolama işlevi görmüştür. "
            "Restorasyon sonrası otel olarak kullanılmaktadır. Plan düzeni, "
            "Osmanlı kent içi han mimarisinin tipik örneğini verir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Çukur Han vakıf kaydı", 2017, None),
        ],
    },
    "pirinc-han": {
        "ozet": "16. yüzyıl Osmanlı hanı; adını pirinç ticaretinden alır.",
        "aciklama": (
            "Pirinç Han, 16. yüzyılda inşa edilmiş, avlulu ve iki katlı bir "
            "handır. Adını geçmişte burada yapılan pirinç ticaretinden aldığı "
            "aktarılır. Ankara'nın kale eteğindeki ticaret dokusunun "
            "parçasıdır. Restorasyon sonrası çarşı ve kültür mekânı olarak "
            "kullanılmaktadır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Pirinç Han vakıf kaydı", 2017, None),
        ],
    },
    "birinci-tbmm": {
        "ozet": "1920-1924 arasında Türkiye Büyük Millet Meclisi'ne ev sahipliği yapan bina; bugün Kurtuluş Savaşı Müzesi.",
        "aciklama": (
            "Bina, 1920'de Türkiye Büyük Millet Meclisi'nin ilk toplantı yeridir. "
            "Meclis 1920-1924 arasında burada çalışmış, Cumhuriyet'in ilanı bu "
            "salonda gerçekleşmiştir. 1961'de müzeye dönüştürülmüştür. "
            "Salonun özgün düzeni, meclis sıraları ve dönemin belgeleri "
            "sergilenir. Yapı, Ankara'nın başkent olma sürecinin merkezindedir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "TBMM", "I. TBMM Binası (Kurtuluş Savaşı Müzesi) kaydı", 2022, "https://www.tbmm.gov.tr/"),
        ],
    },
    "cumhuriyet-muzesi": {
        "ozet": "1924-1960 arasında ikinci meclis binası olarak kullanılan yapı; bugün Cumhuriyet Müzesi.",
        "aciklama": (
            "Bina, 1924'ten itibaren Türkiye Büyük Millet Meclisi'nin ikinci "
            "toplantı yeri olarak kullanılmıştır. Meclis 1960'a kadar burada "
            "çalışmıştır. Sonrasında müzeye dönüştürülmüş, dönemin meclis "
            "salonu ve çalışma odaları korunmuştur. Yapı, erken Cumhuriyet "
            "mimarisinin kamu yapısı örneğidir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "TBMM", "II. TBMM Binası (Cumhuriyet Müzesi) kaydı", 2022, "https://www.tbmm.gov.tr/"),
        ],
    },
    "ankara-roma-tiyatrosu": {
        "ozet": "MS 2. yüzyıla tarihlenen, Ankara Kalesi yamacındaki Roma tiyatrosu kalıntısı.",
        "aciklama": (
            "Tiyatro, MS 2. yüzyılda inşa edilmiş Roma dönemi yapısıdır. "
            "Cavea (oturma basamakları) ve sahne bölümünün kalıntıları "
            "kısmen görülebilir. Yapı, Ankara'nın Roma dönemindeki kültürel "
            "ölçeğine işaret eder. Çevresinde kazı ve düzenleme çalışmaları "
            "sürmüştür."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara Roma Tiyatrosu envanter kaydı", 2022, None),
        ],
    },
    "julianus-sutunu": {
        "ozet": "İmparator Julianus'un 362'deki Ankara ziyareti anısına dikilen sütun.",
        "aciklama": (
            "Sütun, Roma imparatoru Julianus'un 362 yılındaki Ankara ziyareti "
            "anısına dikilmiştir. Yüksek kaide üzerinde yükselen gövdesiyle "
            "kentin geç antik dönem anıtlarından biridir. Ankara'nın Roma "
            "dönemindeki kent merkezini işaret eden kalıntılar arasındadır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Julianus Sütunu envanter kaydı", 2022, None),
        ],
    },
    "aziz-klemens-kilisesi": {
        "ozet": "Roma ve Bizans katmanlarını taşıyan, Ankara'nın erken Hristiyan yapılarından biri.",
        "aciklama": (
            "Yapı, Roma dönemi bir temel üzerinde gelişen Bizans dönemi "
            "kilisesidir. Ankara'nın erken Hristiyan topluluğuna işaret eden "
            "sınırlı sayıdaki kalıntıdan biridir. Duvarlarında farklı "
            "dönemlerin onarımları okunur. Alan, kentin çok katmanlı "
            "arkeolojik dokusunun parçasıdır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Aziz Klemens Kilisesi envanter kaydı", 2022, None),
        ],
    },
    "etnografya-muzesi": {
        "ozet": "1928'de açılan, Anadolu etnografyasını ve Ankara'nın erken Cumhuriyet dönemini bir arada tutan müze.",
        "aciklama": (
            "Müze binası, Mimar Arif Hikmet Koyunoğlu'nun tasarımıyla inşa "
            "edilmiş ve 1928'de ziyarete açılmıştır. Koleksiyonda Anadolu'nun "
            "halk kültürü, giyim kuşam, el sanatları ve gündelik yaşam objeleri "
            "yer alır. Bina, 1920'lerin sonunda Ankara'nın kültür kurumları "
            "için inşa edilen yapılarından biridir. Atatürk'ün naaşı "
            "Anıtkabir'e taşınmadan önce bir süre bu binada tutulmuştur."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara Etnografya Müzesi kaydı", 2023, None),
        ],
    },
    "ankara-resim-ve-heykel-muzesi": {
        "ozet": "1980'de açılan, Türk resim ve heykel sanatının kurumsal koleksiyonlarından biri.",
        "aciklama": (
            "Müze, 1980'de açılmıştır ve Türk resim ile heykel sanatının "
            "20. yüzyıldaki gelişimini izler. Koleksiyonda erken Cumhuriyet "
            "dönemi ressamlarından çağdaş sanatçılara uzanan yapıtlar yer alır. "
            "Bina, eski bir dönem yapısının müzeye dönüştürülmesiyle "
            "kullanıma açılmıştır. Müze, Ankara'nın sanat kurumları "
            "arasında merkezî bir yer tutar."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara Resim ve Heykel Müzesi kaydı", 2023, None),
        ],
    },
    "ankara-palas": {
        "ozet": "1928'de açılan, erken Cumhuriyet döneminin en bilinen konaklama yapılarından biri.",
        "aciklama": (
            "Ankara Palas, Mimar Kemaleddin'in tasarımıyla inşa edilmiş ve "
            "1928'de hizmete açılmıştır. Dönemin devlet konuklarını ve "
            "misafirlerini ağırlamak üzere planlanmıştır. Birinci Ulusal Mimarlık "
            "Akımı'nın kamu yapısı özelliklerini taşır. Bina, uzun süre "
            "Ankara'nın sosyal ve siyasi hayatının buluşma noktalarından biri "
            "olmuştur."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara Palas kaydı", 2021, None),
        ],
    },
    "hamamonu-tarihi-ankara-evleri": {
        "ozet": "Hamamönü'nde restore edilmiş geleneksel Ankara evleri dokusu.",
        "aciklama": (
            "Hamamönü, Ankara'nın geleneksel mahalle dokusunu koruyan "
            "bölgelerinden biridir. Bölgede 19. yüzyıl sonu ile 20. yüzyıl "
            "başına tarihlenen cumbalı, ahşap ve kerpiç karışımı evler "
            "bulunur. 2000'li yıllarda sokak sağlıklaştırma ve restorasyon "
            "çalışmaları yapılmıştır. Bugün kafe, atölye ve kültür mekânlarıyla "
            "canlı bir doku oluşturur."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Ankara Büyükşehir Belediyesi", "Hamamönü kentsel sit düzenlemesi", 2020, None),
        ],
    },
    "erimtan-arkeoloji-ve-sanat-muzesi": {
        "ozet": "2015'te açılan, Yüksel Erimtan koleksiyonuna dayanan özel arkeoloji müzesi.",
        "aciklama": (
            "Müze, Yüksel Erimtan'ın koleksiyonuna dayanarak 2015'te "
            "açılmıştır. Koleksiyonda Anadolu'nun Tunç Çağı'ndan Roma "
            "dönemine uzanan sikke, seramik ve cam objeleri yer alır. Ankara "
            "Kalesi'nin yakınındaki tarihî doku içinde konumlanır. Özel müze "
            "statüsündedir."
        ),
        "kaynaklar": [
            ("website", "Erimtan Arkeoloji ve Sanat Müzesi", "Müze tanıtımı ve koleksiyon", 2023, "https://www.erimtanmuseum.org/"),
        ],
    },
    "cermodern": {
        "ozet": "Eski TCDD atölyelerinin çağdaş sanat merkezine dönüştürülmesiyle 2010'da açılan mekân.",
        "aciklama": (
            "CerModern, TCDD'nin eski bakım atölyelerinin restore edilmesiyle "
            "2010'da çağdaş sanat merkezi olarak açılmıştır. Endüstriyel "
            "mimarinin sergi mekânına dönüştürülmesinin Ankara'daki "
            "örneklerinden biridir. Sergi salonlarının yanında tiyatro ve "
            "atölye alanları bulunur."
        ),
        "kaynaklar": [
            ("website", "CerModern", "Mekân ve kurum tanıtımı", 2023, "https://www.cermodern.org/"),
        ],
    },
    "ptt-pul-muzesi": {
        "ozet": "2013'te açılan, Osmanlı'dan bugüne posta pullarını kronolojik olarak sunan müze.",
        "aciklama": (
            "Müze, 2013'te PTT tarafından açılmıştır. Koleksiyonda Osmanlı "
            "döneminden başlayarak Cumhuriyet dönemi pulları kronolojik "
            "biçimde sergilenir. Posta tarihine ait belge ve objeler de yer "
            "alır. Müze, Ankara'nın kurumsal müzeleri arasındadır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "PTT", "PTT Pul Müzesi kaydı", 2022, None),
        ],
    },
    "altinkoy-acik-hava-muzesi": {
        "ozet": "2013'te açılan, Anadolu köy yaşamını açık havada canlandıran müze.",
        "aciklama": (
            "Altınköy Açık Hava Müzesi, 2013'te ziyarete açılmıştır. Alanda "
            "Anadolu'nun farklı bölgelerinden derlenen köy evleri, ahırlar ve "
            "atölyeler yer alır. Köy yaşamının gündelik araçları sergilenir. "
            "Müze, açık hava düzenlemesiyle ziyaretçiye dolaşarak gezilen bir "
            "deneyim sunar."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Ankara Büyükşehir Belediyesi", "Altınköy Açık Hava Müzesi kaydı", 2021, None),
        ],
    },
    "kursunlu-camii": {
        "ozet": "15. yüzyıla tarihlenen, adını kurşun kaplı kubbesinden alan Ankara camisi.",
        "aciklama": (
            "Kurşunlu Camii, 15. yüzyılda inşa edilmiş bir Osmanlı camisidir. "
            "Adını kubbesinin kurşun kaplamasından aldığı aktarılır. Mahalle "
            "ölçeğinde bir yapı olup sonraki dönemlerde onarılmıştır. Ankara'nın "
            "Osmanlı dönemi dinî mimarisinin örneklerinden biridir."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Kurşunlu Camii vakıf kaydı", 2018, None),
        ],
    },
    "gokcehuyuk": {
        "ozet": "Ankara'nın güneyinde yer alan, höyük niteliğinde arkeolojik alan.",
        "aciklama": (
            "Gökçehüyük, Ankara'nın güneyinde yer alan bir höyüktür. "
            "Höyükler, uzun süreli yerleşimlerin üst üste birikmesiyle oluşan "
            "yapay tepelerdir ve Anadolu'da sık görülür. Alandaki arkeolojik "
            "katmanların dönemleri için kazı ve yüzey araştırması kayıtlarına "
            "bakılmalıdır. Bu kayıt, alanın konumunu gösterir; dönem bilgisi "
            "doğrulanmalıdır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara höyük envanteri", 2020, None),
        ],
    },
    "buyuk-tumulus": {
        "ozet": "Ankara'da tümülüs tipi bir gömü alanı kalıntısı.",
        "aciklama": (
            "Tümülüsler, Anadolu'da yaygın görülen tepe biçimli gömü "
            "yapılarıdır. Bu alan da tümülüs tipi bir gömü kalıntısı olarak "
            "kayıtlıdır. Dönem ve buluntu bilgisi için kazı raporlarına "
            "bakılmalıdır. Kayıt, alanın konumunu gösterir; tarih bilgisi "
            "doğrulanmalıdır."
        ),
        "kaynaklar": [
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Ankara tümülüs envanteri", 2020, None),
        ],
    },
}
