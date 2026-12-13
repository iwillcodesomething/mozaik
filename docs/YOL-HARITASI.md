# Mozaik yol haritası

**Hedef:** İnsan beynini, tarama ya da beyin aktarımı olmadan, bilinen sinirbilim bulgularını bir araya getirerek neredeyse birebir simüle etmek. Her beyin bölgesi aynı repoda ayrı bir modül; modüller bilinen anatomik bağlantılarla tek sisteme bağlanır. Gerekirse deneme yanılma ve eğitimle ayar yapılır.

**Uzun vadeli yön (13 Aralık, Ekrem):** Beyin bir bebek gibi çevresinde duyduklarından dil öğrensin: konuştukça kelimeleri ve aralarındaki bağlantıları kavrasın ve buna göre büyüsün. Bir LLM'e benzer bir yeteneğe, ama metin yığınından değil insan beyninin temel hâlinden ve onun öğrenme kurallarıyla varmak. Bu, aşağıdaki "Dil hattı" bölümünde.

**Kullanım alanları:** karar ve ödül araştırması; insanlara sormadan piyasa araştırması yapan sanal tüketiciler; ileride tedavi araştırmaları için model (tıbbi iddia yok, araştırma aracı).

**Kural:** Her sürüm bitmeden diğerine geçilmez. Her yeni bölge eklendiğinde bütün sistem bilinen bulgulara karşı yeniden test edilir ([DOGRULUK.md](DOGRULUK.md)). Önceden geçen bir bulgu geçmez olursa CI kırmızı olur.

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

## Dil hattı (bebek gibi öğrenme)

Biyolojik katmanın üstüne kurulur; her adım bebek dil gelişimi bulgularıyla ölçülür ve kendi dalında, taslak PR olarak gelir.

**İlke: bir bebek kodluyoruz.** Ağın içine hiçbir dile özgü kural, sözlük, hece listesi ya da dil bilgisi gömülmez. Beyin ham harf (ileride ses) akışından kendisi öğrenir. Her adım en az iki gerçek dilde (Türkçe ve İngilizce) ve bir yapay dilde ölçülür; aynı ağ aynı ayarlarla hepsinde öğrenmeli. Bir dile göre ayar yapılırsa diğer dil ayrı sınama grubu sayılır.

| Adım | Kapsam | Ölçülecek bulgu |
|---|---|---|
| D1 | İşitme korteksi, Wernicke ve hipokampus toplulukları; boşluksuz harf/hece akışından kelime sınırlarını istatistikle bulma (her dilde) | Saffran, Aslin & Newport 1996: 8 aylık bebek 2 dakikalık akıştan sonra "kelime"yi "kelime parçası"ndan ayırır |
| D2 | Kelime ile nesneyi eşleme (görme veya basit nesne girdisiyle) | hızlı eşleme (Carey & Bartlett 1978); çapraz durum öğrenmesi (Smith & Yu 2008) |
| D3 | Kelime sırası beklentisi; Broca bölgesi; sıradaki kelimeyi tahmin | yapay dil bilgisi öğrenimi (Gómez & Gerken 1999); beklenmedik kelimede N400 benzeri tepki (Kutas & Hillyard 1980) |
| D4 | Kelime anlamları arasındaki bağlantılar; birlikte geçen kelimelerin yakınlaşması | anlamsal hazırlama (Meyer & Schvaneveldt 1971) |
| D5 | Basit söyleme: öğrendiği kelimelerden kısa diziler üretme | bebeklerde iki kelimelik dönem |

Canlı sayfada bir "Konuş" sekmesi: Ekrem yazar, beyin duyar; hangi kelimeleri ve bağlantıları öğrendiği gösterilir.

**Dürüst sınır:** Birkaç bin nöronlu bir ağdan sohbet düzeyinde anlama beklenmemeli. Bugünkü LLM'ler milyarlarca parametre ve trilyonlarca kelimeyle eğitiliyor; insan beyninde dil bölgeleri tek başına milyarlarca nöron. Hedef, bebek bulgularını aynı öğrenme kurallarıyla tekrar üretmek ve ölçek büyüdükçe (V10) yeteneğin büyüdüğünü göstermek.

## İlk somut kullanım: sentetik tüketici

V12'nin erken ve küçük hâli, biyolojik katmanın ödül ve karar döngüsünün üstünde: fiyatı, ödülü ve riski farklı seçenekler verilir, beyin öğrenerek seçer; seçim oranları ve hangi bölgelerin seçimi sürdüğü gösterilir. Bilinen davranış bulgularıyla ölçülür (kayıptan kaçınma, gecikmeli ödülde indirim, riskten kaçınma). Canlı sayfada bir sekme olur.

**Sıra (13 Aralık kararı):** önce biyolojik katmandaki durma görevi bitirilir; sonra dil hattının D1 adımı; sonra sentetik tüketici; ipucu tepkisinin büyümesi ve kalan bölgeler bunların arasında sürer. Gerekçe: dil Ekrem'in ana yönü ve hiçbir şeye bağlı değil; sentetik tüketici ödül döngüsünün gerçekçiliğine (ipucu tepkisi, risk) bağlı.

## Ölçek planı

1. V1–V6: bölge düzeyinde basit (oran/algoritmik) modeller. Hızlı, her bulgu Actions'ta dakikalar içinde test edilir.
2. V7: bölgelerin içi sivri nöronlarla yeniden kurulur; dışarıya açılan arayüz (portlar) aynı kalır, böylece testler değişmeden çalışır.
3. V8–V10: gerçek bağlantı haritası ve milyonlarca nörona çıkış.
