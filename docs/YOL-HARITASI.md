# Mozaik yol haritası

**Hedef:** İnsan beynini, tarama ya da beyin aktarımı olmadan, bilinen sinirbilim bulgularını bir araya getirerek neredeyse birebir simüle etmek. Her beyin bölgesi aynı repoda ayrı bir modül; modüller bilinen anatomik bağlantılarla tek sisteme bağlanır. Gerekirse deneme yanılma ve eğitimle ayar yapılır.

**Uzun vadeli yön (13 Aralık, Ekrem):** Beyin bir bebek gibi çevresinde duyduklarından dil öğrensin: konuştukça kelimeleri ve aralarındaki bağlantıları kavrasın ve buna göre büyüsün. Bir LLM'e benzer bir yeteneğe, ama metin yığınından değil insan beyninin temel hâlinden ve onun öğrenme kurallarıyla varmak. Bu, aşağıdaki "Dil hattı" bölümünde.

**Kullanım alanları:** karar ve ödül araştırması; insanlara sormadan piyasa araştırması yapan sanal tüketiciler; ileride tedavi araştırmaları için model (tıbbi iddia yok, araştırma aracı).

**Kural (13 Aralık'ta güncellendi, KARARLAR #87):** Hatlar paralel yürüyebilir, ama temel adımlar (aşağıdaki tabloda 1–6) bitmeden yeni bir hat main'e girmez. Her yeni bölge eklendiğinde bütün sistem bilinen bulgulara karşı yeniden test edilir ([DOGRULUK.md](DOGRULUK.md)). Eski kural ("her sürüm bitmeden diğerine geçilmez") paralel yürüyen dil, duygu ve tüketici hatlarıyla çelişiyordu.

**"Çalışıyor" ne demek:** [DOGRULUK.md](DOGRULUK.md) başındaki beş maddelik karne. Beşi de tutmadan Mozaik için "çalışıyor" denmez.

## Tek sıralı yol haritası

Bütün işler tek listede. Eski numaralar (V, T, H, D, E) "Kod" sütununda; ayrıntıları aşağıdaki bölümlerde. Durum 13 Aralık gecesi itibarıyla.

| Sıra | Adım | Kod | Durum | Önce bitmesi gereken | Başarı ölçütü |
|---|---|---|---|---|---|
| 1 | **Ölçüm düzeni:** ayrı rastgele akışlar, bulgu başına 12+ denek, %95 güven aralığı, ölçütler önceden dondurulmuş | T1 | Yapıldı (PR #6, 12 denek) | | Boş topluluk eklemek hiçbir bulguyu değiştirmez; her satırda denek sayısı ve aralık var |
| 2 | **10.000+ nöron ve büyütme kuralı:** girdi sayısı ölçekle artar, ağırlık gerçek girdi oranına bölünür, nörondan nöroya girdi farkı korunur, dinlenme hızı ve dalgalanma küçük ağa eşlenir | H1 | Kuruldu (PR #9, 10.950 nöron, 1,19 milyon sinaps); büyük ağda 9/17 ve 7/17 (küçük ağ 11/17; sabit hesap yoluyla), ölçüt henüz tutmuyor | 1 | 17 bulgunun ana ölçüleri küçük ve büyük ağda güven aralıkları içinde aynı |
| 3 | **Tek gelişim takvimi:** bebek, ergen, yetişkin aynı beynin takvimdeki anlık görüntüleri; beyin öğrendiklerini koruyarak büyüyebilir | H3 | Kuruldu (PR #9); sabit hesap yoluyla ayar grubunda 2/5, ayrı grupta 1/5 | 2 | Her evre kendi bulgusunu geçer (ergende uzun SSRT, zayıf sönme, güçlü ödül sinyali); farklar takvimden çıkar, elle verilmez |
| 3b | **Gelişim motoru:** sinapslar seyrek doğsun, etkinlikle kurulsun, bebeklikte aşırı üretilsin ve ergenliğe kadar budansın (aşağıdaki "Gelişim motoru" bölümü) | | Tasarım notu yazıldı (120. karar) | 3 | Sinaps yoğunluğu eğrisi: erken tepe, sonra budama; kritik dönem etkileri; tablo düşmez |
| 4 | **Kadın ve erkek, örtüşen dağılımlardan kişiler:** grup yalnız ortalamada farklı, kişiden kişiye fark daha büyük | H4 | Kuruldu (PR #9) | 2 | Modeldeki grup farkı yayımlanmış etki büyüklüğünü aşmaz; literatürde fark olmayan yerde model de fark üretmez |
| 5 | **Python ve telefon motoru eşitliği:** aynı tohumda iki motor; ileride sinapsları tarayıcıda aynı tohumdan üretmek (sayfa küçülür) | T2 | Sinaps listesi eşitliği sınanıyor; ateşleme eşitliği testi yok | 2 | Topluluk başına ateşleme farkı %5'in altında; 10 bin nöronlu sayfa 2 MB'ın altında |
| 6 | **Telefonda hız:** ayrı iş parçacığı veya WebAssembly; gerçek S25+'ta ölçüm | H2, T2 | Sayfa 3,3 MB; sunucuda tam ağ gerçek zamanın ~%56'sı, hafif ağ gerçek zamanlı; telefonda ölçülmedi | 5 | S25+'ta 1 saniyelik beyin zamanı 1 saniyeden kısa |
| 6b | **Korku sönmesini mekanizmayla kurmak:** beklenen şok gelmeyince VTA'da ateşlenen "rahatlama" dopamini (Salinas-Hernández 2018) IL ve BLA'daki sönme hücrelerinin öğrenmesini açar; eşik ya da hız ayarıyla değil | V4 | İlk yarısı yapıldı: sönme dopaminle açılıyor, şok dopamini düşürüyor; CI'da kalan korku iki grupta %85–87'den %36–37'ye indi, V4-01b kısmen (KARARLAR #88). İkinci yarı, rahatlama sinyalini üreten devre, planlandı | 2 | V4-01b büyük ağda iki grupta geçer, V4-01a bozulmaz; yeni ayarlı değer eklenmez; ardından evre ve cinsiyet korku bulguları yeniden ölçülür |
| 7 | **Dil ağını ana beyne bağlamak:** bugün ayrı olan 960 nöronluk dil ağı (PR #8) ana beynin işitme korteksi, hipokampus ve PFC'sine bağlanır; bebek evresinde eğitilir | D1 | Planlandı | 2, 3 | Dil bulguları ana beyinde de geçer; ödül, korku ve durma bulguları bozulmaz (karnenin "tek beyin" maddesi) |
| 8 | **Bağlantıları atlas verisinden almak** | T4 (V8) | Planlandı | 2 | Yolların en az %70'i veriden; ayarlı değer sayısı azalır |
| 9 | **Katmanlı korteks** | T5 | Planlandı | 8 | Katman başına dinlenme hızları makalenin 2 katı içinde |
| 10 | **Dil D2–D5:** kelime-nesne, sıra beklentisi, anlam bağları, basit söyleme | D2–D5 | D1 geçti (4/5), sonrası planlandı | 7 | Her adım kendi bebek bulgusuyla, iki dilde |
| 11 | **Duygu ve vicdan:** temel duygular, empati, haksızlığa tepki, ahlaki karar, kişilik ayarları | E1–E5, V11 | Korku çalışıyor. E1: hayal kırıklığı sinyali (lateral habenula) habenulaya yansıyan pallidumla yeniden kuruldu; E1-01 ve E1-02 iki grupta geçiyor (CI, PR #17). Ölçütün ikinci yarısı henüz tam tutmuyor: beklenti sınırı yeniden ayarlanınca V1-03 kaldıdan kısmene döndü, V1-02 geçiyor (KARARLAR #98); şoku haber veren ses habenulayı yanlış yönde değiştiriyor; sıra: önce sönmeyi rahatlama sinyaline dayandırmak (PR #11'deki devre henüz başaramadı), sonra EP'nin ceza ipucunu öğrenmesi (KARARLAR #99). E2: ağrı yolu, ön insula, ön singulat ve yüz ifadesi kanalı eklendi; başkasının ağrısına tepki kendi ağrısıyla birlikte yaşanarak öğreniliyor; ilk kişilik ayarı olarak empati sürgüsü var (KARARLAR #105, taslak PR) | 2, 4 | Her duygu ölçülebilir bir bulguyla; E1-01 ve E1-02 iki grupta geçer, V1-01–V1-07 bozulmaz |
| 12 | **Sentetik tüketici** | V12 | Planlandı | 11 | Kayıptan kaçınma ~2 kat, hiperbolik indirim, ayarsız gruplarda |
| 13 | **Eski 76 bulguyu biyolojik katmana taşımak, formül modelini dondurmak** | V1–V6 | Formül modeli main'de, 71/76 | 2 | Önce 40, sonra 60 bulgu; ayarlı değer / bulgu oranı 1'in altında |
| 14 | **Uyku ve uzun süreli öğrenme** (yetişkinin "yaşanmış" öğrenmesi için ön koşul) | V9 | Planlandı | 3 | Uykuda hafıza pekişmesi bulguları |
| 15 | **Kullanım katmanı:** telefondan "Deney çalıştır", doğruluk panosu, sürüm etiketleri | | Planlandı | 5 | |
| 16 | **Klinik araştırma modelleri** (tıbbi iddia yok) | V13 | Planlandı | 11 | |
| 17 | **Ölçek fazları F0–F5** (aşağıdaki "Ölçek fazları" bölümü) | V10 | F0 sürüyor | 5, 9 | Her faz, bir önceki fazın kapısı açılmadan başlamaz |
| 18 | **Kuzey yıldızı** | V14 | | hepsi | |

V5 (duyular) `v5-duyular` dalında dondurulmuş duruyor; görme ve işitme girdisi 7 ve 10'da gerekirse oradan alınır.

## Eski sürüm tablosu (tarihçe için korunuyor)

| Sürüm | Kapsam | Testler | Durum |
|---|---|---|---|
| V1 | **Ödül döngüsü:** VTA (dopamin = ödül tahmin hatası), striatum (seçim ve alışkanlık), prefrontal korteks (fren, ertelenmiş karar) | dopaminin ödülden ipucuna kayması, sönme, keşfet/sürdür dengesi, gecikmeli ödülü indirgeme | main'de (PR #1) |
| V2 | **Uyarılma ve dikkat:** locus coeruleus (noradrenalin), bazal önbeyin (asetilkolin), raphe (serotonin) | stres altında karar, dikkat dağılması, sabır | main'de (PR #2) |
| V3 | **Hafıza:** hipokampus (yeni anı, yer hücreleri), entorinal korteks, uzun süreli hafızaya aktarım | öğrenme eğrisi, unutma eğrisi, yer bulma | main'de (PR #3) |
| V4 | **Duygu:** amigdala, insula, anterior singulat, hipotalamus ve stres ekseni (kortizol) | korku koşullanması ve sönmesi, kayıptan kaçınma, çatışma algısı | main'de (PR #4) |
| V5 | **Duyular ve talamus:** talamus, görme korteksi (V1–V4 hiyerarşisi), işitme korteksi | basit nesne tanıma, dikkatle seçici algı | Donduruldu (`v5-duyular` dalında, silinmedi) |
| V6 | **Hareket:** motor korteks, tam bazal ganglion döngüleri, beyincik | tepki süresi, hareket öğrenme, hata düzeltme | |
| V7 | **Sivri nöronlara geçiş:** bölgelerin içi Izhikevich veya benzeri nöron modelleriyle yeniden kurulur; plastisite (STDP vb.) | davranış testlerinin hepsi hâlâ geçmeli | **Öne alındı (13 Aralık):** `biyolojik-katman` dalında bütün beyin iskeleti, bkz. [BIYOLOJIK.md](BIYOLOJIK.md) |
| V8 | **Bütün beyin bağlantı haritası:** halka açık atlaslardan bölgeler arası bağlantı güçleri, elle kurulan bağların yerine | beyin ritimleri (alfa, gama vb.) kendiliğinden ortaya çıkıyor mu | |
| V9 | **Uyku ve uzun süreli öğrenme:** uyku evreleri, hafızanın uykuda pekişmesi, günler boyu çalışan simülasyon | | |
| V10 | **Ölçek:** GPU ile milyonlarca nöron; Actions'ta çalışacak küçük sürüm ve büyük sürüm ayrımı | | |
| V11 | **Kişilik ve bireysel farklar:** parametrelerle farklı insanlar (risk sevgisi, dopamin duyarlılığı, sabır vb.); binlerce sanal kişi | | |
| V12 | **Sanal tüketici aracı:** fiyat, reklam ve ürün testleri için basit bir web ekranı; sonuçlar gerçek anket verisiyle karşılaştırılıp ayarlanır | | |
| V13 | **Klinik araştırma modelleri:** depresyon, DEHB, bağımlılık gibi durumlar parametre değişiklikleriyle; bilinen bulgularla karşılaştırma. Tıbbi iddia yok | | |
| V14 | **Kuzey yıldızı, neredeyse birebir:** bütün bölgeler, sivri nöronlar, gerçek bağlantı haritası ve öğrenme bir arada | doğruluk tablosundaki bulguların olabildiğince çoğu tek sistemde | |

## Ayrıntılar: büyük beyin, evreler, cinsiyet (H1–H5, 13 Aralık, Ekrem'in istekleri)

Ekrem: "nöron sayısı inanılmaz derecede az. en en en az 10.000 nöron olmalı. sinapslar da benzer şekilde"; bebek gibi eğitilebilen bölümün yanında birer ergen ve yetişkin beyin, her biri kadın ve erkek olarak. Bunlar sıranın başında; 12–20 denekle ölçme (T1) bunlarla birlikte yürür. Ayrı dalda (`buyuk-beyin`), taslak PR olarak; onaysız birleştirme yok.

| Adım | Kapsam | Ölçüt |
|---|---|---|
| H1 Ölçek | Beyin iskeleti en az 10.000 nörona çıkar (her topluluk aynı oranda büyür). Her nöronun aldığı bağlantı sayısı da artar; sinaps sayısı yüz binlerden milyona yaklaşır. Bağlantı ağırlıkları, bir nörona gelen toplam girdi aynı kalacak şekilde ölçeklenir. | 17 bulgu büyük ağda 12 denekle, iki grupta yeniden ölçülür; küçük ağdaki sonuçlarla karşılaştırma tabloda. Actions'ta tam ölçek. |
| H2 Canlı sayfa | Büyük ağ telefonda: simülasyon ayrı bir iş parçacığında (Web Worker) koşar, ekran donmaz; telefon yetişemezse sayfa yavaş çekimde çalıştığını yazar. | Sayfa boyutu ve 1 saniyelik beyin zamanının süresi ölçülüp yazılır. |
| H3 Yaşam evreleri | Bebek (eğitilebilir; dil hattı burada), ergen ve yetişkin. Tek bir gelişim takvimi var (`mozaik/bio/evreler.py`, TAKVIM): yaşa göre prefrontal kontrol, miyelinleşme, sinaps yoğunluğu, dopamin öğrenme sinyali ve plastisite. Bebek 1,5, ergen 15, yetişkin 30 yaştaki anlık görüntüsüdür; `yasa_gec` aynı beyni öğrendiklerini koruyarak büyütür. Evreler aynı beynin farklı olgunluk ayarlarıdır, elle verilmiş davranış değil: ergenlikte prefrontal kontrol yollarının olgunlaşması gecikir (Casey 2008; Gogtay 2004), ventral striatumun ödüle tepkisi artar (Galván 2006), miyelinleşme sürer (iletim gecikmeleri uzun; Paus 2005) ve sinaps budaması devam eder (Huttenlocher 1997). | Ergen ve yetişkin farkı bilinen bulgularla: ergende durdurma süresi daha uzun (Williams 1999), ödül tepkisi daha büyük (Galván 2006), akranlı/riskli seçimde daha çok risk (Steinberg 2008 ikili sistem). |
| H4 Kadın ve erkek | Ölçülen her denek, grubun dağılımından çekilen ayrı bir kişidir (kişiden kişiye fark grup farkından büyük; KARARLAR #87). Yalnızca yayımlanmış ve tekrarlanmış ortalama farklar: toplam beyin hacmi (erkekte ortalama ~%10 büyük; bölgesel farklar hacme göre düzeltilince çok küçülür, Marwha 2017; Eliot 2021), ergenliğin ve beyin olgunlaşmasının kızlarda 1–2 yıl erken başlaması (Lenroot 2007), östrojen ve progesteronun döngüsel değişimi ve bunun dopamin ile korku sönmesine etkisi (Milad 2010; Zeidan 2011), testosteron düzeyi. | Davranış farkı elle verilmez; ağdan çıkarsa ölçülür. İlk ölçülecek: korku sönmesinin hatırlanması yüksek östrojen döneminde daha iyi (Milad 2010). |
| H5 Canlı sayfada seçim | Evre (bebek, ergen, yetişkin) ve cinsiyet (kadın, erkek) seçilir; aynı görevde farklar canlı izlenir. | |

**Dürüst sınırlar:**
- 10.000 nöron hâlâ insan beyninin yaklaşık 9 milyonda biri. Ölçek büyüyünce sonuçlar daha az gürültülü olabilir, ama "daha insan" olmaz; davranışı belirleyen, nöron sayısından çok bağlantı ve öğrenme kurallarıdır.
- Kadın ve erkek beyinleri arasındaki ortalama farklar küçüktür ve dağılımlar büyük ölçüde örtüşür; tek tek beyinler çoğunlukla iki ucun özelliklerini karışık taşır (Joel 2015). Model kalıp yargı kodlamaz; yalnızca kaynağı gösterilen biyolojik parametreler değişir, davranış farkı çıkarsa ölçülür, çıkmazsa bu da yazılır.
- Gelişim bulguları çoğunlukla grup ortalamasıdır; bireyler arasındaki fark evreler arasındaki farktan büyük olabilir.

## Ayrıntılar: temeli sağlamlaştırma (bağımsız inceleme, 13 Aralık)

Proje dışından yapılan bir mühendislik incelemesinin önerdiği beş temel adım. Yeni hatlar (dil, duygu-vicdan, tüketici) durmaz, ama her yeni bulgu aşağıdaki sabitlenmiş ölçüm düzeniyle (çok denek, güven aralığı) ölçülür.

İncelemedeki sayıların bu oturumda kendi ölçümümle karşılaştırması: 3.650 nöron ve 133.650 sinapsla 2 saniyelik beyin zamanı 1,0 saniyede hesaplandı (incelemede 1,4 sn; makine farkı). Son tam CI çalıştırması 82 iş dakikası sürdü (doğruluk 53, biyolojik 28 dk; incelemede ~85). Biyolojik katmanın 17 bulgusu için 27 ayarlı değer var (incelemede ~30). İncelemedeki "24 KB sayfa" doğru değil: canlı sayfa 0,94 MB, dil ağıyla 1,7 MB.

| Adım | Ne yapılacak | Başarı ölçütü |
|---|---|---|
| T1 Sonuçları sabitlemek | Her topluluk ve yol, kendi adından türeyen ayrı bir rastgele sayı akışı kullanır. Bulgu başına en az 12–20 denek. Her sonuç %95 güven aralığıyla raporlanır; "geçti" kararı aralığın alt sınırına göre verilir. Ölçütler ayardan önce ayrı bir dosyada dondurulur, değişiklikleri KARARLAR'a gerekçeyle yazılır. | Ağa boş bir topluluk eklemek mevcut bulguların hiçbirinin sayısını değiştirmez. Her tablo satırında denek sayısı ve güven aralığı var. |
| T2 Motoru hızlandırmak, iki kopyayı eşitlemek | Denekler tek dizide paralel çalışır; sıcak döngüler hızlandırılır. CI'da aynı ağ Python ve JavaScript motorunda çalıştırılıp ateşleme hızları karşılaştırılır. | Denek başına en az 5 kat hız; biyolojik iş 3 kat denekle 15 dakikanın altında; iki motor arasındaki fark topluluk başına %5'in altında. |
| T3 CI'ı bütçeye sığdırmak | PR'da hızlı katman (birim testleri ve kısa duman testi); tam doğrulama gece bir kez veya etiketle; aynı daldaki eski çalıştırma yenisi başlayınca iptal; Actions dosyaları kısa saklanır, kalıcı sonuçlar sürüm dosyasına. | Aylık dakika planın altında; yükleme hatası sıfır; PR başına yeşil/kırmızı karar 10 dakikada. |
| T4 Bağlantıları atlas verisinden almak (V8'i öne çekmek) | Bölgeler arası güçler Allen fare bağlantı atlasından veya makak verisinden normalize edilir; lisans indirmeden önce [VERI.md](VERI.md)'ye yazılır. Mevcut bulgular yeniden ayarsız ölçülür. | Yolların en az %70'inin gücü veriden ve kaynaklı; ayarlı değer sayısı bugünkünden az; kaç bulgunun ayarsız korunduğu açıkça raporlanır. |
| T5 Korteksi katmanlı yapmak | PFC, duyu ve motor korteks küçültülmüş Potjans ve Diesmann (2014) mikro devresiyle (L2/3, L4, L5, L6) değiştirilir. İlk sınav ayarsız: katman başına dinlenme hızları ve düzensiz ateşleme. | Her katmanın dinlenme hızı makaledeki değerin 2 katı içinde; ateşleme aralıklarının değişkenlik katsayısı 0,7–1,2; uyaranla gama gücü artıyor. |

**Uzun vade (sırayla):**

6. **Eski 76 bulguyu biyolojik katmana taşımak:** önce 40, sonra 60 bulgu; ayarlı değer / bulgu oranı 1'in altında. Ardından formül modeli karşılaştırma modeli olarak dondurulur.
7. **Kullanım katmanı:** telefondan Actions'ta "Deney çalıştır" düğmesi (deney, denek sayısı, hasar, ilaç, kişilik seçenekleri), sanal denek grubu, doğruluk panosu, anlamlı sürüm etiketleri ve DEGISIKLIKLER.md.
8. **Bireysel farklar ve sanal tüketici:** kişilik parametrelerinin dağılımı; kayıptan kaçınma (~2 kat), hiperbolik indirim, riskten kaçınma ayarsız gruplarda. Gerçek piyasa iddiası için önce açık bir anket veri setiyle karşılaştırma.
9. **Duygu ve vicdan hattı:** aşağıdaki bölüm; her duygu ölçülebilir bir bulguyla tanımlanır, kaydırıcılar bu bulguların parametreleridir.
10. **Dil hattı D1–D3:** iki dilde ve bir yapay dilde aynı ayarla; çalışma belleği ve sıra beklentisi için Spaun/NEF tarzı yapılar (Eliasmith 2012) denenir.
11. **Ölçek:** telefonda WebAssembly veya WebGPU ile 20–50 bin nöron (gerçek cihazda ölçülmeden söz verilmez); Actions'ta 50–100 bin; milyonlarca nöron yalnızca ekran kartıyla ve isteğe bağlı.

## Duygu ve vicdan hattı

**Hedef (13 Aralık, Ekrem):** insan duygularını gerçekten simüle etmek; kişilik ayarlanabilsin, beyin gerekirse duygusuz, gerekirse vicdanlı olabilsin. Ekrem bunu genel yapay zekâya giden yolda önemli görüyor.

**Dürüst sınır:** simüle edilebilecek olan, duyguların ölçülebilir karşılıklarıdır (bölge tepkileri, seçimler). Ağın bir şey hissettiği iddia edilmez; sayfada ve belgelerde de böyle yazılır.

| Adım | Kapsam | Ölçülecek bulgu |
|---|---|---|
| E1 | Temel duygular: haz (ödül), hayal kırıklığı/öfke (beklenen ödülün gelmemesi), üzüntü (uzun süren ödülsüzlük), stres (HPA) | ödül yokluğunda habenula ve dopamin düşüşü (Matsumoto ve Hikosaka 2007); hayal kırıklığında tepki gücünün artması (Amsel 1958); süreğen stresle kortizol artışı |
| E2 | Başkasının acısına tepki: ön insula ve ACC'ye "başkasının acısı" girdisi | kendi acısı ile başkasının acısı aynı insula/ACC bölgesini etkinleştirir (Singer ve ark. 2004) |
| E3 | Haksızlığa tepki: ultimatom oyunu | düşük teklifleri yaklaşık yarı yarıya reddetme ve reddi önceden insula tepkisinin göstermesi (Sanfey ve ark. 2003) |
| E4 | Ahlaki karar: vmPFC ve amigdala | vmPFC hasarında kişisel ahlaki ikilemlerde faydacı seçimlerin artması (Koenigs ve ark. 2007) |
| E5 | Kişilik ayarları: amigdala/vmPFC tepkiselliği, oksitosin, serotonin | empati düşük ayarlanınca E2–E3 tepkilerinin azalması; serotonin düşürülünce haksız teklifi reddetmenin artması (Crockett ve ark. 2008) |

Canlı sayfada bir "Duygu" görünümü: bölgelerin etkinliğiyle o anki duygu durumu ve kişilik kaydırıcıları. İlk adımı "Uyaran ver" sekmesi (14 Aralık, KARARLAR #89): bir uyaran seçilir, bölgelerin ve dopamin, noradrenalin, serotonin, asetilkolin çekirdeklerinin tepkisi ve düz Türkçe okuması görünür. Her yeni duygu bulgusu geçtikçe bu sekmeye kendi uyaranıyla eklenir.

## Dil hattı (bebek gibi öğrenme)

Biyolojik katmanın üstüne kurulur; her adım bebek dil gelişimi bulgularıyla ölçülür ve kendi dalında, taslak PR olarak gelir.

**İlke: bir bebek kodluyoruz.** Ağın içine hiçbir dile özgü kural, sözlük, hece listesi ya da dil bilgisi gömülmez. Beyin ham harf (ileride ses) akışından kendisi öğrenir. Her adım en az iki gerçek dilde (Türkçe ve İngilizce) ve bir yapay dilde ölçülür; aynı ağ aynı ayarlarla hepsinde öğrenmeli. Bir dile göre ayar yapılırsa diğer dil ayrı sınama grubu sayılır.

| Adım | Kapsam | Ölçülecek bulgu |
|---|---|---|
| D1 ✅ ilk sürüm (4/5, [DIL.md](DIL.md)) | İşitme korteksi, Wernicke ve hipokampus toplulukları; boşluksuz harf/hece akışından kelime sınırlarını istatistikle bulma (her dilde) | Saffran, Aslin & Newport 1996: 8 aylık bebek 2 dakikalık akıştan sonra "kelime"yi "kelime parçası"ndan ayırır |
| D2 | Kelime ile nesneyi eşleme (görme veya basit nesne girdisiyle) | hızlı eşleme (Carey & Bartlett 1978); çapraz durum öğrenmesi (Smith & Yu 2008) |
| D3 | Kelime sırası beklentisi; Broca bölgesi; sıradaki kelimeyi tahmin | yapay dil bilgisi öğrenimi (Gómez & Gerken 1999); beklenmedik kelimede N400 benzeri tepki (Kutas & Hillyard 1980) |
| D4 | Kelime anlamları arasındaki bağlantılar; birlikte geçen kelimelerin yakınlaşması | anlamsal hazırlama (Meyer & Schvaneveldt 1971) |
| D5 | Basit söyleme: öğrendiği kelimelerden kısa diziler üretme | bebeklerde iki kelimelik dönem |

Canlı sayfada bir "Konuş" sekmesi: Ekrem yazar, beyin duyar; hangi kelimeleri ve bağlantıları öğrendiği gösterilir.

**Dürüst sınır:** Birkaç bin nöronlu bir ağdan sohbet düzeyinde anlama beklenmemeli. Bugünkü LLM'ler milyarlarca parametre ve trilyonlarca kelimeyle eğitiliyor; insan beyninde dil bölgeleri tek başına milyarlarca nöron. Hedef, bebek bulgularını aynı öğrenme kurallarıyla tekrar üretmek ve ölçek büyüdükçe (V10) yeteneğin büyüdüğünü göstermek.

## İlk somut kullanım: sentetik tüketici

V12'nin erken ve küçük hâli, biyolojik katmanın ödül ve karar döngüsünün üstünde: fiyatı, ödülü ve riski farklı seçenekler verilir, beyin öğrenerek seçer; seçim oranları ve hangi bölgelerin seçimi sürdüğü gösterilir. Bilinen davranış bulgularıyla ölçülür (kayıptan kaçınma, gecikmeli ödülde indirim, riskten kaçınma). Canlı sayfada bir sekme olur.

**Eski sıra notu (yerini en üstteki tek tabloya bıraktı):** en başta "Hemen şimdi" bölümü (H1–H5) ve onunla birlikte 12–20 denekle ölçme. Ardından: (1) açık depoya hazırlık (taslak PR #7), (2) sonuçları sabitlemek (T1), (3) motoru hızlandırmak ve CI bütçesi (T2–T3), (4) dil D1 ve Konuş sekmesi, (5) duygu ve vicdan hattı, (6) sentetik tüketici. Atlas bağlantıları (T4) ve katmanlı korteks (T5) bunların arasına girer. Gerekçe: yeni katmanların sonuçları ancak sabit bir ölçüm düzeninde anlamlı; dil, duygu-vicdan ve tüketici Ekrem'in açıkça istediği hatlar olduğu için dondurulmuyor.

## Ölçek planı

1. V1–V6: bölge düzeyinde basit (oran/algoritmik) modeller. Hızlı, her bulgu Actions'ta dakikalar içinde test edilir.
2. V7: bölgelerin içi sivri nöronlarla yeniden kurulur; dışarıya açılan arayüz (portlar) aynı kalır, böylece testler değişmeden çalışır.
3. V8–V10: gerçek bağlantı haritası ve milyonlarca nörona çıkış.

## Ölçek fazları

Ekrem'in sorusu üzerine yazıldı (16 Aralık): 86 milyar nörona giden yol kod değil, hesap gücü ve bağlantı verisi meselesi. Her faz, bir önceki fazın kapısı açılmadan başlamaz. Süreler kaba tahmindir, söz değildir.

| Faz | Ölçek | Nerede koşar | Kapı (bir sonrakine geçiş şartı) | Kaba tahmin |
|---|---|---|---|---|
| F0 | 10 bin nöron | GitHub Actions, şimdiki düzen | Tablo iki grupta da en az 20/26 | 1–2 hafta |
| F1 | 100 bin | Hızlandırılmış işlemci motoru; Mac ya da Colab | Bölgeler arası bağların çoğu açık atlas verisinden kuruluyor (8. adım) | 2–4 hafta |
| F2 | 1 milyon | Ekran kartı motoru, kayıt noktalarıyla uzun koşular | İşlemci ve ekran kartı aynı tohumda aynı sonucu veriyor | 1–2 ay |
| F3 | 10 milyon | Kiralık güçlü ekran kartı (bütçe kararı Ekrem'in) | F2'nin tablosu düşmemiş olmalı | — |
| F4 | 100 milyon | Ekran kartı kümesi | Üniversite ya da araştırma ortaklığı, ücretsiz hesap süresi | — |
| F5 | 86 milyar | Ulusal süper bilgisayar | Bugün bunu yapabilen bir ekip yok | — |

**Sayı kadar yoğunluk da büyümeli.** Şu an nöron başına yaklaşık 108 sinaps var; insanda binlerce. Gerçekçilik için bağ yoğunluğu da artmalı, bu da her fazın maliyetini büyütür.

## Gelişim motoru

**Ekrem'in itirazı (16 Aralık):** beyin hazır sinapslarla doğmuyor. Haklı; şu anki ağ, bütün bağları kurulmuş hâlde doğuyor ve ağırlıkların çoğu elle ayarlanıyor. Büyütmede bu, ayar yükünün ölçekle birlikte büyümesi demek.

**Yön.** Nöronlar doğuştan var ve kaba bölge haritası genetik olsun (8. adımdaki atlas verisi bunun kaynağı). Bölge içi ve bölgeler arası sinapslar ise seyrek başlasın; sonra:

- etkinliğe bağlı sinaps oluşumu (birlikte ateşleyen hücreler arasında yeni bağ),
- bebeklikte aşırı üretim, ergenliğe kadar budama ("kullan ya da kaybet"),
- kritik dönemler: belli pencerelerde öğrenme hızlı, sonra yavaş,
- geç olgunlaşan prefrontal korteks.

**Ölçüt yine bilinen bulgular:** sinaps yoğunluğu eğrisinin erken tepe yapıp sonra budanması (Huttenlocher), kritik dönem etkileri ve mevcut tablonun düşmemesi.

**Amaç:** elle ayarlanan ağırlıkları kurallarla değiştirmek. Önce kısa bir tasarım notu KARARLAR'a, sonra küçük ölçekte deneme; varsayılan yapı bayrakla birebir aynı kalsın.
