# DOĞAL DİL İŞLEME DERSİ DÖNEM PROJESİ — SONUÇ RAPORU

<!-- UNIVERSITE: Afyon Kocatepe Üniversitesi / Bilgisayar Mühendisliği Bölümü -->

**PROJE BAŞLIĞI: VETERİNERLİK ALANINDA AKADEMİK LİTERATÜR TARAMASI VE ANLAMSAL BİLGİ ERİŞİM SİSTEMİ**

## GENEL BİLGİLER

| | |
|---|---|
| PROJENİN KONUSU | Veteriner hekimlerin Türkçe ya da İngilizce yazdıkları sorularla açık erişimli İngilizce veteriner makalelerinde anlamsal arama yapabilmesi ve beş arama yönteminin Türkçe ve İngilizce sorularla karşılaştırılması |
| PROJE YÜRÜTÜCÜSÜNÜN ADI | Hüseyin YARAR (232923051) |
| DANIŞMANIN ADI | Dr. Öğretim Üyesi Özkan ASLAN |
| PROJE BAŞLANGIÇ VE BİTİŞ TARİHLERİ | 6 Ekim 2026 – 22 Aralık 2026 |

## 1. GİRİŞ

### 1.1. Proje konusu hakkında kısa bilgi

Bu projede **VetLit** adlı bir literatür arama sistemi geliştirildi. Veteriner hekim sisteme Türkçe ya da İngilizce bir soru yazar. Sistem, açık erişimli İngilizce veteriner makaleleri arasından soruyla en alakalı paragrafları bulur ve her paragrafı makalenin adı, yazarları, yılı, dergisi ve DOI bağlantısıyla birlikte gösterir. Örneğin "Kedilerde kronik böbrek hastalığında beslenmenin etkileri" diye soran bir hekim, bu konuyu inceleyen çalışmalardan ilgili paragrafları ve bu paragrafların kaynağını görür.

Sistem soruya kendisi cevap yazmaz; kaynağı gösterir ve yorumu hekime bırakır. Bu ilke projenin başında hazırlanan proje önerisinde belirlendi. Metin üreten yapay zekâ modelleri, kaynakta olmayan ama doğru gibi görünen bilgiler üretebilir (Ji vd., 2023); klinik bir kararda bu risk kabul edilemez.

Projenin bilimsel kısmı şu soruya cevap arar: **Türkçe bir soruyla İngilizce makalelerde arama yapmanın en iyi yolu hangisidir?** Bunun için beş farklı arama yöntemi aynı sorularla, hem Türkçe hem İngilizce olarak denendi ve başarıları ölçüldü. En önemli sonuç şudur: iki yaklaşımı birleştiren hibrit arama, Türkçe sorularda neredeyse İngilizce sorular kadar başarılı oldu.

Proje veterinerlikle sınırlı tutuldu. Altyapı alandan bağımsızdır; veri kaynağı değiştirilerek başka bilim alanlarına da uyarlanabilir.

### 1.2. Problem ve literatürdeki boşluk

Veteriner hekimlikte kanıta dayalı karar vermek giderek önem kazanıyor; ancak bilimsel yayın sayısı da hızla artıyor. Yayın sayısı yılda yaklaşık %4,1 büyüyor ve yaklaşık 17 yılda ikiye katlanıyor (Bornmann vd., 2021). 78 ülkeden 2.137 veteriner hekimle yapılan bir ankette, hekimlerin bilgiye çoğunlukla mesleki dergiler ve tartışma platformlarından ulaştığı, PubMed gibi bilimsel veri tabanlarını ise çok daha az kullandığı görüldü (Huntley vd., 2016). Bu veri tabanlarında arama yapmak, doğru anahtar kelimeyi bilmeyi gerektirir.

Türkiye'deki hekimler için ikinci bir engel dildir: veteriner literatürünün büyük bölümü İngilizcedir. Klasik anahtar kelime araması, Türkçe bir soruyu ("kedilerde kronik böbrek hastalığı") İngilizce bir makaleyle ("chronic kidney disease in cats") eşleştiremez, çünkü iki metinde ortak kelime yoktur. Bu probleme diller arası bilgi erişimi (cross-lingual information retrieval) denir ve iki temel çözüm yolu vardır:

1. **Soruyu çevirmek:** Soru makine çevirisiyle İngilizceye çevrilir, ardından normal bir İngilizce arama yapılır. Tıp alanında bu yaklaşımın başarılı olduğu gösterilmiştir (Saleh ve Pecina, 2020).
2. **Çok dilli anlam modelleri:** Soru ve metinler, anlamı dilden bağımsız olarak temsil eden sayı dizilerine (vektör ya da embedding) dönüştürülür. Aynı anlamdaki Türkçe ve İngilizce metinler birbirine yakın vektörler alır; böylece çeviri yapmadan arama yapılabilir (Nair vd., 2022; Chen vd., 2024).

Bu iki yaklaşımı Türkçe–İngilizce veteriner literatürü üzerinde karşılaştıran bir çalışmaya rastlanmadı. Veteriner hekimlikteki doğal dil işleme çalışmaları daha çok klinik kayıtların sınıflandırılmasına odaklanmıştır (Farrell vd., 2023). Bu proje, söz konusu boşluğa yönelik küçük ölçekli bir adımdır.

### 1.3. Araştırma soruları ve hipotezler

Proje üç soruya cevap arar:

- **AS1:** Türkçe soruyu İngilizceye çevirip anahtar kelimeyle aramak mı, yoksa çok dilli bir anlam modeliyle (bge-m3) çeviri yapmadan aramak mı daha başarılıdır?
- **AS2:** Bu iki yaklaşımı birleştirmek ve sonuçları daha ayrıntılı okuyan bir modelle yeniden sıralamak başarıyı artırır mı?
- **AS3:** Aynı soru Türkçe ve İngilizce sorulduğunda başarı farkı ("dil açığı") hangi yöntemde en küçüktür?

Bu sorular için iki hipotez (doğruluğu test edilecek önerme) kuruldu:

- **H1:** Çok dilli anlam modeli kullanan yöntemlerde Türkçe ve İngilizce sorular arasında istatistiksel olarak anlamlı bir başarı farkı yoktur. Başka bir deyişle, Türkçe soran hekim İngilizce soran kadar iyi sonuç alır.
- **H2:** Hibrit füzyon ile yeniden sıralamanın birlikte kullanıldığı yöntem, Türkçe sorularda diğer yöntemlerden anlamlı olarak daha başarılıdır.

"İstatistiksel olarak anlamlı" ifadesinin ne anlama geldiği Bölüm 2.4'te açıklanmıştır.

### 1.4. Amaç ve hedefler

Projenin amacı, veteriner hekimlerin sorularına açık erişimli literatürden kaynaklı paragraflarla yanıt veren bir arama sistemi geliştirmek ve beş arama yöntemini ölçerek karşılaştırmaktır. Ölçülebilir hedefler Tablo 1'de verilmiştir.

| Kod | Hedef | Ölçüt |
|---|---|---|
| Ö1 | Yeniden kullanımına izin verilen açık erişimli veteriner makalelerinden, paragraflara ayrılmış bir koleksiyon | ≥ 2.000 makale |
| Ö2 | Beş arama yönteminin aynı sistem içinde çalışması | 5 yöntem × 2 dil |
| Ö3 | İki test soru seti; klinik soruların etiketlerinin bir veteriner hekim tarafından kontrolü | ≥ 25 klinik + ≥ 50 makale bulma sorusu |
| Ö4 | Türkçe sorularda en iyi yöntemin başarısı | MRR@10 ≥ 0,70 (makale bulma testi) |
| Ö5 | Hızlı çalışan bir arama arayüzü | Soru başına < 3 sn yanıt |

*Tablo 1. Projenin ölçülebilir hedefleri. Test setleri ve MRR@10 ölçütü Bölüm 2.4'te açıklanmıştır.*

### 1.5. VetLit nasıl çalışır?

Sistem dört katmandan oluşur (Şekil 1):

1. **Veri:** Açık erişimli veteriner makaleleri indirilir ve paragraflara ayrılır (Bölüm 2.2).
2. **İndeks:** Paragraflar hızlı aranabilmeleri için iki biçimde saklanır: bir anahtar kelime indeksi (BM25) ve her paragrafın anlam vektörünü içeren bir vektör indeksi (FAISS). Bu hazırlık yalnızca bir kez yapılır.
3. **Arama:** Beş arama yöntemi bu iki indeksi kullanır (Bölüm 2.3).
4. **Arayüz:** Kullanıcı soruyu web tabanlı bir arayüze (Streamlit) yazar ve sonuçları kaynak bilgileriyle görür.

Türkçe bir sorunun sistemdeki yolu şöyledir: Soru önce makine çevirisiyle İngilizceye çevrilir ve anahtar kelime indeksinde aranır. Aynı soru, çeviri yapılmadan çok dilli modelle bir vektöre dönüştürülür ve anlamca en yakın paragraflar bulunur. İki sonuç listesi birleştirilir ve en üstteki paragraflar ekranda gösterilir. İngilizce sorularda bunlara bir yeniden sıralama adımı eklenir. Sistem sorunun dilini kendisi algılar ve o dilde en iyi sonucu veren yöntemi seçer (Bölüm 3.1).

Arayüzde her sonuç bir kart olarak gösterilir. Kartta şunlar bulunur:

- makalenin künyesi, DOI ve Europe PMC bağlantıları,
- paragrafın soruya en yakın cümlesi (vurgulu),
- kanıt düzeyi (sistematik derleme, randomize kontrollü çalışma, vaka sunumu vb.), hayvan türü ve makale bölümü etiketleri,
- istenirse paragrafın Türkçe makine çevirisi (her zaman İngilizce asıl metnin yanında ve "makine çevirisi" notuyla).

Geri çekilmiş yayınlar işaretlenir. Sonuçların hiçbiri soruya yeterince yakın görünmüyorsa arayüz "doğrudan cevap bulunamamış olabilir" uyarısı verir. Ayrıca beş yöntemin sonuçlarını yan yana gösteren bir karşılaştırma ekranı vardır (Şekil 3–5). Bu özellikler yalnızca gösterimi etkiler; arama sonuçlarını ve ölçümleri değiştirmez.

{{SEKIL_1: Sistem mimarisi}}

*Şekil 1. VetLit sistem mimarisi. Gri oklar bir kez yapılan hazırlığı (makalelerin indirilmesi, paragraflara ayrılması, indekslerin kurulması), mavi oklar her soruda izlenen yolu gösterir. Kutulardaki kodlar, ilgili yöntemin sonucunun hangi adımdan alındığını belirtir (yöntem kodları için Tablo 5).*

## 2. RAPOR DÖNEMLERİNDE YAPILAN ÇALIŞMALAR

### 2.1. Çalışma takvimi

Proje bireysel bir ders projesi olarak yürütüldü. Çalışma takvimi Tablo 2'de özetlenmiştir; uygulama aşamasının tarihleri proje dosyalarının kayıtlarından alınmıştır.

