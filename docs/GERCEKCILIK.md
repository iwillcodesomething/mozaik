# Mozaik ne kadar gerçekçi? Dürüst değerlendirme

*13 Aralık 2026. V4 sonrası, biyolojik katmana başlamadan önce yazıldı.*

## Kısa cevap

- **Bugünkü Mozaik nöron simüle etmiyor.** Her bölge, o bölgenin yaptığı düşünülen işi birkaç formülle yapan küçük bir programdır. Örneğin VTA'nın tamamı 6 sayıdan oluşuyor. Davranış bulgularını (76 bulgudan 71'i) bu formüller üretiyor, nöronlar değil.
- **"Neredeyse birebir insan beyni" bugün dünyada kimsenin yapabildiği bir şey değil.** İnsan beyninin sinaps düzeyinde bağlantı haritası yok; olsaydı bile hesaplamak dünyanın en büyük bilgisayarlarını aşar.
- **"En temel hâliyle bütün bir beyin" ise yapılabilir ve sıradaki adım bu.** Bütün ana bölgeler, gerçekten ateşleyen küçük nöron toplulukları olarak, bilinen anatomik bağlantılarla birbirine bağlanacak. Dopamin, sinapslarda öğrenme kuralı olarak çalışacak. Davranış formülden değil bu ağdan çıkacak. GitHub Actions'ta yaklaşık 10-50 bin nöronluk bir beyin çalıştırılabilir (aşağıda ölçüm var).

## 1. Bugünkü Mozaik ne?

V1–V4'teki 15 bölgenin her biri bir "algoritma modeli". Bölgenin girdisi, çıktısı ve bilinen işlevi doğru; içinde nöron, zar gerilimi, ateşleme yok.

| Bölge | İçinde ne var | Sayı adedi | Nöron |
|---|---|---|---|
| VTA | ödül tahmin hatası formülü (TD hatası) | 6 | yok |
| Striatum | özellik → değer ağırlıkları, seçim formülü (softmax) | ~3.600 | yok |
| PFC | birkaç durum değişkeni (fren, amaç değeri, dikkat) | 21 | yok |
| Locus coeruleus, raphe, bazal önbeyin | her biri tek bir "salgı düzeyi" | 1-10 | yok |
| Hipokampus, neokorteks | olay belleği matrisleri | 640-715 bin | yok |
| Amigdala, vmPFC | korku ve sönme ağırlıkları | ~3.000 | yok |
| Hipotalamus | CRH → ACTH → kortizol, üç zaman sabiti | 19 | yok |
| ACC, insula | çatışma, şaşırma, kayıp sinyalleri | 1-13 | yok |

- Toplam yaklaşık 1,4 milyon sayı var; bunların neredeyse hepsi iki bellek matrisi. Gerisi birkaç bin sayı.
- Bölgeler arası 87 yol var; hepsi kaynakçalı ama ağırlıklar elle seçildi, atlas verisinden gelmiyor.
- Nöromodülatörler (dopamin, noradrenalin, serotonin, asetilkolin) birer "derişim" sayısı.

**Gerçekten simüle ettiği:** bölgelerin hesaplama düzeyindeki işi (ödül tahmin hatası, alışkanlık, korku öğrenme ve sönme, bellek pekişmesi, stres hormonu eğrisi) ve bunların davranışa yansıması: hasar, ilaç ve stres deneylerinin yönü ve büyüklüğü.

