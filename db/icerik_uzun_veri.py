"""Uzun anlatım metinleri — birinci yarı (15 nokta).

Her bölüm `(baslik, metin)` çiftidir. Bölümlerin birleşimi `aciklama`'yı
oluşturur; ayrı bir tam metin yazılmaz (tek kaynak metin kuralı).

Dil ve kapsam kuralları:
- Tarih, sayı ve ölçü uydurulmaz. Emin olunmayan ayrıntı yazılmaz.
- Anlatım geniş zaman; "bugün", "günümüzde" gibi zaman kipleri kullanılır.
- Dört bölüm, bölüm başına 70–90 kelime; toplam 300–360 kelime
  (120–180 saniye ses, dakikada 130–150 kelime).
"""

from __future__ import annotations

BOLUMLER: dict[str, list[tuple[str, str]]] = {
    "ahi-elvan-camii": [
        (
            "Mahallenin camisi",
            "Ahi Elvan Camii, Ankara'nın eski mahalle dokusunun içinde yer alan "
            "küçük ölçekli bir mahalle camisidir. Adını Ahilik geleneğine bağlı "
            "bir isimden alır. Anadolu kentlerinde camiler yalnız ibadet yeri "
            "değildi; mahallenin toplandığı, haberleştiği ve yardımlaştığı bir "
            "merkez işlevi de görürdü. Ahi Elvan Camii bu işlevin ölçeğini koruyan "
            "yapılardan biridir: avlusu küçük, kapısı sokağa doğrudan açılır, "
            "çevresindeki evlerle aynı hizada durur. Camiyi fark eden şey "
            "yüksekliği değil, sokağın akışı içindeki yeridir.",
        ),
        (
            "Yapı ve doku",
            "Cami, klasik Anadolu mahalle camisi düzenini izler: taş temel, tuğla "
            "ve taş karışımı duvarlar, ahşap çatı. Minaresi sade, gövdesi ince ve "
            "ölçülüdür; mahallenin siluetini bozmaz. İç mekân küçüktür, bu yüzden "
            "cemaatle dolar. Pencerelerin yerleşimi, içeri giren ışığı harimde "
            "toplayacak biçimdedir. Duvarlarda dönem dönem yapılan onarımların "
            "izleri görülür; taş örgüsündeki değişimler yapının yaşını ele verir. "
            "Çevresindeki sokaklar dar ve kıvrımlıdır; bu doku kalenin eteklerinde "
            "hâlâ okunabilir.",
        ),
        (
            "Mahalle hayatı",
            "Mahalle camileri, kentin en sessiz tarih kayıtlarıdır. Burada tutulan "
            "kayıtlar, yapılan bağışlar, onarımlar ve görevliler, çoğu zaman "
            "kentin büyük tarihine hiç girmez. Oysa bir mahallenin nasıl "
            "örgütlendiğini, hangi işlerin ortak yapıldığını, komşuluğun nasıl "
            "kurulduğunu bu küçük yapılar anlatır. Ahi Elvan Camii çevresindeki "
            "evlerle birlikte bu düzeni hâlâ taşır. Sokağa çıkan bir avlu kapısı, "
            "bir çeşme ya da bir duvar saati, caminin komşularıyla kurduğu "
            "ilişkinin izleridir.",
        ),
        (
            "Gezme notu",
            "Camiye gelirken kalabalık beklememek gerekir: yerin değeri ölçeğinde "
            "değil, sürekliliğindedir. Sokağın adını, kapının demirini ve avludaki "
            "ağacı fark etmek için yavaşlamak gerekir. İçeri girerken ibadet "
            "saatlerine saygı göstermek, sessiz kalmak ve fotoğraf çekerken "
            "cemaati rahatsız etmemek gerekir. Çevredeki restore edilmiş evlerle "
            "birlikte gezildiğinde, Ankara'nın eski mahalle hayatı daha anlaşılır "
            "olur. Kısa bir uğrama yeterli; asıl izlenim sokakta kalır.",
        ),
    ],
    "akkale": [
        (
            "İç hisar",
            "Akkale, Ankara Kalesi'nin en içteki savunma halkasıdır. Kentin en "
            "yüksek noktasında yer alır ve dış kale duvarlarından ayrı, kendi "
            "bedenleriyle çevrili bir alan oluşturur. Adını, surların ve kulelerin "
            "açık renkli taşlarından aldığı söylenir. İç hisar savunmanın son "
            "basamağıdır: dış kale düştüğünde bile burada direnilebilecek bir "
            "çekirdek olarak tasarlanmıştır. Bu yüzden bedenleri daha kalın, "
            "kuleleri daha sık, girişleri daha dardır. Alanın küçüklüğü, "
            "savunmanın ne kadar yoğun düşünüldüğünü gösterir.",
        ),
        (
            "Kuleler ve duvarlar",
            "İç hisar duvarları ve kule kalıntıları, kalenin Roma ve Bizans "
            "dönemlerindeki onarımlarını yansıtır. Duvarlarda farklı dönemlerin "
            "izleri yan yana durur: bir bölümde düzenli kesme taş, hemen yanında "
            "daha kaba bir örgü, aralarda devşirme bloklar. Kulelerin bir bölümü "
            "yarım daire, bir bölümü dikdörtgen planlıdır; bu fark onarımların "
            "hangi dönemde yapıldığına dair ipucu verir. Duvarların üstündeki "
            "yürüme yolları ve mazgallar, savunmanın nasıl işlediğini gösteren "
            "ölçüler olarak bugüne ulaşmıştır.",
        ),
        (
            "Mahalleye dönüşüm",
            "İç kaledeki yapıların bir bölümü Selçuklu ve Osmanlı döneminde sivil "
            "yerleşim için kullanılmıştır. Yani iç hisar, savunma işlevini "
            "yitirdikten sonra mahalleye dönüşmüştür; surların arasında evler, "
            "avlular ve sokaklar kurulmuştur. Bu dönüşüm, kalenin yalnız bir "
            "askerî yapı olmadığını gösterir. Surların içine sığan gündelik hayat, "
            "yapının ölçeğini değiştirmeden kullanılmasının en açık örneğidir. "
            "Bugün bu dönüşümün izleri, duvarlara yaslanan evlerde ve avlu "
            "kapılarında okunur.",
        ),
        (
            "Gezme notu",
            "Akkale'ye çıkan yol dardır ve eğimlidir; yürürken duvarların "
            "yüksekliği ile evlerin alçaklığı arasındaki fark hemen görülür. "
            "Basamaklar ve taş döşeme kaygan olabilir, bu yüzden sağlam ayakkabı "
            "gerekir. Burçlardan bakıldığında Ankara'nın eski dokusu ile yeni "
            "yapıları aynı kareye girer. Sur bedenlerine tırmanmak yerine "
            "belirlenmiş yolları izlemek gerekir; taşların üzerindeki aşınma "
            "korunması gereken bir izdir.",
        ),
    ],
    "altinkoy-acik-hava-muzesi": [
        (
            "Açık hava müzesi",
            "Altınköy Açık Hava Müzesi, Ankara'da kırsal yaşamı bütün bir yerleşim "
            "olarak gösteren bir müzedir. Tek tek eserlerin sergilendiği bir salon "
            "değil; evlerin, ahırların, fırınların, çeşmelerin ve tarlaların bir "
            "arada durduğu bir köy düzenidir. Bu düzen sayesinde ziyaretçi bir "
            "yapıyı değil, bir yaşam biçimini görür. Müze, kırsal mimarinin "
            "malzemesini ve ölçeğini koruyarak kurulmuştur; bu yüzden sokaklar "
            "gerçek bir köyün sokakları gibi dar ve eğimlidir.",
        ),
        (
            "Köyün parçaları",
            "Müzede Anadolu'nun farklı bölgelerinden getirilmiş ya da örnek "
            "alınarak kurulmuş evler bulunur. Evlerin bir bölümü kerpiç, bir bölümü "
            "ahşap ve taş karışımıdır. Avlularda tandır, ocak ve ambar gibi "
            "gündelik hayatın araçları yer alır. Hayvan barınakları, su kuyuları ve "
            "sokaklar yerleşimin işleyişini gösterir. Bu düzen, kırsal hayatın "
            "mevsimlere göre nasıl kurulduğunu anlatır: ekim, hasat, kışlık "
            "hazırlık. Bir avludan ötekine geçerken işlerin birbirine nasıl "
            "bağlandığı görülür.",
        ),
        (
            "Mimari ve malzeme",
            "Kırsal mimaride malzeme, çevreden gelir. Kerpiç topraktan, ahşap "
            "yakındaki ağaçlardan, taş ise çevredeki ocaklardan sağlanır. Bu yüzden "
            "her bölgenin evi kendi coğrafyasının rengini taşır. Çatıların eğimi, "
            "duvarların kalınlığı ve pencerelerin küçüklüğü iklime göre değişir. "
            "Müzede bu farkı yan yana görmek mümkündür. Bir evin kapısına, "
            "eşiğine ya da ocağına bakmak, orada yaşayan ailenin gündelik "
            "düzenine dair somut bir fikir verir.",
        ),
        (
            "Gezme notu",
            "Müze açık alanda gezilir; bu yüzden ayakkabı ve hava durumu "
            "önemlidir. Özellikle çocuklu geziler ve okul grupları için tercih "
            "edilen bir duraktır. Müze, kırsal yaşamı bir vitrin gibi değil, "
            "yürünebilir bir doku olarak sunar. Ziyaretin sonunda akılda kalan "
            "genellikle tek bir ayrıntı olur: bir ocağın isi, bir kapının kilit "
            "düzeneği, bir tandırın çevresindeki taşlar. Kırsal mimari, ölçeğiyle "
            "öğretir.",
        ),
    ],
    "anadolu-medeniyetleri": [
        (
            "Müzenin yeri",
            "Anadolu Medeniyetleri Müzesi, Ankara'nın Ulus semtinde, Atpazarı "
            "olarak bilinen yükseltide yer alır. Müze, iki tarihî yapının birlikte "
            "kullanılmasıyla kurulmuştur: bir bedesten ve ona bitişik bir han. Bu "
            "yapıların taş duvarları, sergilenen eserlerin ölçeğine uygun bir "
            "zemin oluşturur. Müze adını, Anadolu'da kurulmuş uygarlıkların "
            "bıraktığı arkeolojik mirastan alır. Koleksiyon, tarih öncesinden Roma "
            "dönemine uzanan geniş bir aralığı kapsar.",
        ),
        (
            "Koleksiyon",
            "Müzede Paleolitik dönemden başlayan, Neolitik, Kalkolitik, Tunç Çağı, "
            "Hitit, Frig, Urartu ve Roma dönemlerine uzanan eserler sergilenir. "
            "Öne çıkan buluntular arasında Çatalhöyük'e ait duvar resimleri, Hitit "
            "dönemi kabartmaları ve çivi yazılı tabletler sayılır. Eserler yalnız "
            "tipolojik bir sırayla değil, dönemin gündelik hayatını, inancını ve "
            "ticaretini gösterecek biçimde düzenlenmiştir. Bu yüzden salonları "
            "gezerken tek tek nesneler değil, birbirine bağlı bir anlatı okunur.",
        ),
        (
            "Yapının kendisi",
            "Müzeyi gezerken yapıların kendisini de izlemek gerekir: bedestenin "
            "kubbeleri, hanın avlusu ve taş duvarlar, sergilenen eserlerle aynı "
            "yaşta değildir ama aynı kentin tarihine aittir. Bedesten, ticaretin "
            "düzenlendiği bir yapı olarak kurulmuş; sonradan müzeye dönüşmüştür. "
            "Bu dönüşüm, bir kent yapısının yeni bir işlevle nasıl yaşatıldığını "
            "gösterir. Bu yüzden müze, hem koleksiyonu hem de kabıyla bir bütün "
            "olarak okunmalıdır.",
        ),
        (
            "Gezme notu",
            "Bugün müze, Ankara'nın en çok ziyaret edilen arkeoloji duraklarından "
            "biridir; sabah saatleri daha sakindir. Sergi kurgusu zaman zaman "
            "yenilenir, yeni eserler ve düzenlemeler eklenir. Salonları sırayla "
            "gezmek, kronolojik akışı kaçırmamak için önemlidir. Tek bir salonda "
            "uzun kalmak yerine bütünü görmek, dönemler arasındaki geçişleri fark "
            "etmeyi kolaylaştırır. Çıkışta avluda durup yapıya bakmak, müzeyi "
            "yerine oturtur.",
        ),
    ],
    "anadolu-medeniyetleri-muzesi": [
        (
            "Giriş",
            "Anadolu Medeniyetleri Müzesi, Ankara'nın Ulus semtindeki Atpazarı "
            "yükseltisinde kurulmuştur. Müze, bir bedesten ile ona bitişik bir "
            "hanın birlikte kullanılmasıyla oluşur. Bu yapıların taş duvarları ve "
            "kubbeleri, sergilenen eserlerin ölçeğine uygun bir çerçeve kurar. "
            "Koleksiyon, Anadolu'da kurulmuş uygarlıkların bıraktığı arkeolojik "
            "mirası bir araya getirir. Girişteki avlu, ziyaretçiyi doğrudan "
            "salonlara değil, önce yapının kendisine alıştırır.",
        ),
        (
            "Dönemler ve eserler",
            "Müzede Paleolitik dönemden Roma'ya uzanan geniş bir aralık "
            "sergilenir. Neolitik, Kalkolitik, Tunç Çağı, Hitit, Frig ve Urartu "
            "dönemlerine ait eserler kronolojik bir akış içinde verilir. "
            "Çatalhöyük duvar resimleri, Hitit kabartmaları ve çivi yazılı "
            "tabletler koleksiyonun bilinen parçalarıdır. Eserler yalnız "
            "sınıflandırılmaz; dönemin inancı, ticareti ve gündelik hayatı da "
            "anlatılır. Bu düzen, ziyaretçinin bir nesneden ötekine geçerken "
            "kopmamasını sağlar.",
        ),
        (
            "Yapı ve sergileme",
            "Bedestenin kubbeleri, hanın avlusu ve taş duvarlar koleksiyonun "
            "çerçevesini kurar. Sergileme, bu çerçevenin içine yerleştirilmiştir; "
            "vitrinler yapının kemerleriyle aynı ritmi izler. Bu uyum, eserlerin "
            "ölçeğini doğru okumayı kolaylaştırır. Yapının kendisi de bir kent "
            "yapısı olarak kurulmuş, sonradan müzeye dönüşmüştür. Bu yüzden "
            "salonlarda yalnız eserler değil, bir dönüşümün izleri de görülür.",
        ),
        (
            "Gezme notu",
            "Bugün müze, sergi kurgusu yenilenen ve yeni eserlerle genişleyen bir "
            "kurumdur. Ziyaretçi sayısı yüksektir; bu yüzden sabah saatleri daha "
            "sakindir. Salonları sırayla gezmek kronolojik akışı korur. Tek bir "
            "vitrinde uzun kalmak yerine bütünü görmek, dönemler arasındaki "
            "geçişleri fark etmeyi sağlar. Çıkışta avluda durup yapıya bakmak, "
            "müzeyi hem eserleriyle hem kabıyla yerine oturtur.",
        ),
    ],
    "ankara-kalesi": [
        (
            "Kaleye bakış",
            "Ankara Kalesi, kentin güneybatısındaki yükseltide kurulmuş iç kale ile "
            "onu çevreleyen dış kaleden oluşur. İç kale, yani iç hisar, en yüksek "
            "noktada yer alır ve kentin her yerinden görülen burçlarıyla tanınır. "
            "Dış kale ise aşağıya doğru genişleyen bir halka çizer; bu halkanın "
            "içinde eski mahalleler, sokaklar ve avlulu evler sıralanır. Kalenin "
            "bugünkü silueti tek bir dönemin eseri değildir; yüzyıllar boyunca "
            "onarılan, güçlendirilen ve yeniden kullanılan bir yapı topluluğudur. "
            "Bu yüzden kaleye bakmak, Ankara'nın katmanlarını üst üste okumak gibi "
            "bir iştir.",
        ),
        (
            "Katmanlar ve onarımlar",
            "Bugün görülen duvarların büyük bölümü Bizans dönemine dayanır. Ancak "
            "kaleyi yalnız Bizans yapısı saymak eksik olur: Selçuklu ve Osmanlı "
            "dönemlerinde surlar onarılmış, kuleler güçlendirilmiş, kapılar "
            "yenilenmiştir. İç kalede Roma, Bizans, Selçuklu ve Osmanlı katmanları "
            "yan yana okunabilir. Duvarlarda devşirme taşlar, yani başka yapılardan "
            "alınıp yeniden kullanılmış bloklar görülür; bu taşlar kalenin "
            "çevresindeki antik kentten beslendiğini gösterir. Kale, savunma işlevini "
            "yitirdikten sonra da boş kalmamış; içindeki mahalleler yüzyıllar boyunca "
            "yaşayan bir doku olarak varlığını sürdürmüştür.",
        ),
        (
            "Bugünkü kale",
            "Kale içindeki mahalleler 20. yüzyılın ikinci yarısında büyük ölçüde "
            "boşalmış, 1990'lardan itibaren kısmen restore edilmiştir. Bugün "
            "surların üzerinden Ankara ovası ve eski kent dokusu görülür. Kalenin "
            "içindeki sokaklarda restore edilmiş evler, küçük atölyeler ve kafeler "
            "vardır; burçlara çıkan patikalar gezilebilir durumdadır. Kaleyi "
            "gezerken iki şeyi birlikte düşünmek gerekir: savunma mimarisinin "
            "ölçeği ve bu ölçeğin içine sığmış gündelik hayat. Surların taşları "
            "kadar, avlularda kuruyan çamaşırlar da kalenin tarihine aittir.",
        ),
        (
            "Gezme notu",
            "Kaleye çıkan yollar dik ve taş döşemedir; sağlam ayakkabı gerekir. "
            "Gezinin en iyi zamanı, taşların renginin belirginleştiği sabah ve "
            "akşamüstü saatleridir. Burçlara çıkan patikalar dar olduğu için "
            "kalabalıkta dikkatli olmak gerekir. İç kalede su ve gölge azdır; "
            "yazın yanınıza su almak doğru olur. Kaleyi gezerken yalnız surlara "
            "değil, avlulara, kapı eşiklerine ve sokak adlarına da bakmak gerekir; "
            "kalenin tarihi bu ayrıntılarda sürer.",
        ),
    ],
    "ankara-palas": [
        (
            "Bir başkent yapısı",
            "Ankara Palas, Cumhuriyet'in ilk yıllarında başkentin ihtiyaç duyduğu "
            "bir yapı olarak düşünülmüştür: konukların ağırlandığı, toplantıların "
            "yapıldığı bir buluşma yeri. Yapı, dönemin mimarlık anlayışını ve "
            "tören dilini taşır. Cephesi simetrik, girişi vurgulu, salonları "
            "yüksektir. Ankara Palas yalnız bir bina değil, yeni başkentin kendini "
            "kurma biçiminin bir parçasıdır; bu yüzden mimarisi kadar kullanımıyla "
            "da tarihe geçmiştir.",
        ),
        (
            "Mimari ve tören",
            "Yapının cephesinde klasik düzenin izleri görülür: düşey pencereler, "
            "belirgin silmeler, girişte merdiven ve saçak düzeni. İç mekânda "
            "yüksek tavanlar, geniş salonlar ve tören için ayrılmış alanlar "
            "vardır. Bu ölçek, yapının yalnız konaklama değil, temsil işlevi de "
            "gördüğünü anlatır. Salonların yerleşimi, kalabalığın nasıl "
            "karşılanacağı ve nasıl ağırlanacağı düşünülerek kurulmuştur. Bugün "
            "bu düzen, dönemin protokol anlayışını okumayı sağlar.",
        ),
        (
            "Kent içindeki yeri",
            "Yapı, başkentin merkezindeki ana cadde üzerinde yer alır. Çevresindeki "
            "yapılarla birlikte, Cumhuriyet'in ilk yıllarında kurulan resmî "
            "aksın parçasıdır. Bu aks üzerinde bakanlıklar, meclis ve tören "
            "mekânları sıralanır; Ankara Palas bu dizinin konuk ağırlayan "
            "halkasıdır. Yapının cephesi caddeye dönüktür ve yaya akışıyla "
            "doğrudan ilişki kurar. Bu yüzden binayı yalnız içinden değil, "
            "caddeden bakarak da okumak gerekir.",
        ),
        (
            "Gezme notu",
            "Yapı, uzun bir restorasyon sürecinden geçtikten sonra müzeye "
            "dönüştürülmüş ve ziyarete açılmıştır. Müze olarak düzenlenen kapalı "
            "alanda salonlar, dönemin tefrişi ve koleksiyon birlikte sunulur. "
            "Ziyaretçi, bir otel odasından çok bir temsil mekânı gezer gibi "
            "dolaşır. Gezerken yapının kendi tarihini ve Cumhuriyet'in ilk "
            "yıllarındaki işlevini birlikte düşünmek gerekir. Çıkışta caddeye "
            "bakmak, binanın kent içindeki ağırlığını gösterir.",
        ),
    ],
    "ankara-resim-ve-heykel-muzesi": [
        (
            "Müzenin kuruluşu",
            "Ankara Resim ve Heykel Müzesi, Türk resim ve heykel sanatının "
            "kurumsal bir çatı altında toplandığı ilk müzelerden biridir. Müze, "
            "Namazgâh tepesinde, tarihî bir yapı topluluğu içinde yer alır. "
            "Koleksiyon, Osmanlı'nın son döneminden Cumhuriyet'e ve sonrasına "
            "uzanan bir çizgi izler. Müzenin kuruluşu, sanatın devlet eliyle "
            "desteklenmesi ve sergilenmesi fikrinin bir parçasıdır.",
        ),
        (
            "Koleksiyon",
            "Müzede resim, heykel ve seramik alanlarında eserler bulunur. "
            "Koleksiyonun omurgasını, Cumhuriyet'in ilk kuşak sanatçılarının "
            "yapıtları oluşturur. Eserler yalnız kronolojik değil, tematik olarak "
            "da düzenlenmiştir: portre, manzara, figür ve kompozisyon grupları bir "
            "arada görülebilir. Sergileme, sanatçıdan çok dönemin tartışmasını öne "
            "çıkarır. Bu düzen, izleyicinin tek tek yapıtlar arasında bağ "
            "kurmasını kolaylaştırır.",
        ),
        (
            "Salonlar",
            "Salonların yüksek tavanları ve geniş duvarları, büyük ölçekli "
            "yapıtların görülmesine imkân verir. Işık, resimlerin yüzeyini öne "
            "çıkaracak biçimde düzenlenmiştir. Heykeller için ayrılan alanlarda "
            "eserler boşlukta durur; bu yerleşim, hacmi her yönden görmeyi sağlar. "
            "Tarihî bina ile sergileme düzeni birbirini tamamlar. Bu yüzden "
            "salonları gezerken duvarların kendisine de bakmak gerekir.",
        ),
        (
            "Gezme notu",
            "Bugün müze, hem kalıcı koleksiyonu hem de dönemsel sergileriyle "
            "ziyaretçi kabul eder. Dönemsel sergiler için ayrı salonlar kullanılır; "
            "hangisinin açık olduğunu girişte sormak doğru olur. Koleksiyonu "
            "gezerken kronolojik sırayı izlemek, kuşaklar arasındaki değişimi "
            "görmeyi kolaylaştırır. Çıkışta akılda kalan genellikle tek bir tablo "
            "değil, bir kuşağın ortak dili olur.",
        ),
    ],
    "ankara-roma-tiyatrosu": [
        (
            "Tiyatronun yeri",
            "Ankara Roma Tiyatrosu, Ankara Kalesi'nin güney yamacında yer alır. "
            "Tiyatro, MS 2. yüzyılda inşa edilmiş bir Roma dönemi yapısıdır. "
            "Cavea, yani oturma basamakları ve sahne bölümünün kalıntıları kısmen "
            "görülebilir. Yapının yamaca yerleşmesi, Roma tiyatrolarının araziye "
            "göre kurulma geleneğine uygundur. Oturma basamaklarının eğimi, "
            "sahnenin görülmesini ve sesin dağılmasını sağlayacak biçimde "
            "hesaplanmıştır.",
        ),
        (
            "Kazılar ve buluntular",
            "Tiyatro alanında yürütülen kazılarda yapının kendi katmanlarının yanı "
            "sıra sonraki dönemlere ait izler de ortaya çıkmıştır. Osmanlı dönemine "
            "ait bir hamam kalıntısı bunların en bilinenidir; bu buluntu, alanın "
            "yüzyıllar boyunca kesintisiz kullanıldığını gösterir. Kazılar ve çevre "
            "düzenlemesi çalışmaları dönem dönem sürmüştür. Buluntular, tiyatronun "
            "yalnız bir gösteri yeri değil, kentin gündelik hayatının parçası "
            "olduğunu anlatır.",
        ),
        (
            "Arkeopark",
            "Alan, tiyatronun çevresiyle birlikte bir arkeopark olarak "
            "düzenlenmiştir. Bu düzenleme, kalıntıları yalıtmak yerine kentin "
            "içinde görünür kılmayı amaçlar. Yürüme yolları, kalıntıların "
            "üzerinden geçmeden alanı dolaşmayı sağlar. Basamaklar ile çevredeki "
            "yapılar arasındaki yükseklik farkı, tiyatronun ölçeğini anlamayı "
            "kolaylaştırır. Alan, kalenin hemen altında olması sayesinde "
            "Ankara'nın katmanlarını yan yana görmeyi sağlar.",
        ),
        (
            "Gezme notu",
            "Bugün tiyatro alanı gezilebilir durumdadır; kalıntılar açık alanda "
            "olduğu için hava koşulları geziyi etkiler. Basamaklar arasında "
            "yürürken ölçeği fark etmek gerekir: oturma düzeni, kalabalığın "
            "büyüklüğüne dair somut bir fikir verir. Taşların üzerine çıkmak "
            "yerine belirlenmiş yolları izlemek gerekir. Akşamüstü ışığında "
            "kalıntıların gölgeleri belirginleşir; gezmek için en elverişli "
            "saatler sabah ve akşamüstüdür.",
        ),
    ],
    "arslanhane-camii": [
        (
            "Ahi Şerafettin Camii",
            "Arslanhane Camii, Ahi Şerafettin Camii olarak da bilinir. Ankara'nın "
            "eski kent dokusu içinde, kalenin eteklerinde yer alır. Yapı, Selçuklu "
            "dönemi cami mimarisinin Anadolu'daki örneklerinden biridir. Adını, "
            "giriş çevresindeki aslan figürlerinden aldığı söylenir. Cami, Ahilik "
            "geleneğine bağlı bir isimle anılır; bu da yapının mahalle ve esnaf "
            "dünyasıyla ilişkisini gösterir.",
        ),
        (
            "Ahşap direkler ve tavan",
            "Yapının en dikkat çekici özelliği, iç mekândaki ahşap direkler ve bu "
            "direklerin taşıdığı ahşap tavandır. Bu düzen, Anadolu'nun ahşap "
            "destekli cami geleneğine bağlanır. Direkler oymalıdır; başlıklarda ve "
            "tavan kirişlerinde işçilik görülür. Taş duvarlarla ahşap iç mekânın "
            "birleşimi, yapıya kendine özgü bir sıcaklık verir. Mihrap ve minber "
            "çevresindeki ögeler de dönemin bezeme anlayışını yansıtır.",
        ),
        (
            "Dış cephe",
            "Dış cephede taş duvarlar, giriş düzeni ve aslan figürleri caminin "
            "kimliğini kurar. Giriş çevresindeki taş işçiliği, dönemin bezeme "
            "anlayışını dışarıya taşır. Duvarlarda onarımların izleri görülür; "
            "taş örgüsündeki değişimler yapının yaşını ele verir. Minaresi sade ve "
            "ölçülüdür. Cami, çevresindeki evlerle aynı hizada durur; bu yüzden "
            "sokaktan bakıldığında yapı birden belirmez, yavaşça fark edilir.",
        ),
        (
            "Gezme notu",
            "Bugün cami hem ibadete açık hem de ziyaret edilebilir bir yapıdır. "
            "İç mekâna girildiğinde ahşabın kokusu ve direklerin ölçeği hemen fark "
            "edilir. İbadet saatlerine saygı göstermek, sessiz kalmak ve cemaati "
            "rahatsız etmemek gerekir. Ankara'nın ahşap ve taş mimarisini bir arada "
            "görmek için en uygun duraklardan biridir. Çıkışta sokağa dönüp "
            "cepheye bakmak, yapının ölçeğini yerine oturtur.",
        ),
    ],
    "augustus-tapinagi": [
        (
            "Tapınağın kimliği",
            "Augustus Tapınağı, Ankara'nın Ulus semtinde, Hacı Bayram Camii'nin "
            "hemen yanında yer alır. Yapı, Roma imparatoru Augustus ile tanrıça "
            "Roma adına inşa edilmiştir. Ankara'nın Roma dönemindeki adı Ankyra "
            "olduğu için yapı kaynaklarda bu adla da anılır. Tapınak, kentin antik "
            "çekirdeğinin en önemli kalıntılarından biridir. Bugün ayakta kalan "
            "bölüm, yapının ana bedeninin bir parçasıdır.",
        ),
        (
            "Monumentum Ancyranum",
            "Tapınağın duvarında, imparator Augustus'un kendi faaliyetlerini "
            "anlattığı metnin bir kopyası yer alır. Bu metin, Latince Monumentum "
            "Ancyranum, yani Ankara Anıtı olarak bilinir. Metin, imparatorun "
            "yaptığı işleri birinci ağızdan anlatan ender kaynaklardandır. "
            "Ankara'daki nüsha, metnin en iyi korunmuş örneklerinden biri sayılır. "
            "Bu yüzden tapınak, mimarisi kadar yazılı mirasıyla da önemlidir.",
        ),
        (
            "İki dönem yan yana",
            "Kalıntıların hemen yanında Hacı Bayram Camii'nin bulunması, iki ayrı "
            "dönemin aynı avlu çevresinde yan yana durması demektir. Bu yakınlık, "
            "Ankara'nın katmanlı tarihini tek bir bakışta görmeyi sağlar. Tapınağın "
            "taşları ile caminin duvarları arasındaki mesafe birkaç adımdır. Bu "
            "yüzden alanı gezerken iki yapıyı birbirinden ayrı değil, aynı "
            "yerleşimin parçaları olarak düşünmek gerekir.",
        ),
        (
            "Gezme notu",
            "Bugün tapınak, açık alanda gezilebilir durumdadır. Duvarlardaki yazıt "
            "izlerini aramak gerekir; taşın üzerindeki harfler yapının en sessiz "
            "ama en uzun konuşan bölümüdür. Kalıntılara dokunmamak, taşların "
            "üzerine çıkmamak gerekir. Caminin avlusuyla birlikte gezildiğinde "
            "alan daha anlaşılır olur. Sabah ışığında yazıtların okunması daha "
            "kolaydır.",
        ),
    ],
    "aziz-klemens-kilisesi": [
        (
            "Kilisenin yeri",
            "Aziz Klemens Kilisesi, Ankara'nın Ulus semtinde, kalenin eteklerinde "
            "yer alır. Yapı, Hristiyanlığın erken dönemlerine bağlanan bir azize "
            "adına kurulmuştur. Kilise, Ankara'nın çok katmanlı dinî tarihinin "
            "parçasıdır: aynı bölgede Roma tapınakları, camiler ve kiliseler bir "
            "arada bulunur. Yapının bulunduğu sokak, bu katmanların en yoğun olduğu "
            "güzergâhlardan biridir.",
        ),
        (
            "Yapı ve kalıntılar",
            "Kilisenin bugün görülen bölümleri, farklı dönemlerdeki onarımları ve "
            "eklemeleri taşır. Duvarlarda taş örgü ve tuğla kullanımı bir aradadır. "
            "Yapının çevresinde yürütülen çalışmalarda daha eski katmanlara ait "
            "kalıntılar da ortaya çıkmıştır. Bu buluntular, alanın kiliseden önce "
            "de kullanıldığını gösterir. Yapı, ölçeğiyle çevresindeki sivil "
            "mimariyle uyum içindedir.",
        ),
        (
            "Dinî çeşitlilik",
            "Bölgenin dinî çeşitliliği, birkaç yüz metre içinde farklı inançların "
            "yapılarının yan yana durmasıyla okunur. Roma tapınağı, cami ve kilise "
            "aynı mahalle dokusunun içindedir. Bu yakınlık, kentin tarih boyunca "
            "kesintisiz yerleşim gördüğünü anlatır. Yapılar birbirinin yerini "
            "almış, ama alan terk edilmemiştir. Bu süreklilik, Ankara'nın en "
            "belirgin özelliklerinden biridir.",
        ),
        (
            "Gezme notu",
            "Bugün kilise, korunmuş bir kültür varlığı olarak ziyaret edilebilir. "
            "İç mekân sade, duvarlar yalındır; bu yalınlık yapının yaşını "
            "hissettirir. Çevresindeki sokaklarda restore edilmiş evler ve küçük "
            "atölyeler bulunur. Yapıya girerken sessiz olmak ve ibadet eden varsa "
            "rahatsız etmemek gerekir. Bölgeyi yürüyerek gezmek, katmanların "
            "yakınlığını fark etmeyi kolaylaştırır.",
        ),
    ],
    "birinci-tbmm": [
        (
            "Meclisin yeri",
            "I. TBMM Binası, Ankara'nın Ulus semtinde yer alır. Yapı, Kurtuluş "
            "Savaşı yıllarında meclisin toplandığı bina olarak tarihe geçmiştir. "
            "Bina, meclis için inşa edilmemiş; var olan bir yapının meclise "
            "dönüştürülmesiyle kullanılmıştır. Bu yüzden ölçeği anıtsal değil, "
            "işlevseldir. Salonların düzeni, meclisin çalışma biçimine göre "
            "uyarlanmıştır.",
        ),
        (
            "Salonlar ve çalışma",
            "Binanın içinde meclis salonu, çalışma odaları ve hizmet alanları "
            "bulunur. Salonun düzeni, milletvekillerinin bir arada çalışmasını "
            "sağlayacak biçimde kurulmuştur. Dönemin koşulları düşünüldüğünde "
            "mekânın sadeliği dikkat çeker: süsleme değil, işlev öne çıkar. Bina, "
            "savaş yıllarında alınan kararların fiziksel sahnesi olarak tarihe "
            "geçmiştir. Bugün salonlar, o günkü düzeni yansıtacak biçimde "
            "düzenlenmiştir.",
        ),
        (
            "Ölçek farkı",
            "Kararların alındığı yer, bugünkü meclis binalarından çok daha "
            "küçüktür. Bu ölçek farkı, dönemin koşullarını somut biçimde anlatır. "
            "Dar koridorlar, alçak tavanlar ve sade odalar, o günlerin "
            "olanaklarını gösterir. Bina, Ankara'nın başkent olma sürecinin en "
            "doğrudan tanığıdır. Mekânın küçüklüğü, alınan kararların ağırlığını "
            "daha da belirgin kılar.",
        ),
        (
            "Gezme notu",
            "Bugün yapı, Kurtuluş Savaşı Müzesi olarak ziyaret edilebilir. "
            "Salonlarda dönemin belgeleri, fotoğrafları ve eşyaları sergilenir. "
            "Müzeyi gezerken mekânın ölçeğine dikkat etmek gerekir. Sergilenen "
            "belgeleri okumak için zaman ayırmak doğru olur; salonların sırası "
            "olayların akışını izler. Çıkışta cepheye bakmak, binanın sade "
            "ölçeğini yerine oturtur.",
        ),
    ],
    "buyuk-tumulus": [
        (
            "Tümülüs nedir",
            "Büyük Tümülüs, Ankara'da bir tepe üzerine kurulmuş anıtsal mezar "
            "yapısıdır. Tümülüs, toprak yığma ile oluşturulan bir mezar tepesidir; "
            "Anadolu'da Frig ve Lidya dönemlerinde yaygın olarak görülür. Bu "
            "yapılar, gömü sahibinin toplumsal konumunu ve mezar mimarisinin "
            "ölçeğini gösterir. Büyük Tümülüs de aynı geleneğin bir örneğidir. "
            "Tepe, çevresindeki araziye göre belirgin biçimde yükselir.",
        ),
        (
            "Mezar odası ve buluntular",
            "Tümülüslerin merkezinde genellikle bir mezar odası bulunur. Odanın "
            "çevresi taş ya da ahşap bir düzenleme ile korunur; üzerine toprak "
            "yığılır. Mezar odalarında bulunan eşyalar, dönemin gömü geleneklerini "
            "ve ticaretini anlatır. Bu buluntular, yapının yalnız bir mezar değil, "
            "bir tören alanı olduğunu da gösterir. Tümülüsün çevresi, dönemin "
            "yerleşim dokusuyla birlikte değerlendirilir.",
        ),
        (
            "Yüksek nokta",
            "Tümülüslerin yüksek noktalara kurulması tesadüf değildir. Tepe, hem "
            "gömünün görünür olmasını hem de çevrenin denetlenmesini sağlar. "
            "Toprak yığmanın büyüklüğü, yapının ne kadar emek gerektirdiğini "
            "gösterir. Bu ölçek, gömü sahibinin konumunu ve topluluğun örgütlenme "
            "biçimini anlatır. Bugün tepeden bakıldığında arazinin genişliği, "
            "yer seçiminin nedenini açıklar.",
        ),
        (
            "Gezme notu",
            "Bugün tümülüs, açık alanda yer alan bir arkeolojik alandır. Tepeye "
            "çıktığınızda çevrenin genişlediğini görürsünüz; bu genişlik, "
            "tümülüslerin neden yüksek noktalara kurulduğunu anlatır. Alanda "
            "yürürken toprak yığmanın ölçeğini fark etmek gerekir. Toprağın "
            "üzerine çıkmamak, bitki örtüsüne basmamak gerekir. Ankara'nın yalnız "
            "Roma ve Bizans değil, daha eski dönemlerde de önemli bir merkez "
            "olduğunu gösterir.",
        ),
    ],
    "cengelhan": [
        (
            "Han yapısı",
            "Çengelhan, Ankara'nın eski ticaret merkezinde yer alan tarihî bir "
            "handır. Hanlar, kentlerin ticaret hayatını düzenleyen yapılardı: "
            "tüccarın konakladığı, malını sakladığı, alışveriş yaptığı yerlerdi. "
            "Çengelhan da bu düzenin parçası olarak kurulmuştur. Avlusu, odaları ve "
            "depolarıyla han mimarisinin bilinen özelliklerini taşır. Yapı, adını "
            "çengel motifinden ya da çevresindeki bir unsurdan aldığı söylenerek "
            "anılır.",
        ),
        (
            "Müzeye dönüşüm",
            "Yapı, restore edildikten sonra müzeye dönüştürülmüş ve ziyarete "
            "açılmıştır. Müze, sanayi ve ulaşım tarihine odaklanır: klasik "
            "otomobiller, buharlı makineler, oyuncaklar, iletişim araçları ve "
            "bilimsel aletler sergilenir. Ankara ve Atatürk'e ayrılmış bölüm de "
            "bulunur. Sergileme, hanın avlusu ve odaları içine yerleştirilmiştir; "
            "bu yüzden mekân ile koleksiyon iç içe geçer.",
        ),
        (
            "Avlu ve odalar",
            "Hanın avlusu, yapının merkezidir; odalar bu avluya bakar. Bu düzen, "
            "ticaretin nasıl işlediğini gösterir: mal avluda indirilir, odalarda "
            "saklanır, üst katta konaklanır. Taş kemerler ve revaklar avluyu "
            "çevreler. Müze olarak bu düzen korunmuş, sergileme avlunun çevresine "
            "yerleştirilmiştir. Avluda durup yukarı bakmak, hanın katmanlarını "
            "görmeyi kolaylaştırır.",
        ),
        (
            "Gezme notu",
            "Bugün müze, Ankara'nın ilk sanayi müzesi olarak bilinir. Hanın taş "
            "duvarları, avlusu ve kemerleri sergilenen makinelerle birlikte "
            "görülür; bu karşılaştırma mekânın ölçeğini anlamayı kolaylaştırır. "
            "Ziyaretçi, bir handa dolaşırken sanayi tarihini izler. Çıkışta avluya "
            "dönüp yapının kendisine bakmak gerekir: han, koleksiyonun hem kabı hem "
            "en büyük eseridir.",
        ),
    ],
}