| Tarih (2026) | Yapılan çalışma | Çıktı |
|---|---|---|
| 6 Ekim | Proje önerisinin hazırlanması | Proje önerisi |
| Kasım | Hazırlık ve planlama: konu, yöntem ve veri kaynağı araştırması, test tasarımı | Proje planı |
| 14 Aralık | Veri toplama ve paragraflara ayırma | 3.000 makale, 107.472 paragraf |
| 14–16 Aralık | İndeksler ve beş arama yöntemi | Arama modülü |
| 14–16 Aralık | Test soruları, etiketleme ve ölçüm | 90 soru, 1.247 etiketli çift |
| 14–22 Aralık | Arayüz | Streamlit arayüzü |
| 14–22 Aralık | Rapor ve GitHub deposu | Bu rapor |

*Tablo 2. Çalışma takvimi.*

Çalışmalarda üretken yapay zekâ araçlarının hangi işlerde kullanıldığı Bölüm 2.6'da açıklanmıştır.

### 2.2. Veri: makaleler nereden alındı, nasıl işlendi, nerede saklanıyor?

**Kaynak.** Makaleler, Avrupa'nın açık erişimli biyomedikal yayın arşivi Europe PMC'den (Rosonovski vd., 2024) alındı. Veri kaynağı olarak iki dergi seçildi: *Frontiers in Veterinary Science* ve *BMC Veterinary Research*. Bu iki dergi tamamen açık erişimlidir, veteriner hekimliğin hemen her alanında yayın yapar ve makalelerini yapılandırılmış XML biçiminde (JATS XML) sunar. Bu biçimde makalenin başlığı, bölümleri ve paragrafları ayrılmış olarak gelir. Böylece PDF dosyalarından metin çıkarırken karşılaşılan sorunlarla (iki sütunlu sayfa düzeni, sayfa başlıkları, metne karışan kaynakça) uğraşmak gerekmedi.

**Seçim.** Europe PMC'nin resmi programlama arayüzünde (REST API) şu sorgu çalıştırıldı: `(ISSN:2297-1769 OR ISSN:1746-6148) AND OPEN_ACCESS:Y AND HAS_FT:Y AND (LICENSE:"cc by" OR LICENSE:"cc0")`. Sorgu, iki derginin tam metni erişilebilir ve yeniden kullanımına izin veren lisanslı (CC BY ya da CC0) makalelerini getirir. Bu koşullara uyan 19.274 makaleden (Aralık 2026 itibarıyla) güncel çalışmaları temsil etmek için en yeni 200 makale, alanın temel çalışmalarını kapsamak için en çok atıf alan 2.800 makale seçildi (toplam 3.000). Geri çekme notları, düzeltmeler ve editör yazıları elendi. 2.000–3.000 makalelik hedef, koleksiyonun bir dizüstü bilgisayarda işlenebilmesi için planlama aşamasında belirlenmişti.

**Künye bilgileri ve lisans.** Her makalenin künye bilgileri (başlığı, yazarları, yayın yılı, dergisi, DOI numarası ve lisansı) XML dosyasının başındaki bölümden okundu. Bu bilgiler, makaleden çıkarılan her paragrafla birlikte saklandı. Teknik dilde bu tür bilgilere *metadata* (üst veri) denir. Böylece arayüzde gösterilen her paragrafın hangi makaleden geldiği ve hangi lisansla kullanıldığı izlenebilir. Telif hakkıyla korunan ders kitapları ve MSD Veterinary Manual gibi kaynaklar veri olarak kullanılmadı; yalnızca test soruları hazırlanırken başvuru kaynağı oldu.

**İndirme.** Tam metinler önce NCBI PMC'nin Amazon Web Services (AWS) üzerindeki resmi açık veri kopyasından indirildi; burada bulunamayan makaleler Europe PMC'nin tam metin servisinden alındı. Ön denemede Europe PMC servisi makale başına yaklaşık 20 saniye, AWS kopyası ise yaklaşık 2 saniye sürdü. 3.000 makalenin tamamı eksiksiz indirildi.

**Paragraflara ayırma.** Her XML dosyasından özet ve ana metindeki paragraflar, ait oldukları bölüm başlığıyla (Giriş, Yöntem, Bulgular, Tartışma vb.) birlikte ayrı kayıtlar olarak çıkarıldı. Kaynakça, teşekkür, finansman, çıkar çatışması ve yazar katkıları gibi bölümler ile tablolar, şekiller ve formüller atıldı; metindeki atıf numaraları temizlendi. 40 kelimeden kısa paragraflar aynı bölümdeki bir sonraki paragrafla birleştirildi. 300 kelimeden uzun paragraflar cümle sınırından bölündü, çünkü anlam modeli bu projede hız ve bellek nedeniyle bir seferde en fazla 512 token (kelime parçası) okuyacak şekilde ayarlandı. Sonuçta 3.000 makaleden **107.472 paragraf** elde edildi; bir paragraf ortalama 133 kelimedir (Tablo 3).

| Makale bölümü | Paragraf sayısı | Hayvan türü | Makale sayısı |
|---|---|---|---|
| Yöntem | 24.987 | Sığır | 681 |
| Tartışma | 22.558 | Köpek | 638 |
| Bulgular | 21.366 | Domuz | 567 |
| Diğer | 16.186 | Kanatlı | 485 |
| Giriş | 14.279 | Egzotik / yaban | 346 |
| Özet | 4.113 | Koyun / keçi | 291 |
| Sonuç | 3.415 | Kedi | 228 |
| Vaka sunumu | 568 | At | 186 |
| | | Balık | 80 |
| | | Etiketsiz | 336 |

*Tablo 3. Paragrafların makale bölümlerine, makalelerin hayvan türlerine göre dağılımı. Tür etiketi başlık, özet, anahtar kelime ve MeSH konu terimlerinden kurallarla çıkarıldı; bir makale birden fazla tür taşıyabilir.*

**Veriler nerede saklanıyor?** Bütün veriler, sistemin çalıştığı bilgisayarda proje klasörünün içinde tutulur (Tablo 4). Bu dosyalar boyut ve lisans nedeniyle GitHub deposuna konmadı; depodaki betiklerle aynı kaynaklardan yeniden üretilebilir (Bölüm 4).

| Ne saklanıyor? | Klasör / dosya | Boyut |
|---|---|---|
| İndirilen makaleler (her makale bir XML dosyası) | `data/raw/xml/` (3.000 dosya) | 393 MB |
| Paragraf kayıtları (her satırda bir paragraf ve künye bilgileri) | `data/processed/paragraphs.jsonl` (107.472 satır) | 159 MB |
| Arama indeksleri (anahtar kelime indeksi ve vektör indeksi) | `indexes/` | 0,95 GB |
| Yapay sinir ağı modelleri (anlam modeli, yeniden sıralama modeli, iki çeviri modeli ve ekran kartı için küçültülmüş kopyaları) | `models/` | 7,7 GB |

*Tablo 4. Verilerin ve modellerin bilgisayarda saklandığı yerler ve boyutları.*

**Boyutlar neden bu kadar farklı?** Metin çok az yer kaplar. 3.000 makale yaklaşık 14,3 milyon kelime içerir; bu, 300 sayfalık yaklaşık 140 kitaba denk gelir. Bu metin düz yazı olarak yaklaşık 94 MB tutar. XML dosyalarında başlık, bölüm ve biçim etiketleri de bulunduğu için toplam boyut 393 MB'a çıkar. Modeller ise metin değil, eğitim sırasında öğrenilmiş çok sayıda sayıdan (parametre) oluşur. Örneğin anlam modeli bge-m3 yaklaşık 568 milyon parametre içerir ve tek başına 2,3 GB yer kaplar. Bu yüzden modellerin toplam boyutu, makale koleksiyonunun boyutundan çok daha büyüktür. Vektör indeksi de her paragraf için 1.024 sayı sakladığından (107.472 × 1.024 sayı) yaklaşık 440 MB tutar.

### 2.3. Arama yöntemleri ve seçilme nedenleri

Bölüm 1.2'de anlatılan iki yaklaşım (soruyu çevirmek ve çok dilli anlam modeli), bunların birleşimleri ve bir başlangıç yöntemi için toplam beş yöntem kuruldu. Her paragraf, bağlam sağlaması için makalenin başlığıyla birlikte indekslendi. Her yöntemin nasıl çalıştığı ve neden seçildiği Tablo 5'te özetlenmiştir; tablodaki adlar raporun geri kalanında ve arayüzde de kullanılır.

**Neden yerel ve açık kaynaklı modeller?** Proje önerisindeki ilke gereği sistem cevap üretmez; bu yüzden metin üreten büyük dil modelleri (sohbet modelleri) sisteme dahil edilmedi. Sistemde kullanılan dört modelin tamamı açık kaynaklıdır ve proje yürütücüsünün dizüstü bilgisayarında (NVIDIA RTX 3050, 4 GB ekran belleği) çalışır. Böylece ücretli bir servise gerek kalmaz, sorular bilgisayarın dışına çıkmaz ve sonuçlar başkaları tarafından tekrarlanabilir. Modeller ekran kartının belleğine sığması için yarım duyarlıkla (fp16) çalıştırıldı.

**Arayüzdeki çeviri.** Sonuç paragraflarının Türkçe çevirisi için daha büyük ve daha kaliteli bir model (opus-mt-tc-big-en-tr) kullanıldı. Bu çeviri yalnızca ekranda gösterim içindir; aramayı ve ölçümleri etkilemez.

| Yöntem (kod) | Nasıl çalışır? | Neden seçildi? |
|---|---|---|
| BM25 (çevirisiz) `bm25` | Sorudaki kelimeleri paragraflarda arar; nadir kelimelerin eşleşmesine daha yüksek puan verir (Robertson ve Zaragoza, 2009). Soru olduğu gibi aranır. | Elasticsearch gibi yaygın arama motorlarının varsayılan sıralama yöntemidir; hızlıdır ve eğitim gerektirmez. Karşılaştırmanın başlangıç noktasıdır: Türkçe soruda çeviri yapılmazsa ne olduğunu gösterir. |
| Çeviri + BM25 `bm25_mt` | Türkçe soru opus-mt-tr-en modeliyle İngilizceye çevrilir (Tiedemann ve Thottingal, 2020), ardından BM25 ile aranır. | Diller arası aramada en yaygın yaklaşımdır (Saleh ve Pecina, 2020). Çeviri modeli açık kaynaklıdır, küçüktür (~300 MB) ve bilgisayarda internetsiz çalışır: soru başka bir sunucuya gönderilmez, ücret ya da kullanım sınırı yoktur. |
| Çok dilli embedding `dense` | Soru ve paragraflar bge-m3 modeliyle 1.024 sayıdan oluşan anlam vektörlerine dönüştürülür; soruya anlamca en yakın paragraflar FAISS kütüphanesiyle bulunur (Johnson vd., 2021). Çeviri gerekmez. | bge-m3 100'den fazla dili destekler ve Türkçe ile İngilizce metni aynı anlam uzayına yerleştirir; diller arası arama testlerinde güçlü sonuçlar bildirilmiştir (Chen vd., 2024). Açık lisanslıdır ve 4 GB belleği olan bir ekran kartında çalışabilir. |
| Hibrit füzyon `hybrid` | Çeviri + BM25 ile çok dilli embedding'in sonuç listeleri birleştirilir. Her paragrafın puanı iki listedeki sırasından hesaplanır: puan = Σ 1 / (60 + sıra). | İki yöntem farklı türde hatalar yapar; birinin kaçırdığını diğeri bulabilir. Sıraya dayalı birleştirme, iki yöntemin farklı ölçekteki puanlarını ayarlamayı gerektirmez ve tek yöntemlerden daha iyi sonuç verdiği gösterilmiştir (Cormack vd., 2009). |
| Hibrit + yeniden sıralama `hybrid_rr` | Hibrit listenin ilk 50 adayı, soruyu ve paragrafı birlikte okuyan bge-reranker-v2-m3 modeliyle yeniden puanlanır. | Daha isabetlidir ama yavaştır; bu yüzden 107.472 paragrafın hepsi yerine yalnızca ilk 50 aday puanlanır. bge-m3 ile aynı ailedendir, çok dillidir ve açık lisanslıdır. |

