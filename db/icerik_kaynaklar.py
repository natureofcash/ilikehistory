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

    "ankara-rahmi-m-koc-muzesi": {
        "ozet": (
            "Ankara'nın ilk sanayi müzesi; Çengel Han ve Safranhan adlı iki "
            "tarihî handa 2005'te açıldı."
        ),
        "aciklama": (
            "Çengelhan Rahmi M. Koç Müzesi, Ankara Kalesi'nin ana giriş "
            "kapısının karşısında, eskiden At Pazarı olarak bilinen mevkide "
            "yer alır. Müze 2005 yılında ziyarete açılmıştır ve Ankara'nın ilk "
            "sanayi müzesidir. İki tarihî yapıda hizmet verir: 1522'de Kanuni "
            "Sultan Süleyman döneminde Damat Rüstem Paşa tarafından "
            "yaptırılan Çengel Han ve 1511'de inşa edilmiş Safranhan. Çengel "
            "Han, 20. yüzyılın sonlarında terk edilmeden önce tiftik, yapağı "
            "ve ham deri toptan satışlarının yapıldığı bir depo olarak "
            "kullanılmıştı; Vehbi Koç'un iş hayatına başladığı dükkân da bu "
            "handadır. Safranhan ise cumhuriyetin ilk yıllarında hapishane, "
            "sonrasında depo olarak kullanılmış, 2016'da biten restorasyonun "
            "ardından müzeye katılmıştır. Müze 18 bölümden oluşur ve "
            "denizcilikten karayolu taşımacılığına, tarımdan tıbba uzanan "
            "10.000'den fazla obje sergiler. Müzenin denetimi Anadolu "
            "Medeniyetleri Müzesi Müdürlüğünce yapılır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Çengelhan Rahmi M. Koç Müzesi", 2026, "https://tr.wikipedia.org/wiki/%C3%87engelhan_Rahmi_Ko%C3%A7_M%C3%BCzesi"),
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Çengelhan Rahmi M. Koç Müzesi kültür envanteri kaydı", 2023, None),
        ],
    },
    "ankara-vakif-eserleri-muzesi": {
        "ozet": (
            "Altındağ'da vakıf eserlerini bir araya getiren müze; 7 Mayıs "
            "2007'de ziyarete açıldı."
        ),
        "aciklama": (
            "Ankara Vakıf Eserleri Müzesi (AVEM), Ankara'nın Altındağ "
            "ilçesinde bulunan bir müzedir. 7 Mayıs 2007 tarihinde ziyarete "
            "açılmıştır. Müzenin denetimi, Etnografya Müzesi Müdürlüğünce "
            "yapılmaktadır. Vakıflar Genel Müdürlüğüne bağlı koleksiyon "
            "anlayışıyla çalışan müze, farklı dönemlere ait vakıf "
            "eserlerini bir arada sergiler. Koleksiyonun ayrıntısı ve sergi "
            "düzeni için müzenin güncel yayınlarına bakılmalıdır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Ankara Vakıf Eserleri Müzesi", 2026, "https://tr.wikipedia.org/wiki/Ankara_Vak%C4%B1f_Eserleri_M%C3%BCzesi"),
            ("kurum_envanteri", "Vakıflar Genel Müdürlüğü", "Ankara Vakıf Eserleri Müzesi kaydı", 2020, None),
        ],
    },
    "cin-ali-muzesi": {
        "ozet": (
            "Cin Ali çizgi karakterinin doğuşunu ve öğretim materyallerini "
            "sergileyen müze; 2019'da Kavaklıdere'de kuruldu."
        ),
        "aciklama": (
            "Cin Ali Müzesi, Ankara'da, Bülten Sokak No:32 Kavaklıdere'de "
            "bulunmaktadır. Cin Ali çizgi karakterinin tasarlanma sürecini ve "
            "Rasim Kaygusuz tarafından geliştirilmiş öğretim materyallerini "
            "sergileyen bir kurumdur. Cin Ali Eğitim ve Kültür Vakfı "
            "tarafından 2019 yılında kurulmuştur. Müze, bir çocuk edebiyatı "
            "karakterinin okuma öğretiminde nasıl araç hâline geldiğini "
            "belgeleyen bir koleksiyon sunar."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Cin Ali Müzesi", 2026, "https://tr.wikipedia.org/wiki/Cin_Ali_M%C3%BCzesi"),
        ],
    },
    "gokyay-vakfi-satranc-muzesi": {
        "ozet": (
            "Akın Gökyay'ın satranç takımı koleksiyonunu sergileyen tematik "
            "müze; 2015'te Altındağ'da açıldı."
        ),
        "aciklama": (
            "Gökyay Vakfı Satranç Müzesi, Ankara'nın Altındağ ilçesinde 2015 "
            "yılında açılmış tematik bir müzedir. Yaklaşık 1.000 metrekarelik "
            "bir alana kurulu olan müze içinde, satranç takımı koleksiyoncusu "
            "Akın Gökyay'ın dünyanın farklı yerlerinden topladığı satranç "
            "takımları sergilenir. Koleksiyon, satranç takımlarının malzeme "
            "ve biçim çeşitliliğini bir arada gösterir. Müze, Kültür ve "
            "Turizm Bakanlığı özel ödülünü 2022 yılında almıştır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Gökyay Vakfı Satranç Müzesi", 2026, "https://tr.wikipedia.org/wiki/G%C3%B6kyay_Vakf%C4%B1_Satran%C3%A7_M%C3%BCzesi"),
        ],
    },
    "kelime-muzesi": {
        "ozet": (
            "Türkçe kelimeleri, atasözlerini ve deyimleri sergileyen dil "
            "müzesi; 26 Eylül 2022'de Ankara Kalesi yanında açıldı."
        ),
        "aciklama": (
            "Kelime Müzesi, Ankara'da 2022'de kurulan modern dil müzesidir ve "
            "Türkiye'de alanındaki ilk müzedir. Yaşayan müze formatında hizmet "
            "veren müzede sergilenen eserler dönemsel olarak değişmektedir. "
            "Yazar Şermin Yaşar tarafından, Türkçe kelimelerin, "
            "atasözlerinin ve deyimlerin anlamlarını çocuklara ve gençlere "
            "öğretmek amacıyla kurulmuştur. 2022 yılında, Dil Bayramı'nın "
            "kutlandığı 26 Eylül günü ziyarete açılmıştır. Altındağ "
            "ilçesindeki Ankara Kalesi yanında, Anadolu Medeniyetleri "
            "Müzesi'nin karşısında bulunur. Müzenin bulunduğu bina geçmiş "
            "yıllarda tiftik ambarı olarak kullanılmıştır; yığma taştan "
            "yapılmış dört katlı tarihî bir yapıdır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Kelime Müzesi", 2026, "https://tr.wikipedia.org/wiki/Kelime_M%C3%BCzesi"),
        ],
    },
    "odtu-bilim-ve-teknoloji-muzesi": {
        "ozet": (
            "ODTÜ yerleşkesinde Anadolu'da teknoloji tarihini belgeleyen müze "
            "kompleksi; 2003'te kuruldu."
        ),
        "aciklama": (
            "ODTÜ Bilim ve Teknoloji Müzesi, 2003 yılında Ankara'da kurulan ve "
            "Orta Doğu Teknik Üniversitesi'ne bağlı müzedir. Müzenin amacı MÖ "
            "7000 yılından beri Anadolu'da gelişen teknolojinin tarihini "
            "belgelemek ve günümüz teknolojisini sergilemektir. Kurulma "
            "çalışmalarına 2001'de başlanmış, 2005'te tamamlanmıştır. "
            "Yerleşkede bulunan müze kompleksi dört ana elemandan oluşur: "
            "geçmişten günümüze bilim ve teknoloji gelişimini gösteren sergi "
            "binası 'Büyük Silo', Ulaşım Tarihi sergisi binası 'Hangar', "
            "50'den fazla etkileşimli deneyin bulunduğu Uygulamalı Bilim "
            "Merkezi binası 'UFO' ve açık hava sergisi."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "ODTÜ Bilim ve Teknoloji Müzesi", 2026, "https://tr.wikipedia.org/wiki/ODT%C3%9C_Bilim_ve_Teknoloji_M%C3%BCzesi"),
        ],
    },
    "mehmet-akif-ersoy-evi-muzesi": {
        "ozet": (
            "Taceddin Dergâhı'ndaki ev; İstiklâl Marşı'nın yazıldığı yer "
            "olarak müzeye dönüştürüldü."
        ),
        "aciklama": (
            "Mehmet Âkif Ersoy Müze Evi, Ankara'nın Altındağ ilçesinde, "
            "Hacettepe Üniversitesi Merkez Kampüsü sınırları içinde yer alır. "
            "Vaktiyle Taceddin Dergâhı olan iki katlı ahşap yapı, savaş "
            "yıllarında Taceddin Şeyhi tarafından Mehmet Âkif'e tahsis "
            "edilmişti. Yapı 1949'da Şehir Meclisi kararıyla müze eve "
            "dönüştürüldü, ancak uzun yıllar harap kaldı; 1982'de yeniden "
            "onarıldı ve 1984'te ziyarete açıldı. Şair, 1. TBMM Burdur "
            "Milletvekili olduğu yıllarda bu evde yaşamış, İstiklâl Marşı'nı "
            "ve Bülbül şiirini burada yazmıştır. Müzede Âkif'e ait cep saati, "
            "gözlük, tespih ve tüfek ile şairin yüz kalıbı sergilenir. Evin "
            "karşısında 2003'te yapılmış bir büst ile İstiklâl Marşı'nın ilk "
            "iki kıtasının yazılı olduğu bir kitabe bulunur. Dergâh ilk olarak "
            "Kanuni Sultan Süleyman tarafından Celvetiler için yaptırılmış, "
            "1826'da onarılıp Sultan Abdülmecit döneminde türbe, dergâh evi, "
            "çeşme, hazire ve camiden oluşan bir külliyeye "
            "dönüştürülmüştür."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Mehmet Akif Ersoy Müze Evi", 2026, "https://tr.wikipedia.org/wiki/Mehmet_Akif_Ersoy_M%C3%BCze_Evi"),
            ("kurum_envanteri", "Kültür ve Turizm Bakanlığı", "Taceddin Dergâhı kültür envanteri kaydı", 2023, None),
        ],
    },
    "devlet-mezarligi-muzesi": {
        "ozet": (
            "Devlet Mezarlığı içindeki müze; cumhurbaşkanları ve Kurtuluş "
            "Savaşı komutanlarının eşyalarını sergiler."
        ),
        "aciklama": (
            "Devlet Mezarlığı Müzesi, Yenimahalle'de, Atatürk Orman Çiftliği "
            "arazisi içindeki Devlet Mezarlığı'nda yer alır. Mezarlık, 6 Kasım "
            "1981 tarihli ve 2549 sayılı Kanun'un 11 Kasım 1981'de Resmî "
            "Gazete'de yayımlanmasıyla kurulmuş, 30 Ağustos 1988 günü devlet "
            "töreniyle hizmete açılmıştır. 536.000 metrekarelik alanın "
            "356.000 metrekaresi yeşil alandır ve park halka açıktır; "
            "yönetimi Millî Savunma Bakanlığındadır. Müzede defnedilen "
            "cumhurbaşkanları ve Kurtuluş Savaşı komutanlarına ait eşyalar, "
            "resimler ve dergiler sergilenir. Park içindeki 'Cumhuriyet Tarih "
            "Yolu', 19 Mayıs 1919'dan Cumhuriyet'in kuruluşuna kadarki "
            "dönemi heykel ve simgelerle canlandırır; düzenleme için 600 ton "
            "Marmara mermeri kullanılmış, heykeller Prof. Dr. Rahmi Aksungur "
            "tarafından yapılmıştır. Tören alanındaki sekizgen 'Simge' yapısı "
            "otağ çadırı formundadır; altındaki 'Anısal Duvar'a her yeni "
            "cumhurbaşkanı için bir taş eklenir."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Devlet Mezarlığı", 2026, "https://tr.wikipedia.org/wiki/Devlet_Mezarl%C4%B1%C4%9F%C4%B1"),
            ("kurum_envanteri", "Millî Savunma Bakanlığı", "Devlet Mezarlığı Müdürlüğü kaydı", 2020, None),
        ],
    },
    "kul-tigin-yaziti": {
        "ozet": (
            "MS 732'de Bilge Kağan tarafından kardeşi Kül Tigin için "
            "diktirilen yazıt; Türk dilinin en eski yazılı belgelerinden."
        ),
        "aciklama": (
            "Kül Tigin Yazıtı veya Kül Tigin Kitabesi, Bilge Kağan'ın kardeşi "
            "ve İkinci Doğu Göktürk Kağanlığı'nın yöneticisi Kül Tigin'in "
            "ölümü üzerine MS 732'de Orhun Vadisinde diktirilmiş yazıttır. "
            "Bilge Kağan yazıtı, kardeşinin hizmetlerinden duyduğu minneti "
            "göstermek amacıyla diktirmiştir ve yazıtta Bilge Kağan konuşur. "
            "Türkologların Orhun Yazıtları olarak adlandırdığı yazıtlardan "
            "biridir ve Türk dilinin en eski yazıtlarındandır. Özgün yazıt "
            "Moğolistan'da, eski Moğol başşehri Karakurum'un 32 km güneyinde, "
            "boz bir granit kaya üzerindedir. Ankara'da bu adla kayıtlı nokta, "
            "yazıtın özgün yerini değil kentteki anıtsal temsilini gösterir; "
            "bu temsilin yapım yılı ve banisi doğrulanmalıdır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Kül Tigin Yazıtı", 2026, "https://tr.wikipedia.org/wiki/K%C3%BCl_Tigin_Yaz%C4%B1t%C4%B1"),
        ],
    },
    "karyagdi-hatun-turbesi": {
        "ozet": (
            "Altındağ'da, Ankara'nın tarihî mahalle dokusu içinde yer alan "
            "anıt mezar."
        ),
        "aciklama": (
            "Karyağdı Hatun Türbesi, Ankara'da bulunan bir anıt mezardır. "
            "Yapının banisi, inşa yılı ve mimari özellikleri için güvenilir "
            "bir kurum kaydına henüz ulaşılamamıştır; bu alanlar kaynak "
            "doğrulanmalı olarak işaretlenmiştir. Türbe, Ankara'nın tarihî "
            "mahalle dokusu içinde, geleneksel türbe mimarisinin kentteki "
            "örneklerinden biri olarak kayıtlıdır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Karyağdı Hatun Türbesi", 2026, "https://tr.wikipedia.org/wiki/Karya%C4%9Fd%C4%B1_Hatun_T%C3%BCrbesi"),
        ],
    },

    "kizilay-meydani": {
        "ozet": (
            "Ankara'nın merkezindeki kent meydanı; adını 1929'da meydana "
            "bakan Kızılay genel merkez binasından alır."
        ),
        "aciklama": (
            "Kızılay Meydanı ya da resmî adıyla 15 Temmuz Kızılay Millî İrade "
            "Meydanı, Ankara'nın merkezindeki kent meydanıdır. Doğudan Ziya "
            "Gökalp Caddesi, batıdan Gazi Mustafa Kemal Bulvarı, kuzey-güney "
            "ekseninde ise Atatürk Bulvarı'nın kesiştiği noktada yer alır. "
            "Meydanda hem metro hem Ankaray istasyonu bulunur; çevresinde çok "
            "sayıda büro, mağaza, kafe ve park vardır. Adını, 1929 yılında "
            "meydana bakan bir noktada Türk Kızılayı için inşa edilen genel "
            "merkez binasından almıştır. O bina yıkılmış ve yerine Kızılay AVM "
            "inşa edilmiş olsa da ad toplum tarafından benimsenmiş ve günlük "
            "hayatta kullanılmaya devam etmiştir. Meydanın adı 1960 Darbesi "
            "sonrasında bir süre Hürriyet Meydanı olarak değiştirilmiş, 15 "
            "Temmuz Darbe Girişimi sonrasında ise Ankara Büyükşehir Belediyesi "
            "kararıyla 15 Temmuz Kızılay Millî İrade Meydanı olmuştur; bu "
            "değişiklikle birlikte metro, Ankaray ve EGO otobüslerinin ana "
            "durak adları da değişmiştir. Meydan tarih boyunca millî ve resmî "
            "bayramların kutlandığı, kortejlerin ve yürüyüşlerin başladığı bir "
            "merkez olmuş; ulusal ve uluslararası boyuttaki siyasi eylemlerin, "
            "protestoların ve yürüyüşlerin de toplanma noktası olmuştur."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Kızılay Meydanı", 2026, "https://tr.wikipedia.org/wiki/K%C4%B1z%C4%B1lay_Meydan%C4%B1"),
        ],
    },
    "guvenpark": {
        "ozet": (
            "Kızılay Meydanı'nda, şehrin cumhuriyet tarihinin ilk parkı; "
            "Clemens Holzmeister'in park ve anıt projesiyle yapıldı."
        ),
        "aciklama": (
            "Güvenpark, Ankara'da Kızılay Meydanı'nda bulunan ve şehrin "
            "cumhuriyet tarihinin ilk parkı olarak kayıtlı parktır. Clemens "
            "Holzmeister tarafından meydana bir park ve anıt yapımı projesi "
            "sonucu yapılmış, içine Güvenpark Anıtı yerleştirilmiş ve park "
            "adını bu anıttan almıştır. Bugün parkta yetişkin ağaçlar, havuz, "
            "oturaklar ve çocuk parkı bulunur. Park, alanının bir bölümünü "
            "zaman içinde dolmuş, otobüs durakları ve metro çalışmaları "
            "sonucu kaybetmiştir. Kızılay Meydanı'nın hemen yanında olması "
            "sebebiyle meydanla birlikte kentin merkezindeki açık alan "
            "dokusunun parçasıdır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Güvenpark", 2026, "https://tr.wikipedia.org/wiki/G%C3%BCvenpark"),
        ],
    },
    "yuksel-caddesi": {
        "ozet": (
            "Çankaya'da cadde; yürüyüş, protesto ve siyasi olaylarla tanınır, "
            "Kızılay çıkışında İnsan Hakları Anıtı bulunur."
        ),
        "aciklama": (
            "Yüksel Caddesi, Ankara'nın Çankaya ilçesinde bulunan bir "
            "caddedir. Şehir merkezindeki önemli ulaşım, alışveriş ve "
            "sosyalleşme merkezlerinden biri olmasının yanı sıra tarihi "
            "boyunca ev sahipliği yaptığı yürüyüşler, protesto gösterileri ve "
            "siyasi olaylarla tanınır. Caddenin Kızılay Meydanı tarafındaki "
            "çıkışında, heykeltıraş Metin Yurdanur tarafından 1990 yılında "
            "yapılmış İnsan Hakları Anıtı bulunur. Cadde, 1929'da uygulamaya "
            "geçirilen Jansen Planı'na göre Karanfil ve Konur Sokak ile "
            "birlikte Kızılay Meydanı'nın artalanında bürokratlar ve "
            "milletvekilleri için iki-üç katlı konutların inşa edileceği bir "
            "yerleşim hattı olarak tasarlanmıştı; 1940'lı yılların ardından "
            "bölge hızla ticaretin hâkim olduğu ve konutların işyerlerine "
            "çevrildiği bir alana dönüştü. 1975'te kabul edilen Ankara "
            "Metropoliten Alan Nazım Planı çerçevesinde Sakarya Caddesi ile "
            "yakın çevresinin yayalaştırılması projesine dahil edilmiş, 1978'de "
            "tamamlanan etütlerin ardından caddenin Atatürk Bulvarı ile "
            "Mithatpaşa Caddesi arasındaki yaklaşık 450 metrelik bölümü "
            "trafiğe kapatılmıştır. Kasım 2016'da Nuriye Gülmen ve Semih "
            "Özakça, İnsan Hakları Anıtı önünde oturma eylemine başlamıştır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Yüksel Caddesi", 2026, "https://tr.wikipedia.org/wiki/Y%C3%BCksel_Caddesi"),
        ],
    },
    "adnan-otuken-il-halk-kutuphanesi": {
        "ozet": (
            "Kızılay'da Kumrular Sokak'ta halk kütüphanesi; 500 bini aşkın "
            "materyalle Ankara'nın en geniş koleksiyonuna ev sahipliği yapar."
        ),
        "aciklama": (
            "Adnan Ötüken İl Halk Kütüphanesi, Ankara'nın Çankaya ilçesinde "
            "bulunan bir halk kütüphanesidir. Kızılay semtindeki Kumrular "
            "Sokak'ta, tarihî Saraçoğlu Mahallesi projesinde sosyal tesis "
            "ihtiyacını karşılamak için inşa edilmiş binada hizmet verir. "
            "Ankara'daki halk kütüphaneleri arasında en çok ziyaret edilen "
            "kütüphane ve 500 bini aşkın materyalle en geniş koleksiyona ev "
            "sahipliği yapan kurumdur. Ankara'da bir halk kütüphanesi "
            "kurulması düşüncesi ilk kez Hâkimiyet-i Milliye'nin 30 Haziran "
            "1921 tarihli sayısında dile getirilmiş, uygun bina bulunamadığı "
            "için Maarif Bakanlığı binasının alt katı düzenlenmiş ve 25 "
            "Temmuz 1922'de fiilen hayata geçirilen Maarif Umumi Kütüphanesi "
            "ertesi gün açılarak Ankara'nın ilk kamu kütüphanesi olmuştur. "
            "Koleksiyonun büyümesiyle 1939'da Ulus'taki Kediseven Sokak "
            "üzerindeki bir binanın zemin ve bodrum katlarına taşınmış, 1943'te "
            "teknik aksaklıklar sebebiyle kapatılmış, 1948'de yeniden hizmete "
            "açılmıştır. 1947'de bakanlık binasında çıkan yangında orada "
            "bırakılan süreli yayın koleksiyonu yok olmuştur."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Adnan Ötüken İl Halk Kütüphanesi", 2026, "https://tr.wikipedia.org/wiki/Adnan_%C3%96t%C3%BCken_%C4%B0l_Halk_K%C3%BCt%C3%BCphanesi"),
        ],
    },
    "hitit-gunes-kursu-aniti": {
        "ozet": (
            "1978'de heykeltıraş Nusret Suman tarafından yapılan ve Sıhhiye "
            "Meydanı'na konulan anıt; Alacahöyük'teki Hatti eserinin kopyası."
        ),
        "aciklama": (
            "Hitit Güneş Kursu Anıtı, 1978 yılında heykeltıraş Nusret Suman "
            "tarafından yapılan ve Sıhhiye Meydanı'na konulan anıttır. "
            "Alacahöyük'teki kazılarda ele geçirilmiş bir Hatti eserinin "
            "kopyasıdır. 1973'te Belediye Başkanı Vedat Dalokay tarafından "
            "şehrin sembolü hâline getirilmiştir. Hatti krallarının "
            "mezarlarından çıkan Hitit Güneş Kursu örnekleri Anadolu "
            "Medeniyetleri Müzesi'nde görülebilir. Anıt, Anadolu Sigorta "
            "tarafından 1977 yılında Ankara halkına armağan edilmiştir. 2022 "
            "yılında Ankara Büyükşehir Belediyesi ve Anadolu Sigorta iş "
            "birliğiyle restore edilmiştir. Anıt, Kızılay'a yürüme mesafesinde, "
            "Sıhhiye Meydanı'nda yer aldığı için kentin merkezindeki anıt "
            "dokusunun parçasıdır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Hitit Güneş Kursu Anıtı", 2026, "https://tr.wikipedia.org/wiki/Hitit_G%C3%BCne%C5%9F_Kursu_An%C4%B1t%C4%B1"),
        ],
    },
    "kocatepe-camii": {
        "ozet": (
            "Kocatepe semtinde 1967'de inşaatına başlanan ve 1987'de "
            "tamamlanan cami; 88 metre yüksekliğinde dört minaresi var."
        ),
        "aciklama": (
            "Kocatepe Camii, Ankara'nın Kocatepe semtinde 1967'de inşaatına "
            "başlanan ve Türkiye Diyanet Vakfı tarafından 1987'de inşaatı "
            "tamamlanan camidir. Cami için açılan yarışmayı Mimar Vedat "
            "Dalokay'ın hazırladığı proje kazanmış ve temel bu projeye göre "
            "atılmış, ancak proje fazla modern bulunduğu için vazgeçilmiştir. "
            "Bunun yerine 1967'de Hüsrev Tayla ve Fatin Uluengin'in çizdiği "
            "projeye göre temel yeniden atılmıştır; bu proje Mimar Sinan "
            "tarzını taklit etmesi nedeniyle eleştirilmiştir. Dalokay'ın "
            "projesi bazı değişikliklerle Pakistan'daki Faysal Camii'nde "
            "uygulanmıştır. 1981'de caminin inşaatını ve mal varlığını Türkiye "
            "Diyanet Vakfı devralmış, inşaat hızlanmış ve cami 1987'de dönemin "
            "Başbakanı Turgut Özal tarafından ibadete açılmıştır. Cami 4500 "
            "metrekarelik bir alan üzerinde inşa edilmiştir; alt kısmında "
            "konferans salonu, kütüphane, otopark, ticarethane ve idari "
            "birimler bulunur. Ana mekânı dört fil ayağı üzerine oturan bir "
            "merkezi kubbe ile dört yarım kubbeden oluşur ve 88 metre "
            "yüksekliğinde dört minaresi vardır. Yazıları Hamit Aytaç ile "
            "Mahmut Öncü, konferans salonundaki yazıları Emin Barın yazmıştır; "
            "halı desenleri Afyonkarahisar Ulu Camii'ndeki desenler göz önüne "
            "alınarak hazırlanmıştır."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Kocatepe Camii", 2026, "https://tr.wikipedia.org/wiki/Kocatepe_Camii"),
        ],
    },
    "tunali-hilmi-caddesi": {
        "ozet": (
            "Kavaklıdere'de cadde; kimliği Kuğulu Park ile bütünleşmiştir, "
            "1964'e kadar adı Özdemir Caddesi'ydi."
        ),
        "aciklama": (
            "Tunalı Hilmi Caddesi, Ankara'nın Çankaya ilçesine bağlı "
            "Kavaklıdere semtinde bulunan bir caddedir. Caddenin kimliği "
            "başında bulunan Kuğulu Park ile bütünleşmiştir; iki yanında "
            "karşılıklı dükkânlar, kafe ve restoranlar ile markaların "
            "mağazaları ve pasajlar sıralanır, ayrıca birçok ülkenin elçilik "
            "binası bu cadde üzerindedir. 1964 yılına kadar adı Özdemir "
            "Caddesi idi; Tunalı Hilmi adını, Jön Türk ve Türkçülük "
            "hareketinin önde gelen isimlerinden, I., III. ve IV. dönem TBMM "
            "milletvekili Tunalı Hilmi Bey'den almıştır. Kuğulu Park'ın "
            "girişine 2006 yılında Tunalı Hilmi'nin heykeli dikilmiştir. "
            "Geçmişte trafiğe tamamen kapalı olan cadde günümüzde tek yönlü "
            "trafiğe açıktır ve park yeri sıkıntısı olan bir yoldur; yoğun "
            "olarak tiyatro ve sokak müziği etkinlikleri için kullanılır. "
            "Caddede düzeni sağlamak amacıyla esnaf tarafından 1996'da kurulan "
            "Kavaklıderem Derneği, Türkiye'nin ilk semt derneğidir. Ankara "
            "Üniversitesi öğretim üyelerinin kurduğu bir kooperatifin 1958'de "
            "yapımına başladığı Üniversite Apartmanı caddede inşa edilen ilk "
            "önemli sivil mimari yapılardandır; 1955'te kurulan Flamingo "
            "Pastanesi caddenin en eski işletmesi olarak 2014'e kadar faaliyet "
            "sürdürmüştür."
        ),
        "kaynaklar": [
            ("website", "Vikipedi (Türkçe)", "Tunalı Hilmi Caddesi", 2026, "https://tr.wikipedia.org/wiki/Tunal%C4%B1_Hilmi_Caddesi"),
        ],
    },
}
