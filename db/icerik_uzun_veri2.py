"""Uzun anlatım metinleri — ikinci yarı (15 nokta).

Her bölüm `(baslik, metin)` çiftidir. Bölümlerin birleşimi `aciklama`'yı
oluşturur; ayrı bir tam metin yazılmaz (tek kaynak metin kuralı).

Dil ve kapsam kuralları:
- Tarih, sayı ve ölçü uydurulmaz. Emin olunmayan ayrıntı yazılmaz.
- Anlatım geniş zaman; "bugün", "günümüzde" gibi zaman kipleri kullanılır.
- Dört bölüm, bölüm başına 60–80 kelime; toplam 200–290 kelime
  (yaklaşık 120–180 saniye ses).
"""

from __future__ import annotations

BOLUMLER: dict[str, list[tuple[str, str]]] = {
    "cermodern": [
        (
            "Bir sergi mekânı",
            "CerModern, Ankara'da çağdaş sanat sergilerine ayrılmış bir mekândır. "
            "Adını, bulunduğu alandaki eski cer atölyelerinden alır. Yapı, sanayi "
            "yapısı olarak kurulmuş; sonradan sergi mekânına dönüştürülmüştür. Bu "
            "dönüşüm, geniş açıklıkların ve yüksek tavanların sergilemeye uygun "
            "olması sayesinde gerçekleşmiştir. Bugün mekân, çağdaş sanatın farklı "
            "disiplinlerini bir arada sunar.",
        ),
        (
            "Sanayi kabuğu",
            "Yapının sanayi geçmişi, mekânın ölçeğinde hâlâ okunur. Geniş "
            "açıklıklar, çelik taşıyıcılar ve yüksek tavanlar sergilemeye esneklik "
            "sağlar. Duvarların yalınlığı, eserlerin öne çıkmasına imkân verir. "
            "Mekânın kendi tarihini silmek yerine görünür kılmak, sergilemenin bir "
            "parçası olmuştur. Bu yüzden salonları gezerken yapının sanayi "
            "geçmişine ait izleri aramak gerekir.",
        ),
        (
            "Sergiler",
            "CerModern'de dönemsel sergiler düzenlenir; koleksiyon kalıcı değil, "
            "dönen bir program vardır. Sergilerde resim, heykel, fotoğraf, video ve "
            "yerleştirme gibi farklı biçimler bir arada görülebilir. Program "
            "genellikle güncel temalar etrafında kurulur. Bu yüzden her ziyarette "
            "farklı bir sergiyle karşılaşmak olağandır. Hangisinin açık olduğunu "
            "girişte sormak doğru olur.",
        ),
        (
            "Gezme notu",
            "Mekân, kentin merkezine yakın bir konumda yer alır ve toplu taşımayla "
            "ulaşılabilir. Sergilerin açık olduğu saatleri önceden kontrol etmek "
            "gerekir; sergiler arasında kurulum için ara verilebilir. Gezerken "
            "eserlerin yanındaki bilgi metinlerini okumak, serginin kurgusunu "
            "anlamayı kolaylaştırır. Çıkışta binanın cephesine bakmak, sanayi "
            "yapısının ölçeğini yerine oturtur.",
        ),
    ],
    "cukur-han": [
        (
            "Han ve çarşı",
            "Çukur Han, Ankara'nın eski ticaret merkezinde, kalenin eteklerinde yer "
            "alan tarihî bir handır. Hanlar, kentlerin ticaret hayatını düzenleyen "
            "yapılardı: tüccarın konakladığı, malını sakladığı, alışveriş yaptığı "
            "yerlerdi. Çukur Han da bu düzenin parçasıdır. Avlusu, odaları ve "
            "depolarıyla han mimarisinin bilinen özelliklerini taşır. Adını, "
            "bulunduğu çukur kotundan aldığı söylenir.",
        ),
        (
            "Avlu düzeni",
            "Hanın merkezinde avlu bulunur; odalar bu avluya bakar. Bu düzen, "
            "ticaretin nasıl işlediğini gösterir: mal avluda indirilir, odalarda "
            "saklanır, üst katta konaklanır. Taş kemerler ve revaklar avluyu "
            "çevreler. Yapının iki katlı düzeni, iş ile konaklamanın ayrıldığı "
            "bir düzenek kurar. Avluda durup yukarı bakmak, hanın katmanlarını "
            "görmeyi kolaylaştırır.",
        ),
        (
            "Restorasyon",
            "Yapı, uzun süre atıl kaldıktan sonra restore edilmiştir. "
            "Restorasyonda taş duvarlar, kemerler ve avlu düzeni korunmuş; yapı "
            "yeni bir işlevle kullanıma açılmıştır. Bu tür dönüşümler, hanların "
            "kent hayatındaki yerini değiştirir ama yapının ölçeğini korur. "
            "Duvarlardaki onarım izleri, yapının geçirdiği evreleri gösterir. "
            "Bugün han, çevresindeki diğer hanlarla birlikte bir doku oluşturur.",
        ),
        (
            "Gezme notu",
            "Çukur Han, Ankara'nın hanlar bölgesini yürüyerek gezmek için iyi bir "
            "duraktır. Avluya girip kemerlere ve odalara bakmak, han mimarisini "
            "anlamayı kolaylaştırır. Çevredeki diğer hanlarla birlikte gezildiğinde "
            "bölgenin ticaret dokusu daha anlaşılır olur. Yapının içinde ticari "
            "işletmeler varsa, ziyaret için uygun saatleri gözetmek gerekir. "
            "Merdivenler dik olabilir; dikkatli yürümek gerekir.",
        ),
    ],
    "cumhuriyet-muzesi": [
        (
            "II. TBMM Binası",
            "Cumhuriyet Müzesi, Ankara'nın Ulus semtinde, II. TBMM Binası olarak "
            "kullanılmış yapıda yer alır. Bina, meclisin ikinci döneminde toplandığı "
            "yer olarak tarihe geçmiştir. Yapı, birinci meclis binasının hemen "
            "yanındadır; iki bina birlikte meclis alanını oluşturur. Bu yakınlık, "
            "Cumhuriyet'in kuruluş yıllarındaki kurumlaşma sürecini mekânda "
            "görünür kılar.",
        ),
        (
            "Salonlar",
            "Binanın içinde meclis salonu, çalışma odaları ve hizmet alanları "
            "bulunur. Salonun düzeni, meclisin çalışma biçimine göre kurulmuştur. "
            "Duvarlarda dönemin bezeme anlayışını yansıtan ögeler görülür. "
            "Mekânın ölçeği, birinci binaya göre daha geniştir; bu fark, meclisin "
            "büyüyen işlevini gösterir. Bugün salonlar, o günkü düzeni yansıtacak "
            "biçimde düzenlenmiştir.",
        ),
        (
            "Müze düzeni",
            "Müzede dönemin belgeleri, fotoğrafları, eşyaları ve meclis çalışmasına "
            "ait nesneler sergilenir. Sergileme, salonların kendi düzenine "
            "yerleştirilmiştir; bu yüzden mekân ile koleksiyon iç içe geçer. "
            "Ziyaretçi, bir binayı gezerken aynı zamanda bir dönemi izler. "
            "Belgelerin okunması için zaman ayırmak, serginin akışını anlamayı "
            "kolaylaştırır.",
        ),
        (
            "Gezme notu",
            "Müze, Ulus'taki meclis alanının parçasıdır; birinci meclis binasıyla "
            "birlikte gezildiğinde süreç daha anlaşılır olur. Salonlarda fotoğraf "
            "çekme kurallarına uymak gerekir. Sergilenen belgeleri okumak için "
            "sabah saatleri daha sakindir. Çıkışta meydana bakmak, iki meclis "
            "binasının konumunu ve aralarındaki ilişkiyi gösterir. Mekânın "
            "sadeliği, dönemin koşullarını somut biçimde anlatır.",
        ),
    ],
    "erimtan-arkeoloji-ve-sanat-muzesi": [
        (
            "Özel müze",
            "Erimtan Arkeoloji ve Sanat Müzesi, Ankara Kalesi'nin hemen altında yer "
            "alan özel bir müzedir. Müze, arkeolojik eserlerle sanat yapıtlarını bir "
            "arada sunar. Koleksiyonun omurgasını Anadolu'da basılmış sikkeler "
            "oluşturur. Bu yüzden müze, para tarihi üzerinden Anadolu'nun kentlerini "
            "ve ticaretini anlatır. Ölçeği küçük, kurgusu yoğundur.",
        ),
        (
            "Sikkeler",
            "Sikkeler, bir kentin kendini nasıl tanıttığını gösteren en doğrudan "
            "belgelerdir. Üzerlerindeki figürler, tanrılar, bitkiler ve kent "
            "simgeleri dönemin dünyasını anlatır. Müzede sikkeler kronolojik ve "
            "bölgesel olarak düzenlenmiştir. Basım teknikleri ve malzeme farkları "
            "da sergilemenin parçasıdır. Bu düzen, tek tek paraların ötesinde bir "
            "ticaret ağını görünür kılar.",
        ),
        (
            "Sergileme",
            "Müze, arkeolojik eserlerle çağdaş sanat yapıtlarını yan yana getirir. "
            "Bu eşleştirme, eserlerin bugünle ilişkisini kurmayı amaçlar. Vitrinler "
            "ve ışık düzeni, küçük ölçekli nesnelerin görülmesine imkân verir. "
            "Mekânın küçüklüğü, ziyaretçiyi yavaşlamaya ve ayrıntıya bakmaya "
            "yönlendirir. Bu yüzden müze, kısa sürede gezilse de uzun süre akılda "
            "kalır.",
        ),
        (
            "Gezme notu",
            "Müze, kalenin eteklerinde olduğu için kaleyle birlikte gezilebilir. "
            "Açık olduğu saatleri önceden kontrol etmek gerekir. Sikkelerin "
            "üzerindeki figürleri görmek için vitrinlere yakından bakmak gerekir; "
            "flaş kullanmamak doğru olur. Sergi metinlerini okumak, koleksiyonun "
            "kurgusunu anlamayı kolaylaştırır. Çıkışta kaleye doğru yürümek, "
            "bölgenin katmanlarını bir arada görmeyi sağlar.",
        ),
    ],
    "etnografya-muzesi": [
        (
            "Müzenin yeri",
            "Ankara Etnografya Müzesi, Namazgâh tepesinde yer alır. Müze, Türk "
            "kültürünün gündelik hayatına odaklanır: giyim, dokuma, el sanatları, "
            "mutfak ve tören eşyaları sergilenir. Yapı, müze olarak inşa edilmiş "
            "ve bu işlev için tasarlanmıştır. Bu yüzden salonlar sergilemeye göre "
            "düzenlenmiştir. Müze, Ankara'nın kültür tarihi duraklarının en "
            "eskilerinden biridir.",
        ),
        (
            "Koleksiyon",
            "Koleksiyonda Anadolu'nun farklı bölgelerinden derlenmiş giysiler, "
            "halılar, kilimler, bakır eşyalar ve ahşap işleri bulunur. Eserler "
            "bölge bölge ve işlev işlev düzenlenmiştir. Bu düzen, bir nesnenin "
            "hangi iş için yapıldığını ve nasıl kullanıldığını gösterir. El "
            "sanatlarının teknikleri de sergilemenin parçasıdır. Bu yüzden "
            "salonlar, bir yaşam biçimini bütün olarak anlatır.",
        ),
        (
            "Atatürk'ün geçici kabri",
            "Müzenin bir bölümü, Atatürk'ün naaşının Anıtkabir'e nakline kadar "
            "kaldığı geçici kabre ayrılmıştır. Bu bölüm, yapının tarihinde ayrı bir "
            "yer tutar. Mekân, dönemin tören anlayışını ve mimari düzenini yansıtır. "
            "Ziyaretçiler bu bölümde genellikle daha uzun süre kalır. Bölüm, "
            "müzenin kültür tarihi anlatısına ayrı bir katman ekler.",
        ),
        (
            "Gezme notu",
            "Müze, Namazgâh tepesinde olduğu için çevredeki diğer müzelerle "
            "birlikte gezilebilir. Salonları sırayla gezmek, koleksiyonun "
            "kurgusunu korur. Dokuma ve giysi bölümlerinde ayrıntıyı görmek için "
            "yakından bakmak gerekir; vitrinlere dokunmamak gerekir. Sergi "
            "metinlerini okumak, nesnelerin işlevini anlamayı kolaylaştırır. "
            "Çıkışta tepeden kente bakmak, müzeyi yerine oturtur.",
        ),
    ],
    "gokcehuyuk": [
        (
            "Höyük nedir",
            "Gökçehüyük, Ankara'da yer alan bir höyüktür. Höyük, uzun süre "
            "yerleşim görmüş alanlarda katman katman biriken toprak tepesidir. Her "
            "katman, bir dönemin yapılarını ve gündelik hayatını saklar. Bu yüzden "
            "höyükler, arkeolojinin en verimli alanlarıdır. Gökçehüyük de bu "
            "birikimin okunabildiği alanlardan biridir.",
        ),
        (
            "Katmanlar",
            "Höyükteki katmanlar, yerleşimin kesintisiz sürdüğünü gösterir. "
            "Yapıların tabanları, ocak izleri, çanak çömlek parçaları ve taş "
            "aletler bu katmanlarda bulunur. Her katman bir öncekinin üzerine "
            "kurulmuştur; bu yüzden höyüğün kesiti bir zaman çizgisi gibi okunur. "
            "Kazılar bu kesiti adım adım açığa çıkarır. Buluntular, dönemin "
            "ekonomisini ve beslenme düzenini anlatır.",
        ),
        (
            "Ankara'nın derin tarihi",
            "Ankara'nın tarihi yalnız Roma ve Bizans ile başlamaz; höyükler bu "
            "derinliği gösterir. Kentin çevresindeki yerleşimler, çok daha eski "
            "dönemlere uzanır. Bu yüzden Ankara'yı gezerken yalnız ayakta kalan "
            "yapılara değil, toprağın altındaki birikime de bakmak gerekir. "
            "Höyükler, kentin görünmeyen katmanını oluşturur.",
        ),
        (
            "Gezme notu",
            "Höyük alanları genellikle açık arazide yer alır ve ziyarete kapalı "
            "olabilir. Kazı alanlarına izinsiz girmemek, buluntulara dokunmamak "
            "gerekir. Alanı görmek için önceden bilgi almak doğru olur. Höyüğün "
            "ölçeğini anlamak için çevresindeki araziye bakmak yeterlidir: tepe, "
            "birikimin görünür hâlidir. Ankara'nın derin tarihini anlatan en "
            "sessiz duraklardan biridir.",
        ),
    ],
    "haci-bayram-camii": [
        (
            "Cami ve türbe",
            "Hacı Bayram Camii, Ankara'nın Ulus semtinde, Augustus Tapınağı'nın "
            "hemen yanında yer alır. Cami, adını Hacı Bayram Veli'den alır. Yapı "
            "topluluğu cami, türbe ve çevresindeki hazireyi içerir. Cami, "
            "Ankara'nın dinî hayatında önemli bir merkez olmuştur. Bugün de hem "
            "ibadete hem ziyarete açıktır.",
        ),
        (
            "Mimari",
            "Cami, klasik Osmanlı mahalle camisi düzenini izler. Taş duvarlar, "
            "kurşun kaplı kubbe ve sade minare yapının ana ögeleridir. İç mekânda "
            "kalem işi bezemeler görülür; bu bezemeler dönem dönem yenilenmiştir. "
            "Mihrap ve minber çevresindeki işçilik dikkat çeker. Avlu, cami ile "
            "türbe arasındaki ilişkiyi kurar. Yapı, çevresindeki dokunun ölçeğine "
            "uygun biçimde yükselir.",
        ),
        (
            "İki dönem yan yana",
            "Caminin hemen yanında Augustus Tapınağı'nın kalıntıları bulunur. İki "
            "yapı arasındaki mesafe birkaç adımdır. Bu yakınlık, Ankara'nın "
            "katmanlı tarihini tek bir bakışta görmeyi sağlar. Tapınağın taşları "
            "ile caminin duvarları farklı dönemlerin diliyle konuşur ama aynı "
            "avlu çevresinde buluşur. Bu yüzden alanı bir bütün olarak gezmek "
            "gerekir.",
        ),
        (
            "Gezme notu",
            "Cami ibadete açıktır; namaz saatlerinde ziyaretçi akışı değişir. İçeri "
            "girerken sessiz olmak, cemaati rahatsız etmemek ve uygun giyinmek "
            "gerekir. Türbe ve hazire bölümünde fotoğraf çekme kurallarına uymak "
            "doğru olur. Tapınak kalıntılarıyla birlikte gezildiğinde alan daha "
            "anlaşılır olur. Çıkışta avluda durup iki yapıya birlikte bakmak, "
            "yakınlığın ölçeğini gösterir.",
        ),
    ],
    "hamamonu-tarihi-ankara-evleri": [
        (
            "Mahalle dokusu",
            "Hamamönü, Ankara'nın eski mahalle dokusunu koruyan sokaklarıyla "
            "bilinir. Bölgede restore edilmiş Ankara evleri, dar sokaklar ve "
            "avlulu bahçeler bir arada bulunur. Bu doku, kalenin eteklerinde "
            "yüzyıllar boyunca süren yerleşimin izlerini taşır. Evler, sokağa "
            "doğrudan açılan cepheleri ve çıkmalarıyla tanınır. Mahalle, bugün "
            "yürüyerek gezilebilir bir bütün oluşturur.",
        ),
        (
            "Ankara evi",
            "Ankara evi, taş temel, kerpiç veya tuğla duvar ve ahşap çatıyla "
            "kurulur. Cephede ahşap çıtalar ve pencerelerin düzeni belirgindir. "
            "Evlerin bir bölümü iki katlıdır; üst kat sokağa doğru çıkma yapar. "
            "Avlu, gündelik hayatın merkezidir: ocak, tandır ve kiler burada yer "
            "alır. Bu düzen, mahalle hayatının ölçeğini gösterir. Restorasyonlarda "
            "malzeme ve ölçek korunmuştur.",
        ),
        (
            "Restorasyon",
            "Bölgede yürütülen restorasyon çalışmaları, evlerin özgün düzenini "
            "koruyarak yeni işlevler kazandırmayı amaçlamıştır. Bazı evler kafe, "
            "atölye veya konukevi olarak kullanılır. Bu dönüşüm, dokunun "
            "yaşamasını sağlar ama mahallenin gündelik hayatını değiştirir. "
            "Duvarlardaki onarım izleri, yapının geçirdiği evreleri gösterir. "
            "Sokakların döşemesi ve aydınlatması da bu düzenin parçasıdır.",
        ),
        (
            "Gezme notu",
            "Hamamönü'yü yürüyerek gezmek en doğrusudur; sokaklar dar ve "
            "eğimlidir. Evlerin cephelerine ve çıkmalarına bakmak, mahalle "
            "mimarisini anlamayı kolaylaştırır. Restore edilmiş evlerin bir bölümü "
            "işletmedir; ziyaret için uygun saatleri gözetmek gerekir. Akşamüstü "
            "ışığında sokakların rengi değişir. Mahalleyi kaleyle birlikte "
            "gezmek, dokunun bütününü görmeyi sağlar.",
        ),
    ],
    "julianus-sutunu": [
        (
            "Sütunun kimliği",
            "Julianus Sütunu, Ankara'nın Ulus semtinde, Hacı Bayram Camii'nin "
            "yakınında yer alır. Sütun, Roma döneminde dikilmiştir. Kaynaklarda "
            "imparator Julianus ile ilişkilendirilir; bu yüzden bu adla anılır. "
            "Sütun, kentin antik çekirdeğinin kalıntılarından biridir. Bugün "
            "görülen bölüm, yapının özgün yüksekliğini yansıtmaz.",
        ),
        (
            "Yapı ve ölçek",
            "Sütun, yüksek bir kaide üzerinde yükselir; gövdesi tek parça taştandır. "
            "Yüzeyinde dönem dönem aşınmalar görülür. Özgün hâlinde sütunun "
            "üzerinde bir heykel ya da bir üst öge bulunduğu düşünülür. Bugün "
            "ayakta kalan bölüm, kentin antik dönemdeki ölçeğine dair fikir verir. "
            "Sütunun çevresi zamanla değişmiş, yapı kent dokusunun içinde "
            "kalmıştır.",
        ),
        (
            "Kent içinde",
            "Sütun, bugün bir meydanın kenarında, yaya akışının içinde durur. "
            "Çevresindeki yapılarla birlikte antik kentin izini taşır. Sütunun "
            "hemen yakınında Augustus Tapınağı ve Hacı Bayram Camii bulunur. Bu "
            "yakınlık, kentin katmanlarını tek bir yürüyüşte görmeyi sağlar. "
            "Sütun, kentin merkezinde ayakta kalmış ender antik ögelerden biridir.",
        ),
        (
            "Gezme notu",
            "Sütun açık alanda olduğu için her saat görülebilir. Çevresindeki "
            "meydan kalabalık olabilir; fotoğraf çekerken yaya akışını kapatmamak "
            "gerekir. Sütunun kaidesine ve gövdesine dokunmamak gerekir. Tapınak "
            "ve camiyle birlikte gezildiğinde alan daha anlaşılır olur. Sabah "
            "ışığında taşın dokusu daha belirgin görülür.",
        ),
    ],
    "kale-kapisi-ve-saat-kulesi": [
        (
            "Kaleye giriş",
            "Ankara Kalesi'ne çıkan yol üzerindeki kapı, kale mahallesinin girişini "
            "oluşturur. Kapı, dış kale duvarlarının bir boşluğunda yer alır ve "
            "yukarı doğru çıkan güzergâhın başlangıcıdır. Buradan içeri girildiğinde "
            "sokaklar daralır, evler sıklaşır, taş döşeme başlar. Kapı yalnız bir "
            "geçiş noktası değildir; kalenin gündelik hayatı ile kentin merkezi "
            "arasındaki eşiktir.",
        ),
        (
            "Saat kulesi",
            "Kapının yanındaki saat kulesi, 19. yüzyıl sonu ile 20. yüzyıl başı "
            "arasındaki kent düzenlemeleri döneminde inşa edilmiştir. Bu dönemde "
            "Osmanlı kentlerinde saat kuleleri yaygınlaşmış; kuleler hem zamanı "
            "gösteren hem de kentin merkezini işaretleyen yapılar olarak "
            "düşünülmüştür. Ankara'daki kule de bu düzenin parçasıdır. Gövdesi "
            "yüksek, saati dört yöne bakar biçimde yerleştirilmiştir.",
        ),
        (
            "Eşik olarak kapı",
            "Kapı, yüzyıllar boyunca aynı güzergâhın başlangıcı olmuştur. Buradan "
            "geçenler, kalenin içindeki mahallelere, atölyelere ve avlulara "
            "ulaşır. Kapının genişliği, bir insanın ve yük hayvanının geçebileceği "
            "ölçüde tutulmuştur. Duvarların yüksekliği ile kapının darlığı "
            "arasındaki oran, savunma düşüncesini gösterir. Bugün kapı, kaleye "
            "çıkan güzergâhın simgesi hâline gelmiştir.",
        ),
        (
            "Gezme notu",
            "Kapı ve kule, kaleye çıkan güzergâhın simgesidir. Bugün buradan "
            "geçenler, bir yanda sur bedenlerini, öte yanda kuleyi görür. Kule "
            "çevresindeki meydan, kaleye çıkanların toplandığı bir duraktır. "
            "Akşamüstü taşların rengi değişir; kapının gölgesi sokağın içine doğru "
            "uzar. Kaleyi gezerken bu eşiği ayrıca durup izlemek gerekir: çünkü "
            "kapı, kalenin hem sınırı hem de davetidir.",
        ),
    ],
    "karacabey-hamami": [
        (
            "Hamam yapısı",
            "Karacabey Hamamı, Ankara'nın eski kent dokusu içinde yer alan tarihî "
            "bir hamamdır. Hamamlar, Osmanlı kentlerinde gündelik hayatın merkezinde "
            "dururdu: yıkanma, temizlik ve sosyalleşme aynı yapıda gerçekleşirdi. "
            "Karacabey Hamamı da bu düzenin parçasıdır. Soyunmalık, ılıklık ve "
            "sıcaklık bölümleri hamam mimarisinin bilinen sıralamasını izler.",
        ),
        (
            "Mimari",
            "Hamamın ana ögeleri taş duvarlar, kubbeler ve kurnalardır. Sıcaklık "
            "bölümünün üzeri kubbeyle örtülüdür; kubbede ışık açıklıkları bulunur. "
            "İç mekânda mermer kurnalar ve yıkanma yerleri sıralanır. Kubbelerin "
            "üzerindeki ışık gözleri, buharın dışarı çıkmasını sağlar. Yapının "
            "duvarlarında onarımların izleri görülür. Bu düzen, hamamın hem "
            "işlevini hem de ölçeğini gösterir.",
        ),
        (
            "Kent içinde",
            "Hamam, çevresindeki mahalle dokusunun içinde yer alır. Yakınında "
            "cami, han ve çarşı bulunur; bu yakınlık, kentin gündelik hayatının "
            "nasıl örgütlendiğini gösterir. Hamamlar su ve ısıtma düzeni "
            "gerektirdiği için kentin belirli noktalarında kurulurdu. Yapı, bu "
            "düzenin izlerini taşır. Bugün çevresindeki sokaklar, hamamın "
            "ölçeğiyle uyum içindedir.",
        ),
        (
            "Gezme notu",
            "Hamamın bugünkü kullanımı ve ziyarete açık olup olmadığı dönem dönem "
            "değişebilir; önceden bilgi almak doğru olur. Dış cepheden bakmak, "
            "kubbelerin ve duvarların düzenini görmeyi sağlar. İç mekâna girilirse "
            "kaygan zemine dikkat etmek gerekir. Çevredeki sokaklarla birlikte "
            "gezmek, mahalle dokusunu anlamayı kolaylaştırır. Yapı, kentin "
            "görünmeyen gündelik tarihini taşır.",
        ),
    ],
    "kursunlu-camii": [
        (
            "Mahalle camisi",
            "Kurşunlu Camii, Ankara'nın eski kent dokusu içinde yer alan bir "
            "mahalle camisidir. Adını, kubbesinin kurşun kaplamasından aldığı "
            "söylenir. Yapı, çevresindeki sokakların ölçeğine uygun biçimde "
            "yükselir. Cami, mahallenin toplandığı ve gündelik hayatın düzenlendiği "
            "bir merkez işlevi görmüştür. Bugün de ibadete açıktır.",
        ),
        (
            "Mimari",
            "Cami, taş duvarlar, kubbe ve sade minareyle kurulmuştur. Kubbenin "
            "kurşun kaplaması yapıya adını verir. İç mekânda mihrap, minber ve "
            "vaaz kürsüsü yer alır. Pencerelerin düzeni, içeri giren ışığı harimde "
            "toplayacak biçimdedir. Duvarlarda dönem dönem yapılan onarımların "
            "izleri görülür. Yapı, ölçeğiyle çevresindeki evlerle uyum içindedir.",
        ),
        (
            "Çevre dokusu",
            "Cami, çevresindeki sokaklar, avlulu evler ve küçük işletmelerle "
            "birlikte bir doku oluşturur. Bu doku, kalenin eteklerinde yüzyıllar "
            "boyunca süren yerleşimin izlerini taşır. Mahalle camileri, kentin en "
            "sessiz tarih kayıtlarıdır. Burada tutulan kayıtlar, yapılan bağışlar "
            "ve onarımlar, kentin büyük tarihine pek girmez. Oysa mahallenin nasıl "
            "örgütlendiğini bu küçük yapılar anlatır.",
        ),
        (
            "Gezme notu",
            "Cami ibadete açıktır; namaz saatlerinde ziyaretçi akışı değişir. İçeri "
            "girerken sessiz olmak ve uygun giyinmek gerekir. Dış cepheyi ve "
            "kubbenin kaplamasını sokaktan görmek, yapının ölçeğini anlamayı "
            "kolaylaştırır. Çevredeki sokaklarla birlikte gezmek, mahalle dokusunu "
            "gösterir. Kısa bir uğrama yeterli; asıl izlenim sokakta kalır.",
        ),
    ],
    "pirinc-han": [
        (
            "Han yapısı",
            "Pirinç Han, Ankara'nın eski ticaret merkezinde yer alan tarihî bir "
            "handır. Hanlar, kentlerin ticaret hayatını düzenleyen yapılardı: "
            "tüccarın konakladığı, malını sakladığı, alışveriş yaptığı yerlerdi. "
            "Pirinç Han da bu düzenin parçasıdır. Avlusu, odaları ve depolarıyla "
            "han mimarisinin bilinen özelliklerini taşır. Adını, çevresindeki "
            "ticaretle ilişkili bir unsurdan aldığı söylenir.",
        ),
        (
            "Avlu düzeni",
            "Hanın merkezinde avlu bulunur; odalar bu avluya bakar. Bu düzen, "
            "ticaretin nasıl işlediğini gösterir: mal avluda indirilir, odalarda "
            "saklanır, üst katta konaklanır. Taş kemerler ve revaklar avluyu "
            "çevreler. İki katlı düzen, iş ile konaklamanın ayrıldığı bir düzenek "
            "kurar. Avluda durup yukarı bakmak, hanın katmanlarını görmeyi "
            "kolaylaştırır.",
        ),
        (
            "Bugünkü işlev",
            "Yapı, restore edildikten sonra yeni bir işlevle kullanıma açılmıştır. "
            "Avlu ve odalar korunmuş, ticari kullanım bu düzene yerleştirilmiştir. "
            "Bu dönüşüm, hanların kent hayatındaki yerini değiştirir ama yapının "
            "ölçeğini korur. Duvarlardaki onarım izleri, yapının geçirdiği "
            "evreleri gösterir. Bugün han, çevresindeki diğer hanlarla birlikte "
            "bir doku oluşturur.",
        ),
        (
            "Gezme notu",
            "Pirinç Han, Ankara'nın hanlar bölgesini yürüyerek gezmek için iyi bir "
            "duraktır. Avluya girip kemerlere ve odalara bakmak, han mimarisini "
            "anlamayı kolaylaştırır. Çevredeki diğer hanlarla birlikte gezildiğinde "
            "bölgenin ticaret dokusu daha anlaşılır olur. Yapının içinde ticari "
            "işletmeler varsa, ziyaret için uygun saatleri gözetmek gerekir. "
            "Merdivenler dik olabilir; dikkatli yürümek gerekir.",
        ),
    ],
    "ptt-pul-muzesi": [
        (
            "Müzenin kimliği",
            "PTT Pul Müzesi, Ankara'da posta ve pul tarihine ayrılmış bir müzedir. "
            "Müze, posta teşkilatının kurumsal tarihini ve pul koleksiyonunu bir "
            "arada sunar. Pullar, bir ülkenin kendini nasıl anlattığını gösteren "
            "küçük belgelerdir. Bu yüzden müze, yalnız filateliye değil, kültür "
            "tarihine de odaklanır. Koleksiyon kronolojik bir çizgi izler.",
        ),
        (
            "Pullar",
            "Müzede Osmanlı döneminden bugüne uzanan pul örnekleri sergilenir. "
            "Pulların üzerindeki figürler, dönemin simgelerini, yapılarını ve "
            "kişilerini taşır. Basım teknikleri ve renk kullanımı da sergilemenin "
            "parçasıdır. Pulların ölçeği küçük olduğu için vitrinlere yakından "
            "bakmak gerekir. Bu düzen, tek tek pulların ötesinde bir anlatı kurar.",
        ),
        (
            "Posta tarihi",
            "Müzede pul koleksiyonunun yanı sıra posta tarihine ait nesneler de "
            "bulunur: damgalar, zarflar, telgraf araçları ve posta kutuları. Bu "
            "nesneler, iletişimin nasıl kurulduğunu gösterir. Posta teşkilatı, "
            "kentler arasındaki bağı kuran kurumlardan biriydi. Bu yüzden müze, "
            "iletişim tarihini mekânda görünür kılar. Sergileme, nesnelerin "
            "işlevini öne çıkarır.",
        ),
        (
            "Gezme notu",
            "Müze, kentin merkezine yakın bir konumda yer alır. Açık olduğu "
            "saatleri önceden kontrol etmek gerekir. Pulların ayrıntısını görmek "
            "için vitrinlere yakından bakmak gerekir; flaş kullanmamak doğru olur. "
            "Sergi metinlerini okumak, koleksiyonun kurgusunu anlamayı "
            "kolaylaştırır. Çıkışta koleksiyonun bütününü hatırlamak, pulun küçük "
            "ölçeğine rağmen geniş bir tarih anlattığını gösterir.",
        ),
    ],
    "roma-hamami": [
        (
            "Hamam yapısı",
            "Ankara Roma Hamamı, Ankara'nın Ulus semtinde yer alan Roma dönemi "
            "hamam yapısıdır. Hamam, Roma kentlerinde gündelik hayatın merkezinde "
            "dururdu: yıkanma, spor ve sohbet aynı yapıda gerçekleşirdi. Ankara "
            "Hamamı da bu düzenin parçasıdır. Yapının kalıntıları, hamamın "
            "bölümlerini ve ölçeğini bugüne taşır.",
        ),
        (
            "Bölümler",
            "Roma hamamları belirli bir sıralamayla kurulur: soyunma, soğukluk, "
            "ılıklık ve sıcaklık bölümleri. Ankara Hamamı'nda bu bölümlerin "
            "kalıntıları okunabilir. Yapının altında ısıtma düzeni bulunur; "
            "hypocaust adı verilen bu düzen, zemini alttan ısıtırdı. Duvarlarda "
            "tuğla ve taş kullanımı bir aradadır. Bu düzen, hamamın hem işlevini "
            "hem de mühendislik ölçeğini gösterir.",
        ),
        (
            "Kent içinde",
            "Hamam, antik kentin merkezine yakın bir noktada yer alır. Çevresinde "
            "tiyatro, tapınak ve sütun gibi yapılar bulunur; bu yakınlık, antik "
            "kentin nasıl örgütlendiğini gösterir. Hamamlar su ve ısıtma düzeni "
            "gerektirdiği için kentin belirli noktalarında kurulurdu. Yapı, bu "
            "düzenin izlerini taşır. Bugün çevresindeki sokaklar, kalıntıların "
            "ölçeğiyle uyum içindedir.",
        ),
        (
            "Gezme notu",
            "Hamam kalıntıları açık alanda yer alır; hava koşulları geziyi etkiler. "
            "Taşların üzerine çıkmamak, kalıntılara dokunmamak gerekir. Bölümlerin "
            "sıralamasını bilerek gezmek, yapıyı anlamayı kolaylaştırır. Sabah ve "
            "akşamüstü ışığında kalıntıların gölgeleri belirginleşir. Çevredeki "
            "diğer antik yapılarla birlikte gezildiğinde, antik kentin ölçeği "
            "yerine oturur.",
        ),
    ],
}