*Tablo 5. Karşılaştırılan beş arama yöntemi.*

### 2.4. Sistem nasıl test edildi?

Bir arama yönteminin ne kadar iyi olduğunu ölçmek için doğru cevabı bilinen sorulara ihtiyaç vardır. Bu projede iki ayrı soru seti hazırlandı (Ek-2 ve Ek-3). Her soru hem Türkçe hem İngilizce yazıldı ve her yöntemle iki dilde ayrı ayrı çalıştırıldı. Çeviri + BM25 yalnızca Türkçe sorular için anlamlı olduğundan toplam 9 "yöntem × dil" çalıştırması yapıldı.

**Makale bulma testi (60 soru).** Koleksiyondan rastgele 60 makale seçildi ve her birinin özetinden, bir hekimin ya da araştırmacının soracağı biçimde bir soru yazıldı. Bu testte doğru cevap bellidir: sorunun yazıldığı makale. Sistem o makaleden bir paragraf getirirse soru doğru cevaplanmış sayılır; bu yüzden ayrıca etiketleme gerekmez. Testin zayıf yanı, İngilizce soruların makaleyle aynı kelimeleri paylaşmasıdır; bu durum anahtar kelime aramasının işini kolaylaştırır.

**Klinik soru testi (30 soru).** Dahiliye, ortopedi, solunum, farmakoloji ve enfeksiyon konularında, klinikte sorulabilecek türden 30 soru hazırlandı (ör. "Köpeklerde parvovirus enfeksiyonunun tedavisi"). Bu soruların tek bir doğru makalesi yoktur; birçok makalede alakalı paragraf bulunabilir. Bu yüzden yöntemlerin getirdiği paragraflar tek tek "alakalı" ya da "alakasız" olarak işaretlendi. Her soru için 9 çalıştırmanın ilk 10 sonucu birleştirildi (havuzlama; Sanderson, 2010) ve toplam 1.247 soru–paragraf çifti etiketlendi.

**Etiketleme nasıl yapıldı?** Etiketlemeden önce her klinik soru için alakanın sınırlarını çizen kısa bir kapsam tanımı yazıldı. Örneğin C01 sorusunda kronik böbrek hastalığı olan kedilerde diyetin etkileri alakalı; başka türlerde böbrek hastalığı ya da diyetle ilgisi olmayan paragraflar alakasız sayıldı. Etiketler bu tanımlara ve yazılı bir kılavuza (Ek-1) göre bir büyük dil modeli (Claude Opus 5.5) tarafından verildi. Etiketleme sırasında paragraflar karıştırıldı ve hangi paragrafı hangi yöntemin getirdiği gizlendi; böylece bir yöntemin kayırılması önlendi. Büyük dil modellerinin alaka etiketlemede insanlara yakın sonuçlar verebildiği, ancak denetim gerektirdiği bilinmektedir (Faggioli vd., 2023; Thomas vd., 2024). Bu nedenle etiketlerden seçilen 100 çiftlik bir örneklemin bir veteriner hekim tarafından kontrol edilmesi planlandı. Bu kontrol yapılamadığı için (Bölüm 2.5) aynı 100 çift, ilk etiketleri görmeyen ikinci bir modele (Claude Sonnet 5.5) bağımsız olarak etiketletildi. İki etiketleyicinin uyumu Cohen'in kappa katsayısıyla ölçüldü (Cohen, 1960). Kappa, şans eseri ortaya çıkan uyuşmayı ayıklayarak uyumu ölçer; 0,81–1,00 arası "neredeyse tam uyum" olarak yorumlanır (Landis ve Koch, 1977).

**Başarı nasıl ölçüldü?** Projenin ana ölçütü **MRR@10**'dur. Bu ölçüt ilk doğru sonucun kaçıncı sırada geldiğine bakar: doğru sonuç 1. sıradaysa soru 1 puan, 2. sıradaysa 1/2, 3. sıradaysa 1/3 puan alır; ilk 10 sonuçta doğru sonuç yoksa 0 puan alır. Bütün soruların ortalaması alınır. En iyi değer 1'dir; değer düştükçe doğru sonuçlar listede daha aşağıda kalır ya da hiç bulunamaz. Diğer ölçütler şunlardır:

- **P@5 (klinik soru testi):** İlk 5 sonucun ne kadarı alakalı? Örneğin 0,46, ilk 5 sonucun ortalama %46'sının alakalı olduğunu gösterir.
- **nDCG@10 (klinik soru testi):** Alakalı sonuçların listenin ne kadar üstünde toplandığını 0 ile 1 arasında puanlar.
- **Hit@1 ve Hit@10 (makale bulma testi):** Soruların yüzde kaçında doğru makalenin ilk sırada ya da ilk 10 sonuç içinde geldiğini gösterir.

**Farklar şans eseri olabilir mi?** 30 ya da 60 soruyla yapılan bir ölçümde iki yöntem arasında görülen küçük bir fark, yalnızca hangi soruların seçildiğine bağlı olarak da ortaya çıkabilir. Bunu kontrol etmek için iki yöntemin aynı sorulardaki puanları Wilcoxon işaretli sıra testiyle (Wilcoxon, 1945) karşılaştırıldı. Testin sonucu bir **p değeridir**. p değeri, iki yöntem aslında eşit olsaydı bu büyüklükte bir farkın yalnızca şans eseri görülme olasılığıdır. p değeri 0,05'ten küçükse fark **istatistiksel olarak anlamlı** sayılır, yani büyük olasılıkla gerçektir. Büyükse farka "anlamlı değil" denir. Bu ifade, yöntemlerin eşit olduğu ya da modelde bir sorun bulunduğu anlamına gelmez; yalnızca **bu kadar soruyla farkın gerçek olduğu kanıtlanamadı** demektir. Çok sayıda karşılaştırma yapıldığında bazı farklar tesadüfen anlamlı görünebilir; bu yüzden p değerleri Holm düzeltmesiyle sıkılaştırıldı (Holm, 1979).

### 2.5. Karşılaşılan sorunlar ve uygulanan çözümler

| Sorun | Çözüm |
|---|---|
| Europe PMC tam metin servisi yavaştı (makale başına ~20 sn). | NCBI PMC'nin AWS kopyasına geçildi (makale başına ~2 sn). |
| İnternet bağlantısı kopuyor, model indirmeleri takılıyordu. | Kaldığı yerden devam eden ve dosyaları parça parça indiren bir indirici yazıldı. |
| Kullanılan PyTorch sürümü bir güvenlik açığı (CVE-2025-32434) nedeniyle eski biçimdeki model dosyalarını yüklemiyordu. | Modellerin güvenli biçimdeki (safetensors) resmi kopyaları kullanıldı. |
| Arayüz açılırken bilgisayar belleği (16 GB) yetmedi. | Modellerin yarım duyarlıklı (fp16) kopyaları oluşturuldu ve arayüz bunları kullanacak şekilde düzenlendi; sonuçlar değişmedi. |

*Tablo 6. Uygulama sırasında karşılaşılan teknik sorunlar ve çözümleri.*

**Planlanıp yapılamayanlar.**

- **PDF veri seti:** Bir arkadaştan yaklaşık 15 GB'lık PDF makale seti alınması planlanmıştı. Set proje süresi içinde gelmediği için proje Europe PMC verisiyle tamamlandı ve PDF işleme adımları (taranmış PDF'lerin ayıklanması, PDF'den paragraf çıkarma) yazılmadı. Sistemin bütün adımları aynı paragraf kayıt biçimiyle çalıştığından, PDF'den paragraf çıkaran bir adım eklenirse geri kalanı değiştirmeden kullanılabilir.
- **Veteriner hekim katkısı:** Test sorularının bir veteriner hekimden alınması ve etiketlerin bir veteriner hekim tarafından kontrol edilmesi planlanmıştı. Kontrol için 100 çiftlik bir dosya ve daha kısa sürede doldurulabilmesi için 40 çiftlik bir sürümü hazırlandı. Ancak katkı vermesi planlanan veteriner hekim proje takvimi içinde müsait olamadığı için bu adımlar gerçekleştirilemedi. Bunun yerine sorular ders kitaplarının konu başlıklarından yola çıkılarak büyük dil modeliyle hazırlandı, etiketler ise bağımsız ikinci bir modelle kontrol edildi. Uzman kontrolü, hazırlanan dosyalarla projenin devamında yapılabilir.

### 2.6. Üretken yapay zekâ araçlarının kullanımı

Projenin konusu, amacı, kapsamı ve "cevap üretmeyen, kaynağı gösteren sistem" ilkesi, proje yürütücüsünün 6 Ekim 2026'da derse sunduğu proje önerisinde belirlendi. Uygulama aşamasında Anthropic firmasının Claude modelleri bir geliştirme aracı olarak kullanıldı: planlama claude.ai üzerinde, kodlama ve analiz Claude Code ortamında (Claude Opus 5.5 modeliyle) yapıldı. Tablo 7, işlerin proje yürütücüsü ile yapay zekâ aracı arasında nasıl paylaşıldığını gösterir.

| İş | Proje yürütücüsü | Yapay zekâ aracı (Claude) |
|---|---|---|
| Proje tanımı | Konu, amaç, kapsam, veri kaynağı, beklenen çıktı ve "cevap üretmeyen, kaynağı gösteren sistem" ilkesinin belirlenmesi (proje önerisi) | – |
| Planlama ve tasarım | Seçeneklerin değerlendirilmesi ve kararların onaylanması (veri kaynağı, telifli kaynakların veri olarak kullanılmaması, Türkçe–İngilizce karşılaştırmalı değerlendirme) | Seçeneklerin ve gerekçelerinin sunulması, proje planının yazılması |
| Kodlama | Geliştirme ortamının sağlanması; kodun kendi bilgisayarında ve kendi gözetiminde çalıştırılması; karşılaşılan hataların bildirilmesi | Veri toplama, indeksleme, arama, değerlendirme ve arayüz kodunun yazılması |
| Test soruları | Başvuru kaynaklarının (ders kitapları) toplanması | 30 klinik ve 60 makale bulma sorusunun ve kapsam tanımlarının yazılması |
| Alaka etiketleme | Etiketleme planının onaylanması | 1.247 çiftin etiketlenmesi (Claude Opus 5.5) ve 100 çiftin bağımsız kontrolü (Claude Sonnet 5.5) |
| Arayüz | Arayüzün farklı sorularla denenmesi; eklenecek özelliklerin seçilmesi (ör. çevirinin İngilizce asıl metinle birlikte gösterilmesi); denemede kullanılan bir sorunun örnek olarak rapora eklenmesi (Tablo 12) | Özelliklerin kodlanması |
| Analiz ve rapor | Raporun gözden geçirilmesi ve yönlendirilmesi (kapsam, takvim, anlatım) | Hata analizinin, tabloların, şekillerin ve rapor taslağının hazırlanması |