**Simüle etmediği:**
- nöronlar, ateşleme, beyin ritimleri (alfa, gama), hücre tipleri;
- sinaps düzeyinde öğrenme (formüller "ağırlık" güncelliyor ama sinaps yok);
- gerçek bağlantı haritası ve bölgelerin gerçek büyüklük oranları;
- duyular ve hareket (girdiler görevden doğrudan veriliyor, V5'te başlamıştı);
- beden, gelişim, uyku evrelerinin fizyolojisi.

Bu yaklaşım bilimde yaygındır ve bulguların mantığını sınamak için işe yarar. Ama "beyin simülasyonu" demek abartı olur: daha doğru adı "beyin bölgelerinin işlevsel modeli".

## 2. Bilimde bugün ulaşılan en gerçekçi düzey

| Proje | Ne yaptı | Ölçek | Neyle çalıştı |
|---|---|---|---|
| Blue Brain (EPFL, Markram ve ark. 2015) | sıçan somatosensori korteksinden bir mikro devre; her nöron dallı, biyofiziksel ayrıntıda | ~31 bin nöron, ~37 milyon sinaps; sonraki çalışmalarda milyonlarca nöron | süper bilgisayar |
| Allen Enstitüsü (Billeh ve ark. 2020) | fare görme korteksi (V1), gerçek ölçümlerle ayarlı | ~230 bin nöron | yüksek başarımlı küme |
| Potjans & Diesmann 2014 | 1 mm² korteks, 8 hücre topluluğu, ölçülmüş bağlantı olasılıkları | 77 bin nöron, ~300 milyon sinaps | iş istasyonu; GPU'da gerçek zamanlı |
| Spaun (Eliasmith ve ark. 2012) | göz, korteks, bazal ganglion, motor; 8 bilişsel görevi yapan ateşleyen ağ | 2,5 milyon nöron (Spaun 2.0: 6,6 milyon) | 1 saniyesi saatler sürüyordu |
| The Virtual Brain | bütün insan beyni, her bölge bir "nöral kütle" denklemi, bağlantılar MR'dan | ~100-1000 bölge, nöron yok | dizüstü bilgisayar |
| K bilgisayarı (Kunkel ve ark. 2014) | rastgele bağlı dev ağ, işlev yok | 1,7 milyar nöron, 10 trilyon sinaps; 1 saniyesi 40 dakika | 82.944 işlemci |
| FlyWire (2024) + Shiu ve ark. 2024 | sirke sineği beyninin bütün bağlantı haritası ve ondan kurulan ateşleyen model | ~140 bin nöron, ~50 milyon sinaps | iş istasyonu |

Karşılaştırma için insan beyni: yaklaşık 86 milyar nöron, 10¹⁴–10¹⁵ sinaps (Azevedo ve ark. 2009).

Buradan çıkanlar:
1. **Bütün bir beynin nöron düzeyinde ve gerçek bağlantılarla simülasyonu bugün yalnızca sinekte var.** İnsanın, hatta farenin bütün bağlantı haritası yok.
2. **Ayrıntılı modeller hep küçük bir parça.** Bütün beyin modelleri ise ya nöronsuz (TVB) ya da çok kaba (Spaun).
3. **Bizim hedefimize en yakın örnek Spaun:** bütün ana parçaları kaba ateşleyen topluluklar olarak bağlayıp görev yaptırmak.

## 3. Ekrem'in sorusu: niye kodlanamasın?

Temel hâli kodlanabilir; plan da bu. Kodlanamayan şey "birebir" olan:

- **Bağlantı haritası bilinmiyor.** Bölgeden bölgeye yaklaşık bağlantılar biliniyor (hangi bölge hangisine, kabaca ne güçte). Hangi nöronun hangisine bağlandığı insanda bilinmiyor; bunu bilmeden "birebir" olmaz.
- **Hesap gücü yetmez.** 86 milyar nöronun yüzde biri bile bir süper bilgisayarda saniyesi 40 dakika sürdü.
- **Nöronların ayarları bilinmiyor.** Yüzlerce hücre tipinin çoğunun parametreleri ölçülmemiş.

Ama Ekrem'in dediği doğru: bölgelerin yaklaşık nasıl çalıştığı ve birbirine nasıl bağlandığı biliniyor. Bu bilgiyle **her bölgeyi küçük bir nöron topluluğu olarak kurup bağlamak**, sonra davranışın bu ağdan çıkıp çıkmadığını bilinen bulgularla sınamak mümkün. Bu, bugünkü modelden çok daha "beyin" olur: kararlar ve öğrenme formülden değil, nöronların ateşlemesinden çıkar.

## 4. GitHub Actions'ta neye ulaşabiliriz?

**Sınırlar:**
- Özel repoda standart Linux makinesi: 2 işlemci çekirdeği, 7 GB bellek, ekran kartı yok.
- Bir iş en fazla 6 saat sürebilir.
- Aylık ücretsiz dakika sınırlı (ücretsiz planda 2.000 dakika); 13 Aralık'ta depolama kotası da doldu.

**Ölçüm** (kendi saf NumPy kodumuz, Izhikevich nöronları, nöron başına 100 sinaps, ortalama ateşleme ~2 Hz, tek çekirdek):

| Nöron | Sinaps | 1 saniyelik beyin etkinliği |
|---|---|---|
| 1.000 | 100 bin | 0,25 saniye |
| 10.000 | 1 milyon | 0,85 saniye |
| 100.000 | 10 milyon | 8 saniye |

Öğrenme kuralı eklenince süre yaklaşık 2-3 katına çıkar. Buna göre ulaşılabilir düzey şu:

- **Bütün beyin iskeleti:** yaklaşık 25 bölge, her biri 200–3.000 ateşleyen nöronluk bir topluluk; toplam 10–50 bin nöron, 1–5 milyon sinaps. Her model nöron, gerçek beyindeki birkaç milyon nöronun temsilcisi.
- **Hız:** bir görevin 1 saniyesi yaklaşık 1–5 saniyede hesaplanır. 200 denemelik bir öğrenme görevi, sanal kişi başına birkaç dakika sürer.
- **Sınır:** 100 bin nöronun üstü Actions'ta doğrulama için fazla yavaş. Daha büyük ölçek (milyonlarca nöron) ancak ekran kartı veya daha güçlü makine ile mümkün; bu yol haritasında V10'da duruyor ve ücretli olabilir.

## 5. Yeni yön: biyolojik katman

**İlke: önce genişlik, sonra derinlik.** Önce bütün ana bölgeler kaba ama gerçek nöronlarla, uçtan uca çalışan tek bir beyin olarak kurulacak. Sonra bölgeler tek tek ayrıntılandırılacak.

1. **Nöron ve sinaps.** Izhikevich nöronları (hücre tipine göre: düzenli ateşleyen, hızlı ateşleyen, patlamalı, dopamin nöronu gibi), iletkenlik temelli sinapslar (AMPA, NMDA, GABA), iletim gecikmeleri. Kendi NumPy kodumuz; çalışma zamanında dış API yok.
2. **Bölgeler.** Talamus ve duyu korteksleri, PFC, motor korteks, bazal ganglionlar (striatum D1/D2, GPe, GPi/SNr, STN), VTA/SNc, hipokampus, amigdala, hipotalamus, beyincik, beyin sapı çekirdekleri (LC, raphe, bazal önbeyin). Her biri birkaç hücre topluluğu.
3. **Bağlantılar.** Hangi bölgenin hangisine bağlandığı anatomi kaynaklarından, kaynakçalı. Bağlantı güçleri için halka açık atlas verisi (ör. Allen fare beyni bağlantı atlası) kullanılacak. Her veri setinin lisansı indirmeden önce okunup `docs/VERI.md`'ye yazılacak. Kabul edilmesi gereken bir sözleşme (ör. insan bağlantı projesi verisi) varsa önce Ekrem'e sorulacak.
4. **Öğrenme.** Dopaminle ayarlı STDP (üç faktörlü kural; Izhikevich 2007). Ödül, dopamin nöronlarının ateşlemesini değiştirir; dopamin de sinapslardaki "iz"i kalıcı değişikliğe çevirir. Seçim, bazal ganglion çıkışının talamus ve motor korteksi serbest bırakmasıyla yapılır.
5. **Ölçüt aynı.** Mevcut 76 bulgu ölçüt olarak kalır; ayar grubu / ayrı grup kuralı aynen geçerli. İlk sınav: ödül döngüsü (VTA–striatum–PFC) ateşleyen ağda yeniden kurulup V1 bulguları üretiliyor mu? Sonuç, tutmayanlar dahil, açıkça raporlanacak.
6. **Canlı deneme sayfası.** Küçük bir ateşleyen beyin JavaScript'e taşınıp telefonda çalışacak. Ekrem ona görev verecek (iki makineden birini seçme, korku koşullanması), nöronların ateşlemesini ve kararlarını anında izleyecek.

Eski algoritma modeli silinmiyor. Biyolojik katmanın her bölgesi, aynı bulgularda eski modelle karşılaştırılacak.