*Tablo 7. Proje yürütücüsü ile üretken yapay zekâ aracı arasındaki iş bölümü.*

Rapordaki bütün sayısal sonuçlar, depodaki betiklerin ürettiği çıktı dosyalarından (`eval/` klasörü) alınmıştır.

## 3. SONUÇ

### 3.1. Bulgular

**Kısaca sonuçlar.**

1. Çeviri yapılmadan Türkçe soruyla İngilizce makale bulunamıyor: çevirisiz BM25, Türkçe sorularda neredeyse hiç doğru sonuç getirmedi (MRR@10: makale bulma testinde 0,141, klinik soru testinde 0,086).
2. İki yaklaşımı birleştiren hibrit füzyon, Türkçe sorularda İngilizce sorulara çok yakın başarı gösterdi (makale bulma testinde 0,941'e karşı 0,945; klinik soru testinde 0,723'e karşı 0,748).
3. Genel amaçlı çeviri modeli veteriner terimlerinde sık hata yaptı (30 klinik sorunun 13'ünde). Çeviriye dayanan yöntemin geride kalmasının ana nedeni bu hatalardır.
4. Yeniden sıralama İngilizce sorularda en iyi sonucu verdi (0,848), Türkçe sorularda ise başarıyı düşürdü (0,572). Bu yüzden arayüz Türkçe sorularda hibrit füzyonu, İngilizce sorularda hibrit + yeniden sıralamayı kullanır.

**Makale koleksiyonu ve sistem (Ö1, Ö2).** 3.000 makaleden, her paragrafı kaynak ve lisans bilgisiyle izlenebilen 107.472 paragraflık bir koleksiyon oluşturuldu (Tablo 3). Anahtar kelime indeksi 26 saniyede, vektör indeksi yaklaşık 32 dakikada kuruldu. Beş yöntemin tamamı Türkçe ve İngilizce sorularla çalışıyor.

**Makale bulma testi (Ö4).** Tablo 8, 60 soruluk makale bulma testinin sonuçlarını gösterir.

| Yöntem | Soru dili | MRR@10 | Hit@1 | Hit@10 |
|---|---|---|---|---|
| BM25 (çevirisiz) | TR | 0,141 | 0,133 | 0,167 |
| Çeviri + BM25 | TR | 0,760 | 0,667 | 0,917 |
| Çok dilli embedding | TR | 0,893 | 0,850 | 0,967 |
| Hibrit füzyon | TR | **0,941** | **0,917** | 0,983 |
| Hibrit + yeniden sıralama | TR | 0,920 | 0,867 | **1,000** |
| BM25 (çevirisiz) | EN | 0,927 | 0,900 | 0,983 |
| Çok dilli embedding | EN | 0,944 | 0,917 | **1,000** |
| Hibrit füzyon | EN | 0,945 | 0,917 | 0,983 |
| Hibrit + yeniden sıralama | EN | **0,957** | **0,933** | **1,000** |

*Tablo 8. Makale bulma testinde (60 soru) yöntem ve soru diline göre sonuçlar. Her dilde en yüksek değer kalın yazılmıştır. Hit@1: doğru makalenin ilk sırada geldiği soruların oranı; Hit@10: ilk 10 sonuç içinde geldiği soruların oranı.*

Türkçe sorularda en başarılı yöntem hibrit füzyon oldu (MRR@10 = 0,941). Türkçe soruların %92'sinde doğru makale ilk sırada geldi ve Ö4 hedefi (≥ 0,70) aşıldı. Çevirisiz BM25 Türkçe sorularda 0,141'de kaldı: Türkçe soru, İngilizce metinle ancak iki dilde aynı yazılan kelimeler (kısaltmalar, ilaç ve etken adları) üzerinden eşleşebildi. Soruyu çevirmek bu değeri 0,760'a, çok dilli embedding ise çeviri yapmadan 0,893'e çıkardı. Bu iki yöntem arasındaki fark istatistiksel olarak anlamlı değildir (p = 0,073); yani 60 soruyla çok dilli embedding'in daha iyi olduğu kanıtlanamadı. Hibrit füzyon ise çeviri + BM25'ten anlamlı olarak daha başarılıdır (p = 0,0012).

İngilizce sorularda dört yöntem 0,927–0,957 aralığında, birbirine çok yakın sonuç verdi ve aralarındaki farkların hiçbiri anlamlı değildir. Bunun nedeni soruların makale özetlerinden yazılmış olmasıdır: İngilizce soru makaleyle aynı kelimeleri içerdiği için en basit anahtar kelime araması bile neredeyse her soruyu doğru cevapladı.

**Klinik soru testi.** Tablo 9, klinik soru testinin sonuçlarını gösterir.

| Yöntem | Soru dili | MRR@10 | P@5 | nDCG@10 |
|---|---|---|---|---|
| BM25 (çevirisiz) | TR | 0,086 | 0,047 | 0,048 |
| Çeviri + BM25 | TR | 0,506 | 0,360 | 0,384 |
| Çok dilli embedding | TR | 0,600 | 0,427 | 0,430 |
| Hibrit füzyon | TR | **0,723** | **0,460** | **0,486** |
| Hibrit + yeniden sıralama | TR | 0,572 | 0,433 | 0,457 |
| BM25 (çevirisiz) | EN | 0,676 | 0,507 | 0,539 |
| Çok dilli embedding | EN | 0,741 | 0,567 | 0,564 |
| Hibrit füzyon | EN | 0,748 | 0,567 | 0,622 |
| Hibrit + yeniden sıralama | EN | **0,848** | **0,667** | **0,723** |

*Tablo 9. Klinik soru testinde (30 soru) yöntem ve soru diline göre sonuçlar. Her dilde en yüksek değer kalın yazılmıştır. Değerler 1.247 etiketli soru–paragraf çiftinden hesaplanmıştır; her çalıştırmanın ilk 10 sonucunun tamamı etiketlidir.*

Bu test makale bulma testinden daha zordur, çünkü sorular genel klinik sorulardır ve makalelerle aynı kelimeleri paylaşmaz. Türkçe sorularda yine en başarılı yöntem hibrit füzyondur (MRR@10 = 0,723). İngilizce sorularda ise yeniden sıralama belirgin bir kazanç sağladı ve hibrit + yeniden sıralama bütün çalıştırmaların en iyisi oldu (0,848; ilk 5 sonucun ortalama %67'si alakalı). Aynı yeniden sıralama modeli Türkçe sorularda hibrit füzyonun gerisinde kaldı (0,572'ye karşı 0,723; p = 0,062). Hibrit füzyona göre yeniden sıralama İngilizcede 7 soruyu iyileştirip 2 soruyu kötüleştirdi; Türkçede ise 3 soruyu iyileştirip 10 soruyu kötüleştirdi.

30 soru küçük bir örneklem olduğu için bu testteki farkların çoğu istatistiksel olarak kanıtlanamadı. Çevirisiz BM25 dışındaki karşılaştırmalarda, Holm düzeltmesinden sonra anlamlı kalan tek fark, hibrit + yeniden sıralamanın Türkçe ve İngilizce sorular arasındaki farkıdır (p = 0,0006).

İki soruda (C02: köpeklerde diyabet tedavisinde insülin protokolleri; C04: köpeklerde Cushing sendromunun tanı testleri) hiçbir yöntem alakalı paragraf bulamadı; bu soruların cevabı koleksiyonda yok (Bölüm 3.2). Bu iki soru çıkarıldığında ortalamalar yükselir (ör. Türkçe hibrit füzyon 0,775; İngilizce hibrit + yeniden sıralama 0,909), ama yöntemlerin sıralaması değişmez.

**Türkçe ve İngilizce sorular arasındaki fark (AS3, H1).** Şekil 2, iki testteki MRR@10 değerlerini yöntem ve soru diline göre karşılaştırır. Çok dilli embedding ve hibrit füzyonda Türkçe ile İngilizce sorular arasındaki fark iki testte de istatistiksel olarak anlamlı değildir (makale bulma testi: p = 0,297 ve 0,854; klinik soru testi: p = 0,097 ve 0,792). En küçük fark hibrit füzyondadır (0,941'e karşı 0,945 ve 0,723'e karşı 0,748). Yeniden sıralamada ise fark klinik soru testinde 0,276'ya çıktı. Aynı sorunun Türkçe ve İngilizce hâlleri çoğunlukla farklı paragraflar getirdi (çok dilli embedding ve hibrit füzyonda iki listenin benzerliği, Jaccard: 0,26–0,36). Yani iki dil benzer başarıya farklı paragraflar üzerinden ulaştı.

{{SEKIL_2: Yöntem ve soru diline göre MRR@10}}

*Şekil 2. İki testte yöntem ve soru diline göre MRR@10. Mavi çubuklar Türkçe, turuncu çubuklar İngilizce soruları gösterir. Çeviri + BM25 yalnızca Türkçe sorularla çalıştırılmıştır.*

**Makine çevirisinin hataları.** Çeviri modeli çoğu soruda anlaşılır bir İngilizce üretti, ancak veteriner terimlerinde belirgin hatalar yaptı (Tablo 10). 30 klinik sorunun 7'sinde anahtar terim anlamı değiştirecek biçimde yanlış çevrildi (ör. "topallık" yerine "clumsy", "şap" yerine "smack disease"). 6 soruda ise terim yanlış yazıldı ya da sorudan bir kelime düştü (ör. "mixomatous", "Braksephalic", "NSAI"; osteoartrit sorusunda "ağrı" kelimesi düştü). Yanlış yazılan bir terim, anahtar kelime indeksindeki doğru yazımla eşleşemez. Sonuç açıktır: çevirisi doğru olan 17 soruda çeviri + BM25, İngilizce soruyla yapılan BM25 kadar başarılıdır (0,631'e karşı 0,639); hatalı çevrilen 13 soruda ise çok geride kalır (0,342'ye karşı 0,726). Yani çeviriye dayanan yöntemin geride kalmasının nedeni neredeyse tamamen bu terim hatalarıdır. Bu terimler ("şap", "topallık", "kanatlı", "sağkalım") çok dilli modeller için de zor görünüyor: anlamı bozulan 7 soruda Türkçe soruyu doğrudan kullanan çok dilli embedding de İngilizce sorunun gerisinde kaldı (0,475'e karşı 0,655).

| Türkçe soru | Makine çevirisi | Sorun |
|---|---|---|
| Sığırlarda şap hastalığına karşı aşılama | Injection of cattle versus smack disease | "şap" (foot-and-mouth disease) yanlış çevrilmiş |
| Atlarda topallık değerlendirmesi ve tanı yöntemleri | Clumsy assessment and diagnostic methods on horses | "topallık" (lameness) yerine "clumsy" |
| Kanatlılarda kuş gribi salgınları | Avian flu epidemics on the wings. | "kanatlılar" (poultry) yerine "wings" |
| Köpeklerde kennel öksürüğü etkenleri | It's the effects of the Kennel cough on dogs. | "etken" (etiyolojik ajan) yerine "effect" |
| Köpeklerde kranial çapraz bağ kopmasının cerrahi tedavisi | Surgery treatment for cranial severing of cords in dogs | "çapraz bağ" (cruciate ligament) kaybolmuş |
| Köpeklerde lenfoma kemoterapisi ve sağkalım süresi | In dogs, it's lymphoma chemo and recovery time. | "sağkalım" (survival) yerine "recovery" |
| Domuzlarda Afrika domuz vebası bulaşma yolları | Ways for pigs to infect African swine. | "veba" (fever) düşmüş, anlam değişmiş |
| Çin'deki domuz sirkovirüsü genotiplerinin yıllar içindeki değişimi | The change in the genotypes of the pig ring in China over the years. | "sirkovirüs" (circovirus) yerine "ring" |

*Tablo 10. Makine çevirisi (opus-mt-tr-en) hatalarından örnekler. Son satır makale bulma testinden, diğerleri klinik soru testinden alınmıştır.*

**Etiketlerin güvenilirliği.** Klinik soru testinde etiketlenen 1.247 soru–paragraf çiftinin 364'ü (%29,2) alakalı bulundu (soru başına ortalama 12,1). İlk etiketlerden seçilen 100 çiftlik örneklemde (50 alakalı, 50 alakasız; 29 soru) iki etiketleyici %95 oranında aynı kararı verdi; Cohen'in kappa katsayısı 0,90'dır (neredeyse tam uyum). Uyuşmayan 5 çiftin hepsinde ilk etiket "alakalı", ikinci etiket "alakasız"dır; yani ilk etiketler sınırda kalan paragraflarda biraz daha kapsayıcıdır. İki etiketleyici aynı model ailesinden olduğu için bu yüksek uyum, ikisinin ortak yanılgılarını dışlamaz (Bölüm 3.3).

**Yanıt süresi (Ö5).** Süreler, modeller belleğe yüklendikten sonra aynı dizüstü bilgisayarda ölçüldü (ilk ısınma sorgusu hariç). BM25 bir soruyu ortalama 2 milisaniyenin altında, çok dilli embedding yaklaşık 0,05 saniyede yanıtladı; Türkçe sorularda çeviri adımı yaklaşık 0,1 saniye ekledi. En yavaş yöntem, 50 adayı yeniden puanlayan hibrit + yeniden sıralamadır (ortalama 1,02–1,17 sn; en uzun 1,45 sn). Bütün yöntemler 3 saniyelik hedefin altında kaldı.

**Arayüzden örnekler.** Şekil 3–5 arayüzün üç ekranını gösterir: arama ekranı, yöntem karşılaştırma ekranı ve "cevap bulunamadı" uyarısı. Şekil 3'teki Türkçe soruda sistem hibrit füzyonu kendisi seçmiştir. Bu ekranda makine çevirisinin tipik hataları da görülüyor: sorudaki "barınak" kelimesi "health" olarak çevrilmiş; paragrafın Türkçe çevirisinde ise "multiparous" (çok doğum yapmış) "çok eşli", "calving" (doğum) "kireçlenme", "housing" (barındırma) "konut" olmuş. Bu yüzden arayüz Türkçe çeviriyi her zaman İngilizce asıl metinle birlikte ve uyarı notuyla gösterir. Şekil 5'teki uyarı ise doğru çalışmıştır: C01 sorusu, değerlendirmede de hibrit füzyonun ilk 5 sonucunda alakalı paragraf bulunmayan sorulardan biridir.

{{SEKIL_3: Türkçe sorgu için arama ekranı | 0.85}}

*Şekil 3. Türkçe bir soru için arama ekranı (sol ayar paneli kırpılmıştır). Üstte koleksiyonun özeti ve örnek sorular, sonuçların üstünde seçilen yöntem, yanıt süresi ve en yüksek alaka tahmini yer alır. Mavi kutu anahtar kelime araması için kullanılan makine çevirisini, yeşil etiket kanıt düzeyini, sarı vurgu paragrafta soruya en yakın cümleyi gösterir; alttaki kutu paragrafın Türkçe makine çevirisidir.*

{{SEKIL_4: Yöntem karşılaştırma ekranı}}

*Şekil 4. Yöntem karşılaştırma ekranı: beş yöntemin aynı soruya verdiği ilk 3 sonuç yan yana gösterilir (Tablo 12'deki soru). "3/5 yöntem" işareti, makalenin beş yöntemden üçünün ilk 5 sonucunda yer aldığını gösterir. Yöntemlerin bu sorudaki farkları Bölüm 3.2'de açıklanmıştır.*

{{SEKIL_5: Cevap bulunamadı uyarısı}}

*Şekil 5. "Doğrudan cevap bulunamamış olabilir" uyarısı (klinik soru testi, C01 sorusu). Gösterilen sonuçların en yüksek alaka tahmini (%41) eşiğin (%65) altında kaldığı için kullanıcı uyarılır; ilk sonuç soruyla yalnızca dolaylı olarak ilgili bir derlemedir.*

**Hedeflerin gerçekleşme durumu.** Tablo 11, Bölüm 1.4'teki hedeflerin gerçekleşme durumunu özetler.

| Kod | Ölçüt | Gerçekleşen | Durum |
|---|---|---|---|
| Ö1 | ≥ 2.000 makale | 3.000 makale, 107.472 paragraf | Sağlandı |
| Ö2 | 5 yöntem × 2 dil | 5 yöntem, 9 yöntem × dil çalıştırması (çeviri + BM25 yalnızca Türkçe) | Sağlandı |
| Ö3 | ≥ 25 klinik + ≥ 50 makale bulma sorusu; veteriner hekim kontrolü | 30 klinik + 60 makale bulma sorusu; 1.247 etiketli çift. Veteriner hekim kontrolü yapılamadı; etiketler ikinci bir modelle kontrol edildi (kappa 0,90) | Kısmen sağlandı |
| Ö4 | Türkçede en iyi MRR@10 ≥ 0,70 (makale bulma testi) | 0,941 (hibrit füzyon); klinik soru testinde 0,723 | Sağlandı |
| Ö5 | Soru başına < 3 sn | En yavaş yöntemde ortalama 1,17 sn, en uzun 1,45 sn | Sağlandı |

*Tablo 11. Proje hedeflerinin gerçekleşme durumu.*

### 3.2. Tartışma

**Türkçe soruyla İngilizce literatürde arama yapılabilir mi? (H1, AS3)** Çevirisiz BM25'in başarısızlığı, bir köprü (çeviri ya da çok dilli model) olmadan Türkçe bir sorunun İngilizce literatürde aranamayacağını gösterdi. Çok dilli embedding ve hibrit füzyon ise Türkçe sorularda İngilizce sorulara yakın başarıya ulaştı ve aradaki fark iki testte de istatistiksel olarak anlamlı çıkmadı. Bu sonuç bu iki yöntem için H1'i destekler ve çok dilli modellerin çeviriye dayalı yöntemlere güçlü bir alternatif olduğunu bildiren çalışmalarla uyumludur (Nair vd., 2022). Yine de anlamlı çıkmayan bir fark, iki dilin tamamen eşit olduğunu göstermez: klinik soru testinde çok dilli embedding'de iki dil arasındaki fark 0,141'dir, ancak 30 soruyla kanıtlanamamıştır (p = 0,097). Yeniden sıralamada ise dil farkı anlamlı olduğundan H1 bu yöntem için desteklenmedi. AS3'ün cevabı hibrit füzyondur: dil farkı makale bulma testinde 0,004, klinik soru testinde 0,025'tir.

**Çeviri mi, çok dilli model mi? (AS1)** Çok dilli embedding iki testte de çeviri + BM25'ten sayısal olarak daha başarılıdır (0,893'e karşı 0,760 ve 0,600'e karşı 0,506), ancak fark istatistiksel olarak anlamlı değildir (p = 0,073 ve 0,372). Hata analizi farkın nereden geldiğini açıklıyor: çevirisi doğru olan 17 soruda iki yöntem aynı düzeydedir (0,627 ve 0,631); terim hatası olan 13 soruda ise çok dilli embedding açıkça öndedir (0,563'e karşı 0,342). Yani çeviriye dayalı aramanın başarısı, çeviri modelinin veteriner terimlerini bilmesine bağlıdır. Genel amaçlı bir çeviri modeli kullanıldığında çok dilli model çeviri hatalarına karşı daha dayanıklıdır. İki yaklaşım birbirini tamamlar: bazı alakalı paragrafları yalnızca çeviri + BM25 (12), bazılarını yalnızca çok dilli embedding (16) buldu.

**Hibrit füzyon neden en iyisi? (AS2)** Hibrit füzyon Türkçe sorularda iki testte de en iyi yöntemdir. Terim hatası olan 13 soruda bile 0,731'e ulaştı: yöntemlerden biri hata yaptığında diğerinin sonuçları listede kalır. Bu, sıraya dayalı birleştirmenin tek yöntemlerden daha iyi sonuç verdiğini gösteren çalışmalarla uyumludur (Cormack vd., 2009).

**Yeniden sıralama Türkçede neden başarısız? (H2)** Yeniden sıralama Türkçe sorularda hibrit füzyonun gerisinde kaldığı için H2 desteklenmedi. Hata örneklerinde ortak bir durum var: model Türkçe soruda sorunun genel kısmını yakalıyor, asıl terimi kaçırıyor. Örneğin "Köpeklerde lenfoma kemoterapisi ve sağkalım süresi" sorusunda ilk sıraya akciğer tümörlü köpeklerde sağkalımı inceleyen bir paragrafı, "Köpeklerde kalça displazisinin erken tanısı" sorusunda ise bir dirsek displazisi çalışmasını koydu. Sorun yalnızca en üst sıralardadır: ilk 10 sonuçta yeniden sıralama, hibrit füzyondan daha fazla alakalı paragraf buldu (116'ya karşı 109). Olası açıklama, modelin Türkçe–İngilizce veteriner terimlerini eğitim sırasında yeterince görmemiş olmasıdır. Etiketli veriler bunu destekliyor: modelin alakalı ve alakasız paragrafları ayırma gücü (ROC AUC; 0,5 rastgele tahmin, 1 kusursuz ayırma demektir) Türkçe soruyla 0,70, İngilizce soruyla 0,88'dir. Model Türkçe soru yerine sorunun makine çevirisini okuduğunda bu değer 0,84'e çıkıyor (Şekil 6a). Çevrilmiş soruyla yapılan bir sıralama etiketleme havuzuna katılmadığı için bu son değer biraz iyimser olabilir. Bu yüzden arayüzdeki "doğrudan cevap bulunamamış olabilir" uyarısı, Türkçe sorularda alaka tahminini sorunun çevirisiyle hesaplar (Şekil 6b).

{{SEKIL_6: Yeniden sıralama modelinin alaka ayırma gücü ve arayüz uyarısı}}

*Şekil 6. (a) Yeniden sıralama modelinin, klinik soru testindeki 1.247 etiketli soru–paragraf çiftinde alakalı ve alakasız paragrafları ayırma gücü (ROC eğrisi). Aynı paragraflar Türkçe soru, Türkçe sorunun makine çevirisi ve İngilizce soruyla puanlanmıştır; eğri sol üst köşeye ne kadar yakınsa ayırma o kadar iyidir. (b) Arayüzdeki "doğrudan cevap bulunamamış olabilir" uyarısı: her nokta bir soru–dil durumudur. Yatay eksen, varsayılan ayarda gösterilen ilk 5 sonucun en yüksek alaka tahminidir (Türkçe sorular makine çevirisiyle puanlanır). Kesikli çizginin solunda kalan durumlarda uyarı verilir.*

**Örnek bir soru.** Yukarıdaki durumların hepsi, test setlerinde yer almayan ve arayüz denemesinde sorulan tek bir soruda görülüyor: "Süt ineklerinde topallık görülme sıklığını artıran başlıca barınak ve yönetim risk faktörleri nelerdir?" (Tablo 12; bu sorudaki alaka değerlendirmesi açıklama amaçlıdır ve ölçümlere katılmamıştır). Çevirisiz BM25'in ilk sonucu, Türkçe "ve" bağlacının bir kanatlı beslenme makalesindeki "VE" kısaltmasıyla eşleşmesinden geldi; Türkçe soru İngilizce metinle ancak bu tür tesadüfi ortak harf dizileri üzerinden eşleşebiliyor. Çok dilli embedding sorunun genel kalıbını ("süt sığırcılığında risk faktörleri") yakaladı, ancak "topallık" kavramını kaçırarak toksoplazma, kuş gribi ve karaciğer kelebeği çalışmaları getirdi. Bu soruda "topallık" doğru çevrildiği için ("lameness") çeviri + BM25 iki temel çalışmayı ilk iki sıraya yerleştirdi, hibrit füzyon da bu iki çalışmayı en üstte korudu. Yeniden sıralama aynı iki makaleden soruya daha doğrudan cevap veren paragrafları seçti, ancak sonraki sıralarda alakasız sonuçlar getirdi.

| Yöntem (Türkçe soru) | İlk 5'te alakalı | İlk sıradaki sonuç |
|---|---|---|
| BM25 (çevirisiz) | 0 | Kanatlı beslenmesi ("ve" ↔ "VE" eşleşmesi) |
| Çeviri + BM25 | 3 | Süt ineklerinde topallık risk faktörleri (sistematik derleme) |
| Çok dilli embedding | 0 | Alp çiftliklerinde karaciğer kelebeği risk faktörleri |
| Hibrit füzyon | 3 | Süt ineklerinde topallık risk faktörleri (sistematik derleme) |
| Hibrit + yeniden sıralama | 2 | Aynı derlemede doğum sayısının topallık riskine etkisi |

*Tablo 12. Test setleri dışındaki örnek bir Türkçe soruda yöntemlerin ilk 5 sonucu (makale başına tek paragraf). Alaka değerlendirmesi açıklama amaçlıdır.*

**Konuya göre başarı.** Şekil 7, klinik soru testindeki 30 sorunun her birinde dokuz çalıştırmanın MRR@10 değerini konu gruplarıyla birlikte gösterir. Türkçe sorularda en zayıf konu ortopedidir (hibrit füzyon 0,54; çeviri + BM25 0,15). Aynı sorular İngilizce sorulduğunda yeniden sıralama 1,0'a ulaştığından, bu düşüşün nedeni soruların zorluğu değil, "çapraz bağ" ve "topallık" gibi Türkçe terimlerdir. Koleksiyonda iyi temsil edilen enfeksiyon ve farmakoloji konularında Türkçe sorular da başarılıdır (çok dilli embedding 0,80 ve 0,87). Bazı sorulardaki düşük başarının nedeni ise yöntem değil koleksiyondur: insülin protokolleri ve Cushing sendromu tanı testleri gibi klinik rehber niteliğindeki bilgiler, iki derginin araştırma makalelerinde paragraf düzeyinde yer almıyor (C02, C04). Çevirisiz BM25 Türkçe sorularda yalnızca iki dilde aynı yazılan bir terim içeren dört soruda sonuç verdi (FIP, mitral, gabapentin, mastitis). En çarpıcı örnek şap aşılaması sorusudur (C30): Türkçe soru hiçbir yöntemle ilk 10'da alakalı paragraf bulamadı; aynı soru İngilizce sorulduğunda çok dilli embedding ve iki hibrit yöntem ilk sırada alakalı paragraf getirdi.

{{SEKIL_7: Klinik soru testinde soru başına MRR@10}}

*Şekil 7. Klinik soru testindeki 30 sorunun her birinde dokuz çalıştırmanın MRR@10 değeri. Koyu renk, alakalı paragrafın ilk sıralarda geldiğini; en açık renk, ilk 10 sonuçta hiç alakalı paragraf olmadığını gösterir. Sütunlar soruları konu gruplarına göre, satırlar yöntemleri soru diline göre gösterir.*

**İki testin rolü.** Makale bulma testi İngilizce sorularda tavana yaklaştığı için yöntemleri birbirinden ayırmakta zayıf kaldı; ancak Türkçe ile İngilizce arasındaki farkı ölçmek için uygundu. Daha zor olan klinik soru testi ise yöntemler arasındaki farkları, özellikle yeniden sıralamanın dile göre zıt etkisini ortaya çıkardı. Yalnızca makale bulma testine bakılsaydı yanıltıcı bir sonuca varılabilirdi.

### 3.3. Sınırlılıklar

- **Test soruları:** Klinik sorular gerçek hasta başvurularından değil, başvuru kaynağı olarak kullanılan ders kitaplarının konu başlıklarından yola çıkılarak bir büyük dil modeli tarafından yazıldı ve bir veteriner hekim tarafından onaylanmadı. Makale bulma testinin İngilizce soruları makale özetleriyle kelime paylaştığı için anahtar kelime aramasını kayırır; bu test diller arası farkı ölçmek için uygundur, ancak İngilizce sorulardaki başarıyı olduğundan yüksek gösterebilir.
- **Etiketleme:** Alaka etiketlerini bir büyük dil modeli (Claude Opus 5.5) verdi; klinik soruları yazan ve etiketleyen model aynıdır. Etiketler bir alan uzmanınca doğrulanmadı, yalnızca aynı model ailesinden ikinci bir modelle (Claude Sonnet 5.5) 100 çiftlik bir örneklemde kontrol edildi. İki modelin ortak yanılgıları bu kontrolle ortaya çıkmaz.
- **Etiketleme havuzu:** Yalnızca 9 çalıştırmanın ilk 10 sonucu etiketlendi. Havuz dışında kalan alakalı paragraflar bilinmediği için alakalı paragrafların ne kadarının bulunduğu (geri çağırma, recall) ölçülmedi. Bütün çalıştırmalar havuza katkı verdiği için yöntemler eşit koşullarda karşılaştırıldı.
- **Koleksiyon:** İki dergiden 3.000 makale kullanıldı (koşullara uyan makalelerin yaklaşık %16'sı). Kapalı erişimli dergiler, ders kitapları ve Türkçe veteriner literatürü kapsam dışındadır; bu yüzden ders kitabı bilgisi gerektiren bazı soruların cevabı koleksiyonda yoktur. Koleksiyonda sonradan geri çekilmiş 3 makale vardır; bunlar etiketleme havuzuna girmedi, ölçümleri etkilemedi ve arayüzde işaretleniyor.
- **Dil ve çeviri:** Yalnızca Türkçe soru – İngilizce makale yönü denendi. Kullanılan çeviri modeli genel amaçlıdır; veteriner terimlerine uyarlanmamıştır.
- **Soru sayısı:** 30 klinik soru küçük bir örneklemdir; birbirine yakın yöntemler arasındaki küçük farklar bu soru sayısıyla kanıtlanamayabilir.
- **Tür etiketleri:** Kurallarla çıkarıldığı için bazı makalelerde eksik ya da hatalı olabilir; yalnızca arayüzdeki filtrede kullanıldı, değerlendirmeye katılmadı.

### 3.4. Sonuç ve öneriler

Bu projede, Türkçe ya da İngilizce bir soruya açık erişimli veteriner literatüründen kaynaklı paragraflarla yanıt veren VetLit sistemi geliştirildi ve beş arama yöntemi iki dilde, iki test setinde karşılaştırıldı. Beş hedeften dördü tamamen sağlandı; Ö3 ise veteriner hekim kontrolü yapılamadığı için kısmen sağlandı (Tablo 11).

Projenin ana sonucu, Türkçe bir soruyla İngilizce veteriner literatüründe etkili arama yapılabileceğidir: çeviri ile çok dilli modeli birleştiren hibrit füzyon, Türkçe sorularda İngilizce sorulara çok yakın başarıya ulaştı. Genel amaçlı makine çevirisinin veteriner terimlerindeki hataları ise hem çeviriye dayalı aramayı hem de yeniden sıralamayı zayıflatan başlıca etkendir. Bu sonuçlara göre sistemin varsayılan ayarı, Türkçe sorular için hibrit füzyon, İngilizce sorular için hibrit + yeniden sıralama olarak belirlendi.

İleride yapılabilecek çalışmalar şunlardır:

- **Veteriner terim sözlüğü:** Soru, Türkçe veteriner terimlerinin İngilizce karşılıklarını içeren bir sözlükle ön işlenebilir ya da çeviri modeli veteriner metinleriyle ince ayarlanabilir.
- **Türkçe soruda yeniden sıralama:** Yeniden sıralama modeline Türkçe soru yerine (ya da onunla birlikte) sorunun çevirisi verilebilir. Etiketli verideki ayırma gücü (AUC 0,70'e karşı 0,84) bunun umut verici olduğunu gösteriyor; etkisi, etiketleme havuzu genişletilerek ölçülmelidir.
- **Koleksiyonun genişletilmesi:** Daha fazla açık erişimli dergi, açık lisanslı ders kitapları ve Türkçe veteriner dergileri eklenebilir; Türkçe makalelerle iki yönlü arama denenebilir.
- **Gerçek kullanıcılarla değerlendirme:** Veteriner hekimlerin gerçek sorularıyla ve daha büyük bir soru setiyle bir kullanıcı çalışması yapılabilir; hazırlanan kontrol dosyalarıyla etiketler bir uzman tarafından doğrulanabilir.
- **Uyarı eşiğinin doğrulanması:** "Doğrudan cevap bulunamamış olabilir" uyarısının eşiği bu projenin soru setleriyle belirlendi. Eşik, ilk 5 sonucunda alakalı paragraf olmayan 9 durumun 7'sinde uyarı verdi; cevabı olan sorularda ise klinik soru testinde 51 durumun 4'ünde, makale bulma testinde 120 durumun 3'ünde gereksiz uyarı verdi (Şekil 6b). Eşik, bağımsız bir soru setiyle doğrulanmalıdır.

## 4. ÇIKTILAR (YAYINLAR, SUNUMLAR VB.)

| Çıktı türü | Çıktı |
|---|---|
| Yazılım | Açık kaynak kodlu VetLit sistemi: veri toplama, paragraflara ayırma, indeksleme, beş arama yöntemi, değerlendirme betikleri ve Streamlit arayüzü |
| Veri / test seti | 3.000 makalelik, lisansı izlenebilir paragraf koleksiyonu; 90 soruluk Türkçe–İngilizce test seti ve alaka etiketleri |
| Kaynak kod | GitHub deposu: https://github.com/huseyinyarar/vetlit (kurulum ve çalıştırma adımları README dosyasındadır; telif ve boyut nedeniyle veri, indeksler ve modeller depoda yer almaz, indirme betikleriyle yeniden üretilir) |
| Görsel kanıt | Arayüz ekran görüntüleri (Şekil 3–5) ve sonuç grafikleri (Şekil 2, 6, 7) |
| Yayın / sunum | Proje süresince yayın ya da sunum yapılmamıştır. |

## 5. PROJE İLE İLGİLİ HARCAMA KALEMLERİ HAKKINDA AYRINTILI BİLGİ

Proje bir ders projesi olarak yürütüldü; herhangi bir kurumdan destek alınmadı ve harcama yapılmadı (0 TL). Kullanılan veri açık erişimli ve CC BY / CC0 lisanslıdır; Europe PMC ve NCBI servisleri ücretsizdir; bütün yazılım ve modeller açık kaynaklıdır. Hesaplamalar proje yürütücüsünün kişisel dizüstü bilgisayarında (NVIDIA RTX 3050, 4 GB) yapıldı.

## KAYNAKLAR

Bornmann, L., Haunschild, R. ve Mutz, R. (2021). Growth rates of modern science: A latent piecewise growth curve approach to model publication numbers from established and new literature databases. *Humanities and Social Sciences Communications, 8*, 224. https://doi.org/10.1057/s41599-021-00903-w

Chen, J., Xiao, S., Zhang, P., Luo, K., Lian, D. ve Liu, Z. (2024). M3-Embedding: Multi-linguality, multi-functionality, multi-granularity text embeddings through self-knowledge distillation. *Findings of the Association for Computational Linguistics: ACL 2024* (s. 2318–2335). https://doi.org/10.18653/v1/2024.findings-acl.137

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. https://doi.org/10.1177/001316446002000104

Cormack, G. V., Clarke, C. L. A. ve Büttcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. *Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval* (s. 758–759). https://doi.org/10.1145/1571941.1572114

Faggioli, G., Dietz, L., Clarke, C. L. A., Demartini, G., Hagen, M., Hauff, C., Kando, N., Kanoulas, E., Potthast, M., Stein, B. ve Wachsmuth, H. (2023). Perspectives on large language models for relevance judgment. *Proceedings of the 2023 ACM SIGIR International Conference on Theory of Information Retrieval (ICTIR '23)* (s. 39–50). https://doi.org/10.1145/3578337.3605136

Farrell, S., Appleton, C., Noble, P.-J. M. ve Al Moubayed, N. (2023). PetBERT: Automated ICD-11 syndromic disease coding for outbreak detection in first opinion veterinary electronic health records. *Scientific Reports, 13*, 18015. https://doi.org/10.1038/s41598-023-45155-7

Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70.

Huntley, S. J., Dean, R. S., Massey, A. ve Brennan, M. L. (2016). International evidence-based medicine survey of the veterinary profession: Information sources used by veterinarians. *PLoS ONE, 11*(7), e0159732. https://doi.org/10.1371/journal.pone.0159732

Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J., Madotto, A. ve Fung, P. (2023). Survey of hallucination in natural language generation. *ACM Computing Surveys, 55*(12), 1–38. https://doi.org/10.1145/3571730

Johnson, J., Douze, M. ve Jégou, H. (2021). Billion-scale similarity search with GPUs. *IEEE Transactions on Big Data, 7*(3), 535–547. https://doi.org/10.1109/TBDATA.2019.2921572

Landis, J. R. ve Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159–174. https://doi.org/10.2307/2529310

Nair, S., Yang, E., Lawrie, D., Duh, K., McNamee, P., Murray, K., Mayfield, J. ve Oard, D. W. (2022). Transfer learning approaches for building cross-language dense retrieval models. *Advances in Information Retrieval: ECIR 2022* (s. 382–396). https://doi.org/10.1007/978-3-030-99736-6_26

Robertson, S. ve Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval, 3*(4), 333–389. https://doi.org/10.1561/1500000019

Rosonovski, S., Levchenko, M., Bhatnagar, R., Chandrasekaran, U., Faulk, L., Hassan, I., Jeffryes, M., Mubashar, S. I., Nassar, M., Jayaprabha Palanisamy, M., Parkin, M., Poluru, J., Rogers, F., Saha, S., Selim, M., Shafique, Z., Ide-Smith, M., Stephenson, D., Tirunagari, S., … Harrison, M. (2024). Europe PMC in 2023. *Nucleic Acids Research, 52*(D1), D1668–D1676. https://doi.org/10.1093/nar/gkad1085

Saleh, S. ve Pecina, P. (2020). Document translation vs. query translation for cross-lingual information retrieval in the medical domain. *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics* (s. 6849–6860). https://doi.org/10.18653/v1/2020.acl-main.613

Sanderson, M. (2010). Test collection based evaluation of information retrieval systems. *Foundations and Trends in Information Retrieval, 4*(4), 247–375. https://doi.org/10.1561/1500000009

Thomas, P., Spielman, S., Craswell, N. ve Mitra, B. (2024). Large language models can accurately predict searcher preferences. *Proceedings of the 47th International ACM SIGIR Conference on Research and Development in Information Retrieval* (s. 1930–1940). https://doi.org/10.1145/3626772.3657707

Tiedemann, J. ve Thottingal, S. (2020). OPUS-MT – Building open translation services for the world. *Proceedings of the 22nd Annual Conference of the European Association for Machine Translation* (s. 479–480).

Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin, 1*(6), 80–83. https://doi.org/10.2307/3001968

| PROJE YÜRÜTÜCÜSÜ | DANIŞMAN |
|---|---|
| Hüseyin YARAR | Dr. Öğretim Üyesi Özkan ASLAN |

Tarih: 22.12.2026

## EKLER

### Ek-1. Alaka etiketleme kılavuzu

Her (soru, paragraf) çifti için tek bir soru sorulur: **"Bu paragraf, soruyu soran veteriner hekime soruyla doğrudan ilgili ve kullanılabilir bilgi veriyor mu?"**

**1 = Alakalı** (üç koşul birlikte):

- Paragraf sorunun konusunu (hastalık, durum, tanı, tedavi, risk faktörü, ilaç vb.) ele alır.
- Soruda bir hayvan türü belirtilmişse paragraf o türle ilgilidir ya da o türü de kapsayan bir karşılaştırma veya derlemedir.
- Soruya kısmen de olsa doğrudan katkı sağlayan bir bilgi içerir: bulgu, oran, öneri, tanı ölçütü, mekanizma, yöntem karşılaştırması.

**0 = Alakasız:**

- Yalnızca kelime ortaklığı vardır, konu farklıdır (ör. soru köpekte pankreatit, paragraf pankreas tümörü).
- Konu doğrudur ama tür yanlıştır (ör. soru kedilerde astım, paragraf yalnızca atlarda astım).
- Konu doğrudur ama paragraf soruya bilgi katmayan yöntemsel ayrıntı içerir (örnek toplama, istatistik yazılımı, etik onay, cihaz ayarları).
- Makalenin başlığı alakalıdır, ama paragrafın kendisi soruyla ilgili bilgi içermez.

**Kurallar.** Karar paragraf metnine göre verilir; makale başlığı yalnızca bağlam (tür, konu) için kullanılır. Etiketleyici, paragrafı hangi yöntemin hangi sırada getirdiğini bilmez. Kararsız kalınan durumda ölçüt şudur: "Bu paragrafı okuyan hekim sorusu hakkında yeni ve doğru bir şey öğrenir mi?" Evetse 1.

### Ek-2. Klinik soru testinin soruları

| No | Konu | Türkçe soru | İngilizce soru |
|---|---|---|---|
| C01 | Dahiliye | Kedilerde kronik böbrek hastalığında beslenmenin etkileri | Effects of diet in cats with chronic kidney disease |
| C02 | Dahiliye | Köpeklerde diabetes mellitus tedavisinde insülin protokolleri | Insulin protocols for treating diabetes mellitus in dogs |
| C03 | Dahiliye | Kedilerde hipertiroidizm tanısı ve tedavi seçenekleri | Diagnosis and treatment options for hyperthyroidism in cats |
| C04 | Dahiliye | Köpeklerde Cushing sendromunun tanısında kullanılan testler | Diagnostic tests for Cushing's syndrome in dogs |
| C05 | Dahiliye | Köpeklerde kronik enteropati ve bağırsak mikrobiyotası | Chronic enteropathy and gut microbiota in dogs |
| C06 | Dahiliye | Kedilerde enfeksiyöz peritonitis (FIP) tedavisi | Treatment of feline infectious peritonitis (FIP) |
| C07 | Dahiliye | Köpeklerde miksomatöz mitral kapak hastalığının seyri | Progression of myxomatous mitral valve disease in dogs |
| C08 | Dahiliye | Köpeklerde lenfoma kemoterapisi ve sağkalım süresi | Lymphoma chemotherapy and survival time in dogs |
| C09 | Dahiliye | Köpeklerde akut pankreatit tanısında spesifik lipaz testi | Specific lipase testing in the diagnosis of acute pancreatitis in dogs |
| C10 | Dahiliye | Köpek ve kedilerde obezite ve kilo verme programları | Obesity and weight loss programs in dogs and cats |
| C11 | Ortopedi | Köpeklerde kranial çapraz bağ kopmasının cerrahi tedavisi | Surgical treatment of cranial cruciate ligament rupture in dogs |
| C12 | Ortopedi | Köpeklerde kalça displazisinin erken tanısı | Early diagnosis of hip dysplasia in dogs |
| C13 | Ortopedi | Köpeklerde osteoartrit ağrısının yönetimi | Management of osteoarthritis pain in dogs |
| C14 | Ortopedi | Atlarda topallık değerlendirmesi ve tanı yöntemleri | Lameness evaluation and diagnostic methods in horses |
| C15 | Ortopedi | Sığırlarda ayak hastalıkları ve topallık | Claw disorders and lameness in dairy cattle |
| C16 | Solunum | Köpeklerde kennel öksürüğü etkenleri | Causative agents of canine infectious respiratory disease complex |
| C17 | Solunum | Kedilerde astım tanısı ve tedavisi | Diagnosis and treatment of feline asthma |
| C18 | Solunum | Brakisefalik köpeklerde solunum yolu obstrüksiyon sendromu | Brachycephalic obstructive airway syndrome in dogs |
| C19 | Solunum | Buzağılarda solunum yolu hastalığı risk faktörleri | Risk factors for bovine respiratory disease in calves |
| C20 | Solunum | Atlarda astım ve inflamatuvar hava yolu hastalığı | Equine asthma and inflammatory airway disease |
| C21 | Farmakoloji | Köpeklerde NSAİİ kullanımının yan etkileri | Adverse effects of NSAID use in dogs |
| C22 | Farmakoloji | Veteriner hekimlikte antimikrobiyal direnç ve antibiyotik kullanımı | Antimicrobial resistance and antibiotic use in veterinary medicine |
| C23 | Farmakoloji | Köpek ve kedilerde gabapentin ile ağrı tedavisi | Gabapentin for pain management in dogs and cats |
| C24 | Farmakoloji | Kedilerde anestezi sırasında kullanılan sedatif ilaçlar | Sedative drugs used for anesthesia in cats |
| C25 | Farmakoloji | Sığırlarda mastitis tedavisinde antibiyotik seçimi | Antibiotic selection for mastitis treatment in dairy cows |
| C26 | Enfeksiyon | Köpeklerde parvovirus enfeksiyonunun tedavisi | Treatment of canine parvovirus infection |
| C27 | Enfeksiyon | Köpeklerde leishmaniasis tanısı ve tedavisi | Diagnosis and treatment of canine leishmaniasis |
| C28 | Enfeksiyon | Domuzlarda Afrika domuz vebası bulaşma yolları | Transmission routes of African swine fever in pigs |
| C29 | Enfeksiyon | Kanatlılarda kuş gribi salgınları | Avian influenza outbreaks in poultry |
| C30 | Enfeksiyon | Sığırlarda şap hastalığına karşı aşılama | Vaccination against foot-and-mouth disease in cattle |

*Tablo E1. Klinik soru testinin soruları (30 soru). Her soru için sonuçlar görülmeden önce alakanın sınırlarını tanımlayan kısa bir kapsam metni yazılmıştır (`eval/narratives_clinical.tsv`).*

### Ek-3. Makale bulma testinin soruları

| No | Türkçe soru | İngilizce soru |
|---|---|---|
| S01 | Çin'deki domuz sirkovirüsü genotiplerinin yıllar içindeki değişimi | How have porcine circovirus genotypes shifted over time in Chinese pig herds? |
| S02 | Triploid somonlarda bağırsak bakterileri ve antibiyotik direnci | Do triploid salmon differ from diploid fish in gut bacteria and antibiotic resistance? |
| S03 | Hayvan sahiplerinin veteriner hizmetlerine ulaşmasını engelleyen faktörler | What barriers prevent animal owners from accessing veterinary services? |
| S04 | Domuz yavrularında kuyruk kesimi ve kastrasyon sonrası ağrının yüz ifadesiyle değerlendirilmesi | Assessing pain from facial expressions in piglets after tail docking and castration |
| S05 | Atlarda sarkoid tümörlerinde kollajen ve matriks metalloproteinaz ekspresyonu | Collagen and matrix metalloproteinase expression in equine sarcoid tumours |
| S06 | Tanzanya'da insan, çiftlik hayvanı ve yaban hayatında bruselloz seroprevalansı | Brucellosis seroprevalence among people, livestock and wildlife in Tanzania |
| S07 | Köpeklerde anal kese adenokarsinomunda toseranib yanıtının moleküler temeli | Why do dogs with anal sac adenocarcinoma respond to toceranib? Receptor tyrosine kinase expression |
| S08 | Uganda'da Afrika mandalarının şap virüsünü taşımadaki rolü | Do African buffalo act as a reservoir of foot-and-mouth disease virus in Uganda? |
| S09 | Broylerlerde antibiyotik büyütme faktörü yerine postbiyotik kullanımı | Postbiotics as a replacement for antibiotic growth promoters in broiler chickens |
| S10 | Kısırlaştırılmış dişi köpeklerde vajinal mikrobiyota değişiklikleri | Does spaying change the vaginal microbiome of female dogs? |
| S11 | Balıklarda kırmızı ağız hastalığı etkeninin LAMP yöntemiyle hızlı tespiti | Rapid isothermal detection of Yersinia ruckeri in trout |
| S12 | Meksika'da sığır dışkısı ve karkaslarından izole edilen E. coli'de çoklu ilaç direnci | Multidrug-resistant E. coli from cattle feces and carcasses in Mexico |
| S13 | Köpeklerde deri hastalıklarının tedavisinde tıbbi bitkilerin etkinliği | Are herbal remedies such as calendula or chamomile effective for skin disease in dogs? |
| S14 | Geçiş dönemindeki süt ineklerinde metabolik durumun süt spektroskopisiyle izlenmesi | Can milk infrared spectra predict blood metabolites in transition dairy cows? |
| S15 | Süt ineklerinde hayvan refahı göstergelerinin geçerliliği | Which animal-based welfare indicators are valid for dairy cows? |
| S16 | Atlarda polisakkarit depo miyopatisinde gen ekspresyonu | Gene expression changes in muscle of horses with polysaccharide storage myopathy |
| S17 | Almanya'da domuz epidemik diyare virüsü salgınları | Outbreaks of porcine epidemic diarrhea in German pig farms |
| S18 | Kanatlılarda patojenik E. coli'nin tek bir patotip olarak sınıflandırılması doğru mu | Should avian pathogenic E. coli be considered a single pathotype in poultry colibacillosis? |
| S19 | Sütten kesilmiş domuz yavrularında fermente soya küspesinin ishale etkisi | Does fermented soybean meal reduce E. coli diarrhea in weaned piglets? |
| S20 | Un kurdu larvalarında pişirme yönteminin protein sindirilebilirliğine etkisi | How do cooking methods affect protein digestibility of edible mealworm larvae? |
| S21 | Eşeklerde testis içine hipertonik enjeksiyonla kimyasal kastrasyon | Chemical castration of donkeys by intratesticular hypertonic saline or mannitol injection |
| S22 | Kaz yavrularında gut hastalığına neden olan astrovirüsün patojenitesi | Astrovirus causing gout and high mortality in young goslings |
| S23 | Kedilerde yüksek serum kobalamin düzeyinin klinik anlamı | What does an elevated serum vitamin B12 level indicate in cats? |
| S24 | Veteriner hekimlerin ruh sağlığının hasta bakımına etkisi | How does poor mental health of veterinarians affect the care they provide? |
| S25 | Filipinler'de Afrika domuz vebasının küçük üreticiler üzerindeki sosyoekonomik etkileri | Socioeconomic and livelihood impact of African swine fever on smallholder pig farmers in the Philippines |
| S26 | Holstein sığırlarında Giardia duodenalis prevalansı ve genotipleri | Prevalence and genotypes of Giardia in dairy cattle and calves |
| S27 | Domuz çiftliklerinde kolistin direnç genleri taşıyan E. coli | Colistin resistance genes mcr-1 in E. coli from pig farms |
| S28 | Ürdün'de broylerlerden izole edilen E. coli'nin antibiyotik direnci ve risk faktörleri | Antimicrobial resistance of avian pathogenic E. coli in broilers in Jordan |
| S29 | Köpeklerde meme tümörü hücrelerinin makrofaj aktivasyonuna etkisi | How do canine mammary tumour cells influence macrophage polarization? |
| S30 | Köpeklerde osteoartrit tedavisinde balık yağı takviyesi ile firokoksibin karşılaştırılması | Fish oil supplement versus firocoxib for osteoarthritis in dogs |
| S31 | Broylerlerde deniz yosunu polisakkarit takviyesinin göğüs eti verimine etkisi | Does seaweed polysaccharide supplementation increase breast meat yield in broilers? |
| S32 | Etiyopya'da koyun ve keçilerde toksoplazma seroprevalansı ve risk faktörleri | Toxoplasma seroprevalence and risk factors in sheep and goats in Ethiopia |
| S33 | İtalya'nın güneyinde köpeklerde kalp kurdu yayılımı | Distribution of heartworm infection in dogs in southern Italy |
| S34 | Liman yunuslarında stres hormonları ve bağışıklık belirteçleri | Stress hormones and immune markers in harbour porpoises under human care |
| S35 | Haiti'de Afrika domuz vebasının ekonomik sonuçları | Economic consequences of an African swine fever outbreak in Haiti |
| S36 | Serbest dolaşan broyler üretiminde mikrobiyom çalışmaları | Microbiome research in pasture-raised and free-range broiler production |
| S37 | Köpeklerde meme kanserinde doksorubisin ile moleküler iyot kombinasyonu | Molecular iodine combined with doxorubicin chemotherapy in dogs with mammary cancer |
| S38 | Kısırlaştırmanın köpeklerde otoimmün hastalık riskine etkisi | Does neutering increase the risk of immune-mediated diseases in dogs? |
| S39 | Marmosetlerde ketamin, medetomidin ve alfaksalon ile sedasyon protokolleri | Sedation protocols with ketamine, medetomidine or alfaxalone in marmoset monkeys |
| S40 | Koi balıklarında uyku hastalığı virüsü | Koi sleepy disease caused by carp edema virus in Europe |
| S41 | Kedilerde epilepsi tedavisinde antiepileptik ilaçların etkinliği ve güvenliği | Efficacy and safety of antiepileptic drugs for epilepsy in cats |
| S42 | Yaban hayatı otopsi verileriyle sendromik hastalık sürveyansı | Syndromic surveillance using necropsy records of wild animals |
| S43 | Madagaskar'da köpek popülasyonu ve kuduz aşılaması | Dog population ecology and rabies vaccination coverage in Madagascar |
| S44 | Kuru köpek mamalarında ağır metal kirliliği | Heavy metal contamination such as mercury and lead in commercial dry dog food |
| S45 | Sıçanlarda yağlı karaciğer ve sirozun ultrasonla değerlendirilmesi | Ultrasound assessment of fatty liver and cirrhosis in an experimental rat model |
| S46 | Hayvan hastalığı modellerinde çiftçi davranışındaki değişimlerin hesaba katılması | Accounting for changing farmer behaviour in livestock disease spread models |
| S47 | Septik köpeklerde prokalsitoninin prognostik değeri | Is procalcitonin a prognostic marker in dogs with sepsis? |
| S48 | Eşeklerde ameliyat sonrası ağrı skalasının geçerliliği | Validated scale for assessing postoperative pain in donkeys |
| S49 | Finlandiya'da safkan kedilerde ırka özgü hastalıklar | Breed-specific diseases in pedigree cats from a large health survey |
| S50 | Gebe dişi köpekte rahim içeren kasık fıtığının cerrahi tedavisi | Surgical repair of an inguinal hernia containing the pregnant uterus in a dog |
| S51 | Sığırlarda sanal çitin hayvan refahına etkisi | Is virtual fencing as safe for cattle welfare as electric fencing? |
| S52 | İspanya'da köpeklerde vektörle bulaşan hastalıkların dağılımı | Prevalence of leishmaniosis, heartworm, Anaplasma and Ehrlichia in dogs in Spain |
| S53 | Kedi balıklarında deltametrin kaynaklı oksidatif stres ve E vitamininin koruyucu etkisi | Oxidative stress from deltamethrin exposure in catfish and protection by vitamin E |
| S54 | Domuzlarda Streptococcus suis enfeksiyonunda tilozin dozunun farmakokinetik modellemeyle belirlenmesi | Optimal tylosin dosage against Streptococcus suis in pigs using PK/PD modelling |
| S55 | Eşeklerde impaksiyon koliği risk faktörleri | Risk factors for impaction colic in donkeys |
| S56 | Avrupa'da evcil hayvanlarda zoonotik kene kaynaklı patojenlerin prevalansı | Prevalence of zoonotic tick-borne pathogens in domestic animals in Europe |
| S57 | Yerli tavuk ırklarında Mycoplasma synoviae epidemiyolojisi | Epidemiology of Mycoplasma synoviae in native breeder chickens |
| S58 | Kanatlılarda kısa zincirli yağ asitlerinin bağırsak sağlığına etkisi | Role of short-chain fatty acids such as butyrate in poultry gut health |
| S59 | DGAT1 geninin geviş getirenlerde süt ve et verimiyle ilişkisi | DGAT1 gene polymorphisms and milk fat and meat traits in ruminants |
| S60 | Köpek sahiplerinin kuduz aşısı yaptırma niyetini etkileyen faktörler | What influences dog owners' willingness to vaccinate their dogs against rabies? |

*Tablo E2. Makale bulma testinin soruları (60 soru). Her soru, koleksiyondan rastgele seçilen bir makalenin özetinden yazılmıştır; doğru cevap, o makaleden gelen bir paragraftır.*
