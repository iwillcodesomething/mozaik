# Doğruluk tablosu

Doğruluk her zaman **"kaç bilinen bulguyu tekrar üretiyor"** ile ölçülür. Tablo `python -m mozaik.validation --update-docs` ile üretilir; GitHub Actions her çalıştırmada aynı testleri baştan koşar, tabloyu iş özetine yazar ve grafikleri **mozaik-rapor** dosyası olarak yükler.

**Durumlar:** ✅ GEÇTİ · 🟡 KISMEN (yön doğru, ölçüt tam tutmadı) · ❌ KALDI · ⬜ DENENMEDİ (sonraki sürümün hedefi)

**"Nasıl" sütunu (dürüstlük için):**
- *kendiliğinden*: mekanizmadan kendiliğinden çıkıyor, bu test için hiçbir şey ayarlanmadı
- *ayarlandı*: parametre bu hedefi tutturmak için seçildi
- *tasarımla*: mekanizmanın tanımında zaten var (yine de bütün sistemde çalıştığı test ediliyor)

## "Çalışıyor" karnesi

Mozaik için "çalışıyor" ancak beş madde de tuttuğunda denir (KARARLAR #87). Her madde ölçülebilir; durumu her önemli değişiklikte burada güncellenir.

| # | Madde | Ölçüt | Bugün (13 Aralık gecesi) |
|---|---|---|---|
| 1 | Tek beyin | Ödül, korku, durma ve dil bulguları aynı ağda, aynı ayarlarla ölçülür | ❌ Dil ayrı 960 nöronluk ağda (PR #8). Bağlama planı yol haritasında 7. adım |
| 2 | Yeterli denek, güven aralığı | Bulgu başına en az 12 denek; "geçti" kararı %95 aralığın alt sınırına göre; ölçütler ölçümden önce `mozaik/bio/olcutler.py` içinde dondurulmuş | ✅ Biyolojik katmanda 12 denek ve aralık var |
| 3 | Ayarsız grupta tutma | Ayarlanan her değer `holdout.py`'de; ayarda hiç kullanılmamış tohumlarla ayrıca ölçülür ve iki grupta da geçen sayılır; ileride ayarda kullanılmamış bir görev çeşitlemesi de | 🟡 Ayrı tohum grubu var (küçük ağ 11/17, büyük ağ 9/17 ayar ve 7/17 ayrı grupta; sabit hesap yoluyla, KARARLAR #90); görev çeşitlemesi yok. Ayarlı değer / bulgu oranı 27/17, hedef 1'in altı |
| 4 | Python ve telefon motoru aynı | CI'da aynı tohumla iki motor 1 saniye çalışır, topluluk başına ateşleme farkı %5'in altında | 🟡 Sinaps listesinin birebir aynı olduğu sınanıyor; ateşleme karşılaştırması henüz yok |
| 5 | Telefonda gerçek zaman | Canlı sayfa Galaxy S25+'ta 1 saniyelik beyin zamanını 1 saniyeden kısa sürede hesaplar, gerçek cihazda ölçülmüş | ❌ Ölçülmedi. Sunucuda tam ağ (10.950 nöron) gerçek zamanın yaklaşık %56'sı, hafif ağ gerçek zamanlı |

**Gerileme kuralı:** `docs/dogruluk.json` içinde geçtiği kayıtlı bir bulgu sonraki bir değişiklikte geçmezse CI kırmızı olur.

Bulgu adına dokununca grafiği açılır.

<!-- DOGRULUK-TABLOSU:BASLA -->
**Toplam: denenen 76 bulgunun 71 tanesi geçti (listedeki 78 bulgunun 71 tanesi).**

| Sürüm | Geçti | Kısmen | Kaldı | Denenmedi |
|---|---|---|---|---|
| V1 | 23 | 0 | 0 | 0 |
| V6 | 0 | 0 | 0 | 1 |
| V11 | 0 | 0 | 0 | 1 |
| V2 | 12 | 0 | 1 | 0 |
| V3 | 12 | 2 | 2 | 0 |
| V4 | 24 | 0 | 0 | 0 |

**Ayarla tutturulan 20 bulgunun 19 tanesi, ayarlamada hiç kullanılmamış ayrı grupta da geçti.** Ayrı grup: aynı deney, bütün rastgele tohumlar 1000003 kaydırılmış (yeni sanal kişiler, yeni deneme sıraları, yeni gürültü). Ayarlanan parametreler aşağıda. Bunlardan 5 tanesinin deneyinde rastlantı yok; ayrı grup onlar için aynı sonucu verir ve bağımsız bir sınama sayılmaz.

| Kod | Bulgu | Kaynak | Durum | Ölçülen | Ölçüt | Nasıl | Ayrı grup |
|---|---|---|---|---|---|---|---|
| V1-01 | [Beklenmedik ödülde dopamin patlaması](rapor/V1-01.png) | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | ödülde +15.0 Hz | ödülde taban çizgisinin en az 5 Hz üstü | tasarımla | - |
| V1-02 | [Dopamin tepkisinin ödülden ipucuna kayması](rapor/V1-02.png) | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | başta ipucu 0.0/ödül 15.0 Hz; sonda ipucu 11.1/ödül 0.0 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | kendiliğinden | - |
| V1-03 | Tamamen beklenen ödüle tepki yok | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | +0.00 Hz | eğitimden sonra ödüldeki tepki \|x\| < 1 Hz | kendiliğinden | - |
| V1-04 | [Beklenen ödül gelmezse tam beklenen anda düşüş](rapor/V1-04.png) | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | en düşük nokta ödül anında (-5.0 Hz) | düşüş beklenen ödül anında ve en az 2 Hz | kendiliğinden | - |
| V1-05 | [Ödül olasılığına göre ölçeklenme](rapor/V1-05.png) | Fiorillo, Tobler & Schultz 2003 | ✅ GEÇTİ | ipucu: 0.0, 3.2, 5.7, 8.2, 11.1 \| ödül: 10.8, 7.3, 4.0, 0.0 | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır | kendiliğinden | - |
| V1-06 | Olumsuz hatanın ateşlemede daha dar aralıkta kodlanması | Bayer & Glimcher 2005 | ✅ GEÇTİ | +1 hata: +15.0 Hz, -1 hata: -5.0 Hz (oran 3.0) | olumlu tepki aralığı olumsuzun en az 2 katı | tasarımla | - |
| V1-07 | [Sönme: ödül kesilince ipucu tepkisi ve değer söner](rapor/V1-07.png) | Pavlov 1927; Pan ve ark. 2008 | ✅ GEÇTİ | ipucu tepkisi 11.1 → 0.0 Hz; ilk denemede ödül anında -5.0 Hz | 150 denemede ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında düşüş olur | kendiliğinden | - |
| V1-08 | [Engelleme (blocking)](rapor/V1-08.png) | Kamin 1969; Waelti, Dickinson & Schultz 2001 | ✅ GEÇTİ | engellenen 0.00 Hz, kontrol 5.54 Hz | engellenen ipucunun tepkisi kontrolün yarısından az | kendiliğinden | - |
| V1-09 | [İki seçenekli görevde iyi seçeneği öğrenme](rapor/V1-09.png) | Sutton & Barto 1998; Daw ve ark. 2006 | ✅ GEÇTİ | son 20 denemede %94 | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | kendiliğinden | - |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | Cools ve ark. 2002 | ✅ GEÇTİ | değişimden hemen sonra %9, 80 deneme sonra %90 | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 | kendiliğinden | - |
| V1-11 | Kazanınca aynı seçimde kalma, kaybedince kalmaktan daha sık | Worthy ve ark. 2013 | ✅ GEÇTİ | kazan-kal %86, kaybet-kal %69 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | kendiliğinden | - |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | Worthy ve ark. 2013; den Ouden ve ark. 2013 | ✅ GEÇTİ | kaybet-değiştir %31 | insanlarda yaklaşık %30-60 | ayarlandı | ✅ GEÇTİ: kaybet-değiştir %31 (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V1-13 | Deneyim arttıkça keşif azalır | Daw ve ark. 2006 | ✅ GEÇTİ | ilk 20 denemede değiştirme %31, 80-100 arası %9 | baştaki değiştirme oranı en az 10 puan yüksek | kendiliğinden | - |
| V1-14 | [Dopamin yüksekken ödülden, düşükken cezadan daha iyi öğrenme](rapor/V1-14.png) | Frank, Seeberger & O'Reilly 2004 | ✅ GEÇTİ | yüksek: A-seç 0.96, B-kaçın 0.77; normal: A-seç 0.92, B-kaçın 0.82; düşük: A-seç 0.80, B-kaçın 0.89 | yüksek dopaminde A-seç > B-kaçın, düşük dopaminde B-kaçın > A-seç | tasarımla | ✅ GEÇTİ: yüksek: A-seç 0.95, B-kaçın 0.78; normal: A-seç 0.91, B-kaçın 0.82; düşük: A-seç 0.81, B-kaçın 0.89 |
| V1-15 | [Kısa eğitimde amaca yönelik, uzun eğitimde alışkanlık davranışı](rapor/V1-15.png) | Adams 1982; Tricomi, Balleine & O'Doherty 2009 | ✅ GEÇTİ | kısa eğitim: doyulan/değerli oranı 0.61; uzun eğitim: doyulan/değerli oranı 0.95 | kısa eğitimde oran < 0.7, uzun eğitimde > 0.85 | ayarlandı | ✅ GEÇTİ: kısa eğitim: doyulan/değerli oranı 0.60; uzun eğitim: doyulan/değerli oranı 0.92 |
| V1-16 | [Gecikmeli ödül hiperbolik biçimde indirgenir](rapor/V1-16.png) | Mazur 1987; Kirby 1997 | ✅ GEÇTİ | hiperbolik R²=0.935, üstel R²=0.781 | hiperbolik uyum üstelden iyi ve R² > 0.85 | tasarımla | - |
| V1-17 | Ortak gecikme eklenince tercih tersine döner | Ainslie 1975; Kirby & Herrnstein 1995 | ✅ GEÇTİ | bugün 80 / 30 gün sonra 100: büyük-geç %32; 90 gün sonra 80 / 120 gün sonra 100: büyük-geç %67 | yakın çiftte küçük-erken, uzak çiftte büyük-geç tercih edilir | kendiliğinden | - |
| V1-18 | Lateral PFC zayıflayınca seçim dürtüselleşir | Figner ve ark. 2010; McClure ve ark. 2004 | ✅ GEÇTİ | k: 0.0085 → 0.0145 | PFC gücü yarıya inince k en az %30 artar | kendiliğinden | - |
| V1-19 | İndirgeme katsayısı insan aralığında | Kirby, Petry & Bickel 1999 | ✅ GEÇTİ | k = 0.0085/gün | sağlıklı yetişkinlerde büyük miktarlar için ~0.002-0.05/gün | ayarlandı | ✅ GEÇTİ: k = 0.0085/gün (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V1-20 | [Dur sinyali geciktikçe durabilme azalır](rapor/V1-20.png) | Logan & Cowan 1984 | ✅ GEÇTİ | p(tepki): 0.01, 0.19, 0.58, 0.84, 0.94 | gecikmeyle artar (en az 0.5 puan) | kendiliğinden | - |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | Logan & Cowan 1984 | ✅ GEÇTİ | durdurulamayan 486 ms, normal 531 ms | durdurulamayan tepki süresi < normal tepki süresi | kendiliğinden | - |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | Verbruggen ve ark. 2019 | ✅ GEÇTİ | SSRT = 232 ms | sağlıklı yetişkinlerde ~150-300 ms | ayarlandı | ✅ GEÇTİ: SSRT = 231 ms |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | Aron ve ark. 2003 | ✅ GEÇTİ | SSRT 232 → 355 ms | rIFG gücü azalınca SSRT en az 20 ms uzar | kendiliğinden | - |
| V6-01 | Uzaktaki ödüle yaklaşırken dopamin rampası | Howe ve ark. 2013 | ⬜ DENENMEDİ |  |  | - | - |
| V11-01 | Büyüklük etkisi: büyük ödüller daha az indirgenir | Green, Myerson & McFadden 1997 | ⬜ DENENMEDİ |  |  | - | - |
| V2-01 | [Uyarlanır kazanç: ortam değişince tonik noradrenalin yükselir, uyum sağlanınca düşer](rapor/V2-01.png) | Aston-Jones & Cohen 2005 | ✅ GEÇTİ | değişimden önce 0.10, hemen sonra 0.43, 80 deneme sonra 0.13 | değişimden sonraki 20 denemede önceki 20'nin en az 1,5 katı; sonra yeniden düşer | kendiliğinden | - |
| V2-05 | [Keşif seçimlerinden önce tonik noradrenalin daha yüksek](rapor/V2-05.png) | Jepma & Nieuwenhuis 2011 | ✅ GEÇTİ | keşif öncesi 0.395, sürdür öncesi 0.116 | keşif öncesi en az %20 yüksek | tasarımla | - |
| V2-14 | [Sabitlenmiş locus coeruleus tersine çevirmeye uyumu yavaşlatır](rapor/V2-14.png) | Yu & Dayan 2005; Jepma ve ark. 2016 | ✅ GEÇTİ | değişimden sonraki 40 denemede iyi seçenek: normal LC %33, sabit LC %19 | normal LC en az 3 puan daha hızlı uyum sağlar | kendiliğinden | - |
| V2-13 | [Beklenmedik sonuca fazik LC yanıtı; beklenen ödüle yanıt zayıflar](rapor/V2-13.png) | Bouret & Sara 2004; Preuschoff ve ark. 2011 | ✅ GEÇTİ | ilk ödüller 5.3 Hz, öğrenilmiş 1.5 Hz, gelmeyen ödül 6.6 Hz | beklenmedik ödül ve beklenmedik yokluk, öğrenilmiş ödülün en az 1,5 katı | tasarımla | - |
| V2-07 | [Noradrenalin ile prefrontal kontrol arasında ters U (Yerkes-Dodson)](rapor/V2-07.png) | Arnsten 2009; Yerkes & Dodson 1908 | ✅ GEÇTİ | SSRT: düşük (LC hasarı) 401 ms, normal 232 ms, orta artış (atomoksetin) 220 ms, yüksek (stres) 461 ms | hem çok düşük hem çok yüksek noradrenalinde SSRT, en iyi düzeyden en az 20 ms uzun | tasarımla | - |
| V2-08 | Noradrenalin geri alım engelleyici (atomoksetin) durdurmayı hızlandırır, normal tepki hızını değiştirmez | Chamberlain ve ark. 2006 | ✅ GEÇTİ | SSRT 232 → 220 ms; normal tepki 531 → 531 ms | SSRT en az 10 ms kısalır, normal tepki süresi 20 ms'den az değişir | ayarlandı | ✅ GEÇTİ: SSRT 231 → 200 ms; normal tepki 530 → 529 ms |
| V2-04 | [Stres altında amaca yönelik davranıştan alışkanlığa kayış](rapor/V2-04.png) | Schwabe & Wolf 2009, 2010 | ❌ KALDI | kontrol: doyulan/değerli oranı 0.61, değerliye basma %57; stres: doyulan/değerli oranı 0.90, değerliye basma %50 | stres oranı en az 0,2 artırır; değerli yiyeceğe basma %50'nin üstünde kalır | ayarlandı | ✅ GEÇTİ: kontrol: doyulan/değerli oranı 0.60, değerliye basma %62; stres: doyulan/değerli oranı 0.90, değerliye basma %54 |
| V2-06 | [Serotonin azalınca gecikmeli ödül daha dik indirgenir](rapor/V2-06.png) | Schweighofer ve ark. 2008 | ✅ GEÇTİ | k: 0.0085 → 0.0136 | serotonin azalınca k en az %30 artar | tasarımla | - |
| V2-03 | [Serotonin nöronları uyarılınca gecikmeli ödül için daha uzun beklenir](rapor/V2-03.png) | Miyazaki ve ark. 2014, 2018 | ✅ GEÇTİ | ödül gelmeyen denemelerde bekleme 7.3 → 8.6 s; ödüllü denemelerde ödüle kadar bekleme %100 / %100 | uyarım bekleme süresini en az 0,5 s uzatır; ödüllü denemelerin %90'ından fazlasında ödüle kadar beklenir | tasarımla | - |
| V2-09 | [Sinyal süresi uzadıkça fark etme artar](rapor/V2-09.png) | McGaughy & Sarter 1995 | ✅ GEÇTİ | isabet: 25 ms %39, 50 ms %90, 500 ms %100; yanlış alarm %10 | isabet süreyle artar; yanlış alarm %30'un altında | kendiliğinden | ✅ GEÇTİ: isabet: 25 ms %40, 50 ms %89, 500 ms %100; yanlış alarm %9 |
| V2-10 | Dikkat dağıtıcı fark etmeyi azaltır | McGaughy & Sarter 1995; St. Peters ve ark. 2011 | ✅ GEÇTİ | ortalama isabet %76 → %71; yanlış alarm %10 → %18 | dikkat dağıtıcı ortalama isabeti en az 5 puan düşürür | tasarımla | ✅ GEÇTİ: ortalama isabet %77 → %71; yanlış alarm %9 → %15 |
| V2-11 | Bazal önbeyin kolinerjik hasarı isabeti düşürür, doğru reddi korur | McGaughy, Kaiser & Sarter 1996 | ✅ GEÇTİ | ortalama isabet %76 → %44; yanlış alarm %10 → %10 | isabet en az 20 puan düşer; yanlış alarm 10 puandan az değişir | kendiliğinden | ✅ GEÇTİ: ortalama isabet %77 → %44; yanlış alarm %9 → %9 |
| V2-12 | Dikkat dağıtıcı varken kortikal asetilkolin artar | St. Peters ve ark. 2011; Sarter, Gehring & Kozak 2006 | ✅ GEÇTİ | asetilkolin düzeyi 1.50 → 1.80 (normal dinlenme = 1) | dikkat dağıtıcıyla en az %10 artar | tasarımla | - |
| V3-01 | [Sönmeden sonra yeniden öğrenme ilk öğrenmeden hızlıdır (savings)](rapor/V3-01.png) | Napier, Macrae & Kehoe 1992; Bouton 2004 | ✅ GEÇTİ | 0,35 düzeyine ilk öğrenmede 16.0, yeniden öğrenmede 2.0 deneme | yeniden öğrenme, ilk öğrenmenin yarısından az deneme sürer | kendiliğinden | - |
| V3-02 | [Sönmeden sonra zaman geçince tepkinin kendiliğinden geri dönmesi](rapor/V3-02.png) | Pavlov 1927; Rescorla 2004 | ✅ GEÇTİ | tepki: hemen 0.10, 1 gün 0.18, 7 gün 0.21 (öğrenme sonu 0.54) | 7 gün sonra tepki, hemen test edilene göre en az 0,05 yüksek; tam geri dönmez | kendiliğinden | - |
| V3-03 | [Bağlam değişince sönmüş tepkinin geri gelmesi (ABA yenilenme)](rapor/V3-03.png) | Bouton & Bolles 1979; Bouton 2004 | ✅ GEÇTİ | A'da test 0.40, B'de test 0.09 (sönme sonu 0.09) | öğrenme bağlamına (A) dönünce tepki, sönme bağlamındakinden en az 0,1 yüksek | kendiliğinden | - |
| V3-09 | [Hipokampus baskılanınca bağlam yenilenmesi kaybolur](rapor/V3-09.png) | Corcoran & Maren 2001; Ji & Maren 2005 | ✅ GEÇTİ | baskılı: A'da test 0.15 (sönme sonu 0.18); normal: 0.40 | baskılıda test tepkisi sönme sonundan en fazla 0,05 yüksek ve normalden en az 0,1 düşük | kendiliğinden | - |
| V3-05 | [Yer hücreleri: çoğu hücrenin ortamda tek bir ateşleme alanı vardır](rapor/V3-05.png) | O'Keefe & Dostrovsky 1971; Wilson & McNaughton 1993 | ✅ GEÇTİ | yer hücrelerinin %99'i tek alanlı (ortanca alan 0.06 m²); küçük üç modüldeki grid hücrelerinin %100'i üç ve daha çok alanlı | yer hücrelerinin %60'tan fazlası tek alanlı; girdi veren küçük üç modüldeki grid hücrelerinin %90'dan fazlası çok alanlı (büyük modüllerin aralığı havuzdan geniş) | ayarlandı | ✅ GEÇTİ: yer hücrelerinin %100'i tek alanlı (ortanca alan 0.06 m²); küçük üç modüldeki grid hücrelerinin %100'i üç ve daha çok alanlı |
| V3-06 | [Grid hücreleri: altıgen düzende çok alan, modüller arası aralık oranı ~1,4](rapor/V3-06.png) | Hafting ve ark. 2005; Stensola ve ark. 2012 | ✅ GEÇTİ | modül aralıkları 0.35, 0.50, 0.71, 1.00, 1.42, 2.02 m (oran 1.42) | ardışık modül aralıkları oranı 1,3-1,5; en küçük modülde hücrelerin %90'ından fazlası 6+ alanlı | tasarımla | - |
| V3-07 | [Su labirentinde gizli platformun yerini öğrenme](rapor/V3-07.png) | Morris 1984 | ✅ GEÇTİ | bulma süresi 1. gün 36 s, 5. gün 20 s; sınamada hedef çeyrekte %57 | 5. gün süre 1. günün %60'ından az; sınamada hedef çeyrekte %35'ten fazla (şans %25). Yön doğru ama süre %80'in altında kalırsa KISMEN | ayarlandı | ✅ GEÇTİ: bulma süresi 1. gün 40 s, 5. gün 20 s; sınamada hedef çeyrekte %37 |
| V3-08 | [Hipokampus lezyonu su labirentinde yer öğrenmeyi bozar](rapor/V3-08.png) | Morris ve ark. 1982 | ✅ GEÇTİ | 5. gün: lezyonlu 38 s, normal 20 s; sınamada hedef çeyrekte lezyonlu %25 | lezyonlunun 5. gün süresi normalin 1,5 katından fazla; hedef çeyrek tercihi yok (< %35) | kendiliğinden | - |
| V3-04 | [Unutma eğrisi: hızlı başlayıp yavaşlayan unutma (kuvvet yasası)](rapor/V3-04.png) | Ebbinghaus 1885; Wixted & Ebbesen 1991; Murre & Dros 2015 | 🟡 KISMEN | hatırlama: 0.33 sa 0.84, 1 sa 0.85, 8.8 sa 0.80, 24 sa 0.76, 48 sa 0.58, 144 sa 0.25, 744 sa 0.15; kuvvet R²=0.67, üstel R²=0.95; kaybın %12'i ilk gün | eğri sürekli düşer, kuvvet yasası üstelden iyi uyar, 31 günde ilk değerin yarısının altına iner ama sıfıra inmez; biçim tutmazsa KISMEN | ayarlandı | 🟡 KISMEN: hatırlama: 0.33 sa 0.83, 1 sa 0.82, 8.8 sa 0.78, 24 sa 0.73, 48 sa 0.60, 144 sa 0.22, 744 sa 0.11; kuvvet R²=0.66, üstel R²=0.97; kaybın %15'i ilk gün |
| V3-11 | [Unutulmuş bir listeyi yeniden öğrenmek yeni bir listeden kolaydır](rapor/V3-11.png) | Ebbinghaus 1885; Nelson 1978 | 🟡 KISMEN | tek zayıf tekrardan sonra: eski liste 0.32, yeni liste 0.21 | eski liste yeni listeden iki standart hatadan (0.11) fazla daha iyi; fark küçükse KISMEN | kendiliğinden | - |
| V3-10 | [Öğrenme eğrisi: tekrarla artan, giderek yavaşlayan kazanç](rapor/V3-10.png) | Ebbinghaus 1885; Newell & Rosenbloom 1981 | ✅ GEÇTİ | tekrar başına hatırlama: 0.37, 0.59, 0.67, 0.73, 0.78, 0.78 | eğri düşmeden artar, son değer ilkinden en az 0,3 yüksek, kazanç sonlara doğru küçülür | kendiliğinden | - |
| V3-12 | [Öğrendikten sonra uyumak, aynı süre uyanık kalmaktan daha iyi korur](rapor/V3-12.png) | Jenkins & Dallenbach 1924; Gais, Lucas & Born 2006 | ✅ GEÇTİ | uyku sonrası 0.76, uyanıklık sonrası 0.68 | uyku sonrası en az 0,05 daha iyi | kendiliğinden | - |
| V3-13 | [Hipokampus hasarında eski anılar yenilerden iyi korunur (Ribot gradyanı)](rapor/V3-13.png) | Ribot 1881; Scoville & Milner 1957; Squire & Alvarez 1995 | ✅ GEÇTİ | hasarlı: 7 gün 0.24, 1 gün 0.22, 1 saat 0.00; sağlam: 7 gün 0.24, 1 gün 0.37, 1 saat 0.65 | hasarlıda 7 gün önceki liste 1 saat öncekinden en az 0,05 iyi; 1 saat önceki neredeyse tamamen kayıp (< 0,1) | kendiliğinden | - |
| V3-14 | [Hipokampus hasarında yeni olay öğrenilemez, alışkanlık öğrenmesi sürer](rapor/V3-14.png) | Scoville & Milner 1957; Knowlton, Mangels & Squire 1996 | ✅ GEÇTİ | kelime çifti: sağlam 0.72, hasarlı 0.00; iyi seçenek: sağlam %97, hasarlı %97 | hasarlıda yeni çift hatırlama < 0,1; seçim öğrenmesi %75 üstü ve sağlamdan farkı 10 puandan az | kendiliğinden | - |
| V3-15 | [Aralıklı tekrar, toplu tekrardan daha kalıcıdır](rapor/V3-15.png) | Ebbinghaus 1885; Cepeda ve ark. 2006 | ❌ KALDI | toplu 0.28, aralıklı 0.27 | aralıklı tekrar en az 0,05 daha iyi | kendiliğinden | - |
| V3-16 | [Uykuda asetilkolin yükselirse olay belleğinin pekişmesi bozulur](rapor/V3-16.png) | Gais & Born 2004; Hasselmo 1999 | ❌ KALDI | ertesi sabah: plasebo 0.72, fizostigmin 0.72; 6 gün sonra: plasebo 0.35, fizostigmin 0.32 | ertesi sabah plasebo en az 0,05 daha iyi (Gais & Born'un ölçtüğü an); yalnızca 6 gün sonra fark varsa KISMEN | kendiliğinden | - |
| V4-01 | [Korku koşullanması ve sönmesi](rapor/V4-01.png) | LeDoux 2000; Milad & Quirk 2002 | ✅ GEÇTİ | öğrenme sonu donma %81; sönmenin ilk denemesi %96, son denemeleri %1 | 8 ses-şok eşleşmesinden sonra donma %60'tan fazla; şoksuz seslerle öğrenme sonunun beşte birinin altına iner | ayarlandı | ✅ GEÇTİ: öğrenme sonu donma %81; sönmenin ilk denemesi %96, son denemeleri %1 (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V4-06 | [Korkuda bağlam yenilenmesi: sönme başka kafeste olunca korku geri gelir](rapor/V4-06.png) | Bouton & Bolles 1979; Bouton 2004 | ✅ GEÇTİ | donma: A'da test %100, B'de test %27 | öğrenme kafesine (A) dönünce donma, sönme kafesindekinden en az 15 puan yüksek | kendiliğinden | - |
| V4-07 | [Hipokampus baskılanınca korku yenilenmesi kaybolur](rapor/V4-07.png) | Corcoran & Maren 2001; Hobin, Ji & Maren 2006 | ✅ GEÇTİ | baskılı: A'da test %35, B'de test %35; normal A'da test %100 | baskılıda A ile B testi arasındaki fark 10 puandan az ve A testi normalden en az 15 puan düşük | kendiliğinden | - |
| V4-09 | [IL (vmPFC) lezyonu: sönme oturumda olur ama ertesi gün hatırlanmaz](rapor/V4-09.png) | Quirk, Russo, Barron & Lebron 2000; Milad & Quirk 2002 | ✅ GEÇTİ | lezyonlu: sönme %96 → %30, ertesi gün %82; normal ertesi gün %36 | lezyonluda donma oturum içinde yarıdan fazla azalır, ertesi gün normalden en az 20 puan yüksektir | kendiliğinden | - |
| V4-11 | [Korkuda kendiliğinden geri dönüş: sönmeden sonra zaman geçince korku kısmen döner](rapor/V4-11.png) | Pavlov 1927; Quirk 2002; Rescorla 2004 | ✅ GEÇTİ | donma: hemen (2 dk) %1, 1 gün %36, 7 gün %36 (öğrenme sonu %81) | 7 gün sonra donma, hemen test edilene göre en az 10 puan yüksek ve öğrenme sonunun altında | kendiliğinden | - |
| V4-08 | [Yeniden başlatma: sönmeden sonra habersiz şoklar korkuyu geri getirir (aynı kafeste)](rapor/V4-08.png) | Rescorla & Heth 1975; Bouton & Bolles 1979 | ✅ GEÇTİ | donma: şok A'da %100, şok B'de %36, şok yok %36 | test kafesinde verilen şoklar donmayı şoksuza göre en az 20 puan artırır; başka kafeste verilen şoklar artırmaz (en az 20 puan daha düşük) | kendiliğinden | - |
| V4-04 | [Korkuda engelleme: önceden şoku haber veren ses, yeni sesin öğrenilmesini engeller](rapor/V4-04.png) | Kamin 1969 | ✅ GEÇTİ | Y'ye donma: engelleme %12, kontrol %39 | engelleme grubunda Y'ye donma kontrolün yarısından az | kendiliğinden | - |
| V4-05 | [Şok şiddeti arttıkça koşullanmış korku artar](rapor/V4-05.png) | Annau & Kamin 1961 | ✅ GEÇTİ | donma: şiddet 0.3: %17, şiddet 0.6: %34, şiddet 1: %56 | şiddet arttıkça donma sürekli artar; en güçlü şokta en zayıfın iki katından fazla | kendiliğinden | - |
| V4-10 | [Hipokampus lezyonu bağlam korkusunu bozar, sese korku kalır](rapor/V4-10.png) | Phillips & LeDoux 1992; Kim & Fanselow 1992 | ✅ GEÇTİ | sese: normal %56, lezyonlu %55; kafese: normal %37, lezyonlu %0 | lezyonlularda sese donma normale yakın (fark %15'ten az), kafese donma normalin %30'unun altında; normalde kafese donma %15'ten fazla | kendiliğinden | - |
| V4-12 | [Amigdala/hipokampus çift ayrışması: korku tepkisi ile 'ne olduğunu bilme' ayrı](rapor/V4-12.png) | Bechara ve ark. 1995 | ✅ GEÇTİ | normal: tepki %55, hatırlama %100; amigdala lezyonu: tepki %0, hatırlama %100; hipokampus lezyonu: tepki %55, hatırlama %0 | amigdala lezyonunda tepki normalin %20'sinin altında ama hatırlama korunur (%70+); hipokampus lezyonunda tepki korunur (%70+), hatırlama %30'un altında | kendiliğinden | - |
| V4-13 | [Duygusal olaylar zamanla nötrlerden daha iyi hatırlanır](rapor/V4-13.png) | LaBar & Phelps 1998; Cahill & McGaugh 1998 | ✅ GEÇTİ | 30 dk: duygusal %79, nötr %85; 1 hafta: duygusal %28, nötr %8 | bir hafta sonra duygusal olanlar en az 10 puan önde ve bu fark hemen testtekinden en az 10 puan büyük | ayarlandı | ✅ GEÇTİ: 30 dk: duygusal %69, nötr %84; 1 hafta: duygusal %32, nötr %11 |
| V4-14 | [Propranolol ve amigdala hasarı duygusal bellek üstünlüğünü kaldırır](rapor/V4-14.png) | Cahill, Prins, Weber & McGaugh 1994; Cahill ve ark. 1995 | ✅ GEÇTİ | 1 haftada duygusal-nötr farkı: plasebo +20 puan, propranolol -1 puan, amigdala lezyonu -5 puan | propranolol ve amigdala lezyonunda fark 5 puanın altında; plaseboda 10 puandan fazla | kendiliğinden | - |
| V4-02 | [Kayıptan kaçınma: kayıp, aynı büyüklükteki kazancın yaklaşık 2 katı ağır gelir](rapor/V4-02.png) | Kahneman & Tversky 1979; Tom ve ark. 2007 | ✅ GEÇTİ | ortanca λ = 2.05 (kişiler arası 1.59-2.77) | %50 kazan/kaybet kumarlarında kabul kararlarından kestirilen λ 1,5-2,5 arası (Tom ve ark.: ortanca ~2) | tasarımla | - |
| V4-15 | [Amigdala hasarı kayıptan kaçınmayı ortadan kaldırır](rapor/V4-15.png) | De Martino, Camerer & Adolphs 2010 | ✅ GEÇTİ | ortanca λ: amigdala lezyonu 1.04, normal 2.05 | lezyonlularda λ 1,4'ün altında ve normalden en az 0,4 düşük | tasarımla | - |
| V4-16 | [Propranolol (beta-bloker) kayıptan kaçınmayı azaltır](rapor/V4-16.png) | Sokol-Hessner ve ark. 2015 | ✅ GEÇTİ | ortanca λ: propranolol 1.04, plasebo 2.05 | propranololde λ plasebodan en az 0,3 düşük | tasarımla | - |
| V4-03 | [Uzun ufukta daha çok yönlü keşif (az bilinen seçeneği deneme)](rapor/V4-03.png) | Wilson, Geana, White, Ludvig & Cohen 2014 | ✅ GEÇTİ | bilgi primi: ufuk 1'de +0.6, ufuk 6'da +2.8 puan (fark 2.2); seçim keskinliği ufuk 1: 0.13, ufuk 6: 0.13 | uzun ufukta az bilinen seçenek en az 2 puan daha değerli; kısa ufukta prim 2 puandan küçük (Wilson ve ark.: ufuk 6'da birkaç puan) | tasarımla | - |
| V4-17 | [Flanker etkisi: uyumsuz yan oklar tepkiyi yavaşlatır, hatayı ve ACC çatışmasını artırır](rapor/V4-17.png) | Eriksen & Eriksen 1974; Botvinick ve ark. 2001; van Veen & Carter 2002 | ✅ GEÇTİ | tepki süresi uyumlu 490 ms, uyumsuz 598 ms; hata %0.5 / %11.2; ACC çatışması 0.025 / 0.060 | uyumsuzda tepki 30-150 ms yavaş, hata en az 3 puan fazla, çatışma 1,5 katından büyük; yalnız yön doğruysa KISMEN | ayarlandı | ✅ GEÇTİ: tepki süresi uyumlu 489 ms, uyumsuz 602 ms; hata %0.6 / %9.6; ACC çatışması 0.023 / 0.061 |
| V4-18 | [Gratton etkisi: uyumsuz denemeden sonra flanker etkisi küçülür](rapor/V4-18.png) | Gratton, Coles & Donchin 1992; Botvinick ve ark. 2001 | ✅ GEÇTİ | flanker etkisi: uyumlu sonrası 118 ms, uyumsuz sonrası 97 ms | uyumsuz denemeden sonra etki en az 10 ms küçük | ayarlandı | ✅ GEÇTİ: flanker etkisi: uyumlu sonrası 123 ms, uyumsuz sonrası 104 ms |
| V4-19 | [Hatadan sonra yavaşlama](rapor/V4-19.png) | Rabbitt 1966; Yeung, Botvinick & Cohen 2004 | ✅ GEÇTİ | doğrudan sonra 539 ms, hatadan sonra 593 ms (95 hata sonrası deneme) | hatadan sonraki doğru tepkiler en az 20 ms yavaş (en az 20 örnek) | ayarlandı | ✅ GEÇTİ: doğrudan sonra 543 ms, hatadan sonra 576 ms (82 hata sonrası deneme) |
| V4-20 | [Kısa bir stresten sonra kortizol 20-40 dakikada tepe yapar, ~1-2 saatte iner](rapor/V4-20.png) | Dickerson & Kemeny 2004; Kirschbaum ve ark. 1993 | ✅ GEÇTİ | tepe 36. dakikada, başlangıcın 1.9 katı; 120. dakikada artışın %15'i kalıyor | tepe 20-40. dakikada, en az 1,5 kat artış, 2 saatte artışın %30'undan azı kalır | tasarımla | - |
| V4-21 | [Kortizolün günlük ritmi: uyanmadan önce tepe, gece yarısı en düşük](rapor/V4-21.png) | Weitzman ve ark. 1971 | ✅ GEÇTİ | tepe saat 8:00, en düşük saat 21:00, oran 4.4 | tepe 06-09 arası, en düşük 21-02 arası, tepe en düşüğün 3 katından fazla | tasarımla | - |
| V4-22 | [Deksametazon baskılama testi: gece verilen deksametazon sabah kortizolünü bastırır](rapor/V4-22.png) | Carroll ve ark. 1981 | ✅ GEÇTİ | sabah kortizolü ilaçsız düzeyin %29'i | deksametazondan sonra sabah kortizolü ilaçsız düzeyin %35'inin altında (sağlıklı kişilerde baskılanır) | ayarlandı | ✅ GEÇTİ: sabah kortizolü ilaçsız düzeyin %29'i (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V4-23 | [Hipokampus hasarı stresten sonra kortizolü daha yüksek ve uzun tutar](rapor/V4-23.png) | Herman ve ark. 1995; Jacobson & Sapolsky 1991 | ✅ GEÇTİ | lezyonlu/normal kortizol oranı: 60. dk 1.15, 90. dk 1.14; tepe 1.14; yarıya inme 103 / 100 dk | lezyonlularda stresten sonraki 60. ve 90. dakikada kortizol en az %10 yüksek | ayarlandı | ✅ GEÇTİ: lezyonlu/normal kortizol oranı: 60. dk 1.15, 90. dk 1.14; tepe 1.14; yarıya inme 103 / 100 dk (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V4-24 | [Amigdala hasarı psikolojik strese kortizol yanıtını küçültür](rapor/V4-24.png) | Feldman, Conforti, Itzik & Weidenfeld 1994; Herman ve ark. 2005 | ✅ GEÇTİ | kortizol artışı: normal 0.59, amigdala lezyonu -0.00 | lezyonlularda artış normalin yarısından az | kendiliğinden | - |

**Ayarla seçilen parametreler** (her biri bir sonucu tutturmak için seçildi; bulguları ayrı grupta yeniden doğrulanır):

| Parametre | Değer | Yer | Bulgular | Sürüm |
|---|---|---|---|---|
| `da_learning_gain` | 1,5 | striatum | V1-14 | V1 |
| `habit_trials` | 120 | striatum | V1-15 | V1 |
| `limbic_rate_mean` | 0,05/gün | striatum | V1-19 | V1 |
| `stop_ramp` | 5,5/s | pfc (rIFG) | V1-22 | V1 |
| `utility_gain, max_utility_drive` | 3; 1,0 | locus_coeruleus | V1-12, V1-15 | V2 |
| `ne_opt` | 1,4 | pfc | V2-08 | V2 |
| `stres düzeyi (görev)` | 1,0 | tasks/choice | V2-04 | V2 |
| `detect_threshold, signal_gain` | 5; 2,5 (kabaca sıçan verisi) | pfc, sensory | V2-09, V2-10, V2-11 | V2 |
| `place_threshold, n_modules` | 0,35; 6 | hippocampus, entorhinal | V3-05 | V3 |
| `alpha_nav` | 5 | striatum | V3-07 | V3 |
| `eps_h, cascade, replay_salience, n_replay, bg_sd` | 0,015; 1/10/100 sa; 1; 340; 0,5 | hippocampus, tasks/memory | V3-04 | V3 |
| `alpha_fear, alpha_short, context_gain; alpha_ext` | 0,2; 0,15; 0,2; 0,05 | amygdala; vmpfc | V4-01 | V4 |
| `mod_gain, capture_late` | 6; 0 | hippocampus | V4-13 | V4 |
| `att_bias, att_gain; control_gain, control_memory; fl_drive, fl_noise, fl_focus_tau` | 0,5; 2; 30; 0; 6; 1,0; 0,15 s | pfc; acc; striatum | V4-17, V4-18, V4-19 | V4 |
| `fb_pvn, fb_pit` | 0,85; 0,5 | hypothalamus | V4-22 | V4 |
| `hpa_gain` | 0,6 | hippocampus | V4-23 | V4 |

**Açıklamalar:**

- **V1-12**: V1'de %21 ile kalmıştı (model fazla ısrarcıydı). V2'de kayıp sürprizi locus coeruleus'u uyarıyor, yükselen noradrenalin bir sonraki seçimde kazancı düşürüyor. LC parametreleri bu aralığa girecek biçimde seçildi.
- **V1-15**: Alışkanlığa geçiş hızı (habit_trials) bu bulguya göre seçildi.
- **V1-16**: Biçim, striatumdaki farklı indirgeme hızlarına sahip birimler topluluğundan geliyor (Tanaka ve ark. 2004).
- **V2-01**: LC, sonuç sürprizinin hızlı ortalamasını yavaş ortalamasıyla karşılaştırıyor (Yu & Dayan 2005).
- **V2-05**: Yüksek noradrenalinin seçim kazancını düşürmesi modele konuldu; ölçülen, bunun davranışta görünmesi.
- **V2-13**: LC işaretsiz sürprizle (|tahmin hatası|) sürülüyor; bu V2'de VTA'dan kısayolla geliyor.
- **V2-07**: Ters U biçimi prefrontal modele doğrudan konuldu; burada sınanan, durdurma davranışına doğru yansıması.
- **V2-08**: Ters U'nun tepe noktası (ne_opt=1,4) bu bulguyu verecek biçimde normalin biraz üstüne kondu.
- **V2-04**: Mekanizma: stres LC üzerinden noradrenalini yükseltiyor; bu prefrontal amaç değerlerini zayıflatıyor ve seçim kazancını düşürüyor. Yalnız test sırasındaki stres modellendi (Schwabe & Wolf 2010); eğitim öncesi stres (2009) henüz modelde etkisiz. Stres düzeyi 1 seçildi; 1,5'te seçim kazancı o kadar düşüyor ki değerli yiyeceğe basma da %49'a iniyordu. V3'te striatumun girdisi hipokampustan gelmeye başlayınca stresli değerli basma %52'den %50'ye indi ve bulgu sınırın altında kaldı; fark, 30 kişi × 10 test denemesinin ölçüm gürültüsü (±3 puan) kadar. Eşik yeniden ayarlanmadı. Ayarlamada hiç kullanılmamış ayrı grupta stresli değerli basma %54 ve bulgu geçiyor; bu da farkın gürültüden geldiğini gösteriyor.
- **V2-06**: İnsan verisi karışık: Schweighofer ve ark. 2008 etki buldu, Crockett ve ark. 2010 bulamadı. Model, serotoninin gecikmeleri kısa hissettirdiği varsayımını kullanıyor (Doya 2002).
- **V2-03**: Serotoninin 'ödül gelecek' önsel inancını artırdığı varsayımı (Miyazaki ve ark. 2018) modele konuldu.
- **V2-09**: Eşik ve sinyal kazancı, kabaca sıçan verisine (kısa sinyalde düşük, uzunda yüksek isabet) benzeyecek biçimde seçildi. Uzun sinyalde isabet %100'e dayanıyor; sıçanlarda yaklaşık %85-90.
- **V2-10**: Dikkat dağıtıcının hedefle işlem kaynağı için yarışması (bölücü normalleştirme) modele konuldu.
- **V2-12**: Prefrontal korteksin dikkat dağıtıcı varken bazal önbeyinden daha çok asetilkolin istemesi modele konuldu ('dikkat çabası').
- **V3-01**: Sönme eski bağı silmez: hipokampus sönmeyi yeni bir 'durum' olarak ayırır; ödül geri gelince eski durum yeniden seçilir.
- **V3-02**: Sönme durumunun yakınlık üstünlüğü zamanla azalır (kuvvet yasası, Anderson & Schooler 1991); eski durum yeniden pay alır.
- **V3-09**: Kaynaklarda tartışmalı: bazı lezyon çalışmaları (Wilson ve ark. 1995) yenilenmeyi korunmuş buldu; burada Corcoran & Maren'in geçici baskılama sonucu hedef alındı.
- **V3-05**: Ateşleme eşiği tek alan ile alan genişliği dengelensin diye seçildi (ayarlandı). Tek alan, farklı aralıklı grid modüllerinin yalnızca bir noktada üst üste binmesinden doğuyor (Solstad ve ark. 2006).
- **V3-06**: Grid deseni yapı gereği üç düzlem dalgasının toplamı olarak yazıldı; nasıl ortaya çıktığı sivri nöron aşamasına (V6) kaldı.
- **V3-07**: Yer hücreleri striatumdaki eleştirmen ve yön seçiciye girdi veriyor; dopamin hatası ikisini de eğitiyor (Foster, Morris & Dayan 2000). Yön öğrenme hızı bu göreve göre seçildi.
- **V3-04**: Hipokampustaki izler her yeni deneyimle silikleşir (palimpsest); uykuda yeniden oynatılanlar yavaş öğrenen neokortekse geçer. Ebbinghaus'un kendi değerleri (tasarruf ölçüsü) burada doğrudan karşılaştırılmadı; yalnızca eğrinin biçimi hedeflendi. Silinme ve oynatma hızları bu eğri için seçildi.
- **V3-11**: Hatırlanamayan bilgi de neokorteksteki zayıf izlerde kalır; küçük bir tekrar onları eşiğin üstüne çıkarır.
- **V3-12**: Modelde fark iki yoldan geliyor: uykuda yeni deneyim kaydedilmez (araya girme yok) ve yeniden oynatma neokortekse aktarır.
- **V3-13**: İnsanda gradyan yıllara yayılır; burada aktarım hızlı ayarlandığı için günler içinde görünüyor. Zaman ölçeği tutturulmadı.
- **V3-14**: Knowlton ve ark. olasılıksal sınıflama görevini kullandı; burada aynı striatum yolunu ölçen iki seçenekli ödül görevi kullanıldı.
- **V3-16**: Asetilkolin hem yeniden oynatma olaylarını (keskin dalga) hem CA3 geri beslemesini bastırıyor. Modelde ertesi sabah hatırlama hâlâ hipokampustan geldiği için oynatma kaybı ancak hipokampus izi silindikten sonra görünüyor.
- **V4-01**: Amigdala (BLA) sesi şoka bağlıyor; şok gelmeyince oluşan negatif hata hem kısa süreli bir baskı hem de vmPFC'de (IL) kalıcı bir sönme izi öğretiyor. Öğrenme hızları bu eğri için seçildi.
- **V4-06**: Sönme izi bağlama bağlı öğreniliyor (hipokampusun bağlam kodu vmPFC'ye gidiyor); korku izi ise bağlamdan büyük ölçüde bağımsız.
- **V4-07**: Hipokampus olmadan bağlam ayrımı yapılamıyor, sönme izi her yerde geçerli oluyor. Kaynaklarda tartışmalı: kalıcı lezyonlarla yenilenmenin korunduğu çalışmalar da var (Frohardt ve ark. 2000).
- **V4-09**: Oturum içi düşüş amigdaladaki kısa süreli baskıdan geliyor; bu saatler içinde siliniyor. Kalıcı sönme izi IL'de.
- **V4-11**: Kısa süreli baskı (amigdalada, yarı ömrü ~2 saat) silinince korkunun bir kısmı döner; IL'deki kalıcı iz geri kalanını tutar. Model geri dönüşü 1 günde tamamlıyor, 1 gün ile 7 gün aynı çıkıyor; insanda ve sıçanda geri dönüş haftalar boyunca artmaya devam eder.
- **V4-08**: Şoklar kafesin kendisini korkutucu yapıyor; bağlam korkusu sesin korkusuyla toplanıyor. Bu yüzden etki yalnızca aynı kafeste çıkıyor.
- **V4-04**: Amigdalanın öğrenmesi tahmin hatasıyla (Rescorla-Wagner gibi): şok zaten bekleniyorsa yeni ses öğrenilmiyor.
- **V4-10**: Kafesin bütün olarak temsili hipokampusta kuruluyor; amigdala bunu şokla eşleştiriyor. Ses ise amigdalaya doğrudan geliyor.
- **V4-12**: Bechara'nın hastaları insandı ve tepki deri iletkenliğiyle ölçüldü; burada aynı ayrışma koşullanmış korku çıktısı ve bölüm belleği üzerinden kuruldu. Tepki, bağlam korkusu karışmasın diye yeni bir odada sese karşı ölçüldü.
- **V4-13**: Duygusal olay amigdalayı (BLA) ve noradrenalini harekete geçiriyor; BLA, hipokampusta o izleri uykuda yeniden oynatılmak için öne alıyor (sinaptik etiketleme). Öne alma kazancı bu bulgu için seçildi. Yan etki: nötr olayların haftalık hatırlanması biraz düşüyor; bu, uykudaki duygusal bellek takası bulgusuyla uyumlu (Payne ve ark. 2008), ama ayrıca hedeflenmedi.
- **V4-14**: Propranolol BLA'daki beta-adrenerjik etkiyi kesiyor; bu model etkiyi tümüyle kesiyor (insanda kısmi).
- **V4-02**: Beklenen kayıp insuladan amigdalaya gidiyor; amigdala bunu noradrenalin düzeyiyle ölçekleyip seçime ekstra bir ceza olarak ekliyor. Dinlenme düzeyinde λ = 1 + 1 = 2 olacak biçimde kuruldu (tasarımla); λ'nın kendisi seçimlerden istatistikle kestiriliyor.
- **V4-15**: De Martino'nun iki hastası (Urbach-Wiethe) λ≈1 gösterdi. Model aynı yolu kullandığı için bu sonuç kuruluştan geliyor.
- **V4-16**: Sokol-Hessner'da etki daha küçüktü (λ yaklaşık %20 düştü) ve kişiden kişiye değişti; model beta etkisini tümüyle kestiği için düşüş daha büyük.
- **V4-03**: ACC, belirsizlik ve kalan seçim sayısıyla büyüyen bir bilgi primi ekliyor (tasarımla). Wilson ve ark. uzun ufukta seçimlerin daha rastgele olduğunu da buldu (rastgele keşif); model bunu üretmiyor, seçim keskinliği iki ufukta aynı.
- **V4-17**: İki tepki birbirini baskılayan sızıntılı biriktiricilerle yarışıyor; dikkat başta geniş, birkaç yüz ms'de hedefe daralıyor. ACC iki tepkinin aynı anda etkin olmasını çatışma olarak ölçüyor. Gürültü, sürüş ve dikkat değerleri bu görev için seçildi.
- **V4-18**: ACC'nin ölçtüğü çatışma bir sonraki denemede PFC'nin dikkatini hedefe daha çok yöneltiyor. Model bunu yalnızca çatışma izleme ile yapıyor; insandaki etkinin bir kısmı uyaran tekrarından gelir (Mayr ve ark. 2003) ve burada ayrıştırılmadı.
- **V4-19**: Hatadan hemen sonra doğru tepki de yükselmeye devam ediyor; ACC bunu tepki sonrası çatışma olarak görüp bir sonraki denemede tepki eşiğini yükseltiyor (Yeung ve ark. 2004).
- **V4-20**: CRH → ACTH → kortizol zincirinin zaman sabitleri bilinen fizyolojiden alındı (kortizolün yarı ömrü ~1 saat); tepe zamanı bunlardan çıkıyor. Stres amigdaladan (CeA) PVN'ye geliyor.
- **V4-21**: Hipotalamusa (suprakiyazmatik çekirdekten gelen) günlük bir sürüş doğrudan yazıldı; ritmin kendisi kuruluştan geliyor.
- **V4-22**: Glukokortikoid reseptörü geri bildiriminin gücü bu test için seçildi. Depresyondaki baskılanmama (Carroll'un asıl bulgusu) henüz denenmedi.
- **V4-23**: Hipokampus kortizolü algılayıp PVN'ye giden stres sürüşünü frenliyor; frenin gücü seçildi. Modelde lezyon tepeyi de yükseltiyor, ama inişin hızı değişmiyor (kortizolün kendi yıkım hızına bağlı). Herman ve ark.'nda daha çok uzama görülür.
- **V4-24**: Modelde stres yalnızca amigdala üzerinden PVN'ye ulaşıyor, bu yüzden lezyon yanıtı tümüyle siliyor. Gerçekte fiziksel stresler (ağrı, kan kaybı) beyin sapından doğrudan gelir ve amigdala hasarında da kalır; bu yol henüz yok.
<!-- DOGRULUK-TABLOSU:BITIR -->

## Biyolojik katman (ateşleyen nöronlardan iskelet, PR #6)

Yukarıdaki tablo eski formül modelinindir. Biyolojik katman aynı ölçütleri ateşleyen nöronlardan oluşan ağda yeniden kazanmak zorunda; ayrıntı [BIYOLOJIK.md](BIYOLOJIK.md). Bu bölüm elle güncellenir (`python -m mozaik.bio.bulgular`, `--ayri-grup`).

### Büyük ağ (10.950 nöron, 1,19 milyon sinaps; PR #9, 14 Aralık ölçümü, commit a8d44e9)

Aynı 17 bulgu, aynı ölçütler, bulgu başına 12 denek. **Ayar grubu 9/17, ayrı grup 7/17** (küçük ağda 11/17). Tam tablolar her CI koşusunda `onizleme-buyuk-beyin` sürümüne `biyolojik-ayar.md` ve `biyolojik-ayri.md` olarak yüklenir; tablonun altında hangi hesap yoluyla ve hangi işlemcilerde hesaplandığı yazar.

- Bu ölçüm sabit hesap yoluyla yapıldı (KARARLAR #90). Önceki büyük ağ tabloları, GitHub sunucularının farklı işlemcilerinde NumPy'nin farklı yuvarladığı karışık bir yoldan geliyordu; aynı kodla iki koşu arasında ayrı grup 6/17 ile 7/17 arasında oynadı. Önceki "6/17" sayısı bu yüzden tekrar üretilebilir değildi.
- İki grupta geçen: V1-01, V1-04, V1-09, V1-11, V1-12, V4-01a (korku öğrenmesi), V1-21. Yalnız ayar grubunda: V1-02, V1-20.
- Korku sönmesi (V4-01b) dopaminle açılan öğrenmeye geçince (KARARLAR #88) iki grupta "kısmen": öğrenmeyle gelen artışın %35–37'si kalıyor (geçmek için %20'nin altı gerekiyor).
- Ödül görevlerindeki "kayma" büyük ölçüde hesap yolu oynamasıymış: V1-09 sabit yolla iki grupta %85 ve geçiyor. Gerçek sorun olarak kalan V1-13 (keşif azalması): iki grupta baştaki ve sondaki değiştirme oranı aynı (%22 ve %19–20); bu, 6449bbd'den önce de böyleydi.
- Kısmen: V1-03 (beklenen ödüle hâlâ +1,1–1,5 Hz tepki), V1-05, V1-07, V1-10, V1-13, V1-22 (SSRT 140–150 ms, hedefin alt ucunda), V1-23.
- Dürüst sonuç: yol haritasının 2. adımının ölçütü ("17 bulgu küçük ve büyük ağda aynı") **henüz tutmuyor**.

### Yaşam evreleri ve cinsiyet (büyük ağ, aynı ölçüm)

Son ölçüm (17 Aralık, ergen sönme kolu eklendikten sonra): **ayar grubu 2/5, ayrı grup 2/5.** İki grupta geçen iki bulgu var.

- **Y1-02, ergende korku sönmesi daha zayıf** (Pattwell ve ark. 2012). Eşli fark ayar grubunda 0,20 [0,14; 0,27], ayrı grupta 0,20 [0,12; 0,27]; etki büyüklüğü 2,1 ve 2,3. Sönmeden sonra kalan korku payı ergende -0,04 ve -0,09, yetişkinde -0,24 ve -0,28. Sönme yolunun ergendeki öğrenme hızı 0,02'ye çekilerek kuruldu; dürüst yan etki, aynı ayarda ergenin eğitim sonrası tepkisinin de yükselmesi, 125. kararda yazılı.
- **Y1-03, ergende ödül öğrenmesi daha güçlü.** 0,77 [0,46; 1,09] ve 0,66 [0,32; 1,00].

Geçmeyen üçü de dürüstçe: Y1-01 (ergende SSRT daha uzun) iki grupta da kaldı, çünkü fark ±45 ms'lik gürültünün içinde kalıyor ve ayrı grupta işareti koşudan koşuya dönüyor; bir önceki koşuda aynı grupta "kısmen" çıkmıştı. K1-01 (düşük östradiol evresinde sönmenin hatırlanması daha zayıf) ayar grubunda kısmen, ayrı grupta kaldı: fark doğru yönde ama güven aralığı sıfırı içine alıyor. K1-02 iki grupta kaldı. Kadın ve erkek farkları d ≤ 0,8 ve dağılımlar büyük ölçüde örtüşüyor.

### Duygu hattı E1: hayal kırıklığı sinyali (taslak PR #17, 15 Aralık, commit cec4764)

Duygu hattının iki bulgusuyla tablo 19 bulgu. Habenulaya yansıyan pallidum açıldı (KARARLAR #97), beklenti sinapslarının üst sınırı yeniden ayarlandı (KARARLAR #98): **ayar grubu 9/19 → 11/19, ayrı grup 7/19 → 8/19.** Tablolar `onizleme-habenula` sürümünde.

- Yeni geçen, iki grupta: E1-01 (beklenen ödül gelmeyince habenula ateşlenir, gelince susar), E1-02 (ödülü haber veren ipucu habenulayı susturur). Ayar grubunda V1-10.
- V1-03 (beklenen ödüle dopamin kaybolur) iki grupta kısmen: +0,7 / +1,0 Hz (yalnız EP açılınca +3,0 / +3,4 Hz idi).
- Kaybedilen: V1-12 iki grupta geçtiden kısmene (kaybedince değiştirme %44 → %37–38). Ayrı grupta V1-10 kısmen, V1-23 kaldı (ikisi de geniş güven aralıklı). Korku sönmesi zayıfladı (V4-01b kısmen; kalan pay %57 ve %46).
- Uyarı (KARARLAR #101, 15 Aralık): deneme deneme ölçümde ses → IL ağırlıkları sönme boyunca neredeyse değişmiyor ve amigdala yalnız ilk bir iki denemede düşüyor. V4-01b'nin "kısmen" sonucu bu modelde gerçek bir sönme öğrenmesini göstermiyor olabilir; sönme yolunun yeniden tasarımı bekliyor.
- Evreler ve cinsiyet: ayar 2/5 → 1/5, ayrı 1/5 → 1/5. Evre bulgularının kimlikleri duygu hattıyla karışmasın diye E1-01..03'ten Y1-01..03'e (yaşam evresi) çevrildi; eski KARARLAR maddelerinde eski adlarıyla geçer.
- Bilinen yanlış: şoku haber veren ses habenulayı düşürüyor (gerçekte artırır). Striozom ayrımı denendi, yetmedi; önce sönme öğrenmesinin rahatlama sinyaline dayanacak şekilde yeniden kurulması (PR #11'deki devre bunu henüz başaramadı), sonra EP'nin ceza ipucunu öğrenmesi gerekiyor (KARARLAR #99).

### Duygu hattı E2: başkasının ağrısına tepki (taslak PR #22, 15 Aralık, commit a1f0183)

Üç yeni bulguyla tablo 22 bulgu. Ağrı yolu, ön insula, ön singulat ve yüz ifadesi kanalları eklendi (KARARLAR #105): **ayar grubu 11/19 → 14/22, ayrı grup 8/19 → 11/22.** Tablolar `onizleme-empati` sürümünde.

- İki grupta geçen: E2-01 (ağrılı yüz insulayı ve singulatı etkinleştirir, S1'i etkinleştirmez; ağrılı − nötr yüz insulada +8,3 Hz, güven aralığı [7,8; 8,8] ve [7,9; 8,7]), E2-02 (insulada kendi ağrısı başkasınınkinden +13,8 / +14,0 Hz büyük), E2-03 (empati sürgüsü kısılınca öğrenilmiş tepkinin %84 / %83'ü gidiyor, kendi ağrısına tepki duruyor).
- Eski 19 bulgunun hepsi habenula dalındaki değerlerin aynısı, denek denek: yeni bölgelerin beynin geri kalanına çıkışı yok ve bunu bir test sınıyor.
- Başkasının ağrısının seçime etkisi (vicdan) ayrı bir bölümde, aşağıda: 105. kararda seçim ilk ödüllere kilitli kaldığı için başarısızdı, 106. karar bu kilidi açtı.

### Duygu hattı E3: ortağa zarar veren seçimden kaçınma (main'e girdi, 15 Aralık)

Üç yeni bulguyla tablo 25 bulgu. Ön singulattan lateral habenulaya giden bağ (105. kararda eklenmiş, kapalı) açıldı; kilit açılınca ceza sinyali seçimi değiştirebiliyor (KARARLAR #107): **ayar grubu 14/22 → 15/25, ayrı grup 11/22 → 14/25.** Bu sayılar main'in kendi koşusundan (`5ac8a21`); tablolar her koşuda dalın önizleme sürümüne yükleniyor.

- Görev: iki kol da 0,8 olasılıkla ödül veriyor, ama 0. kol seçilince ortağın acı çeken yüzü gösteriliyor. Ödül bakımından iki kol eşit, yani kaçınma yalnız başkasının ağrısından gelebilir.
- İki grupta geçen: E3-03 (yüz gösterilirken lateral habenula zarar denemelerinde 26 Hz, güvenli denemelerde 15 ve 14 Hz).
- E3-01 (zarar veren kolun payı yarıdan az) ayar grubunda kısmen (%34 → %47), ayrı grupta kaldı (%47 → %51).
- E3-02 (bağ açıkken payın kapalıya göre düşmesi) **iki grupta da kaldı**: pay bağ açıkken düşmüyor, 5 ve 9 puan yükseliyor (ayar %47'ye karşı %42, ayrı %51'e karşı %42). Yani dört deneklik ön ölçümdeki kaçınma 12 denekte tekrar üretilemedi; o ölçümdeki %59 → %41 farkı denek yayılımıydı.
- Tablonun geri kalanı (main `5ac8a21`): korku koşullanması V4-01a iki grupta da geçiyor, yani 106. kararda görülen korku kaybı gerçekten durum artığıydı. Korku sönmesi V4-01b iki grupta da kısmen (öğrenmeyle gelen artışın %60 ve %56'sı kalıyor; eşik beşte bir). Keşif azalması V1-13 iki grupta da tutmuyor.
- Dürüst okuma: vicdanın yalnız sinyal tarafı kuruldu. Lateral habenula zarar veren seçimi güvenliden ayırt ediyor ve bu iki grupta da güçlü, ama bu sinyal davranışı değiştirmiyor. Ağırlık izinde zarar veren kanalın "dur" yolu güvenliden dört kat hızlı güçleniyor, yani yön doğru; etkinin seçime geçmesi için ceza sinyalinin ya daha güçlü olması ya da daha çok denemeye yayılması gerekiyor. E3-01 ve E3-02 şimdilik tutmayan bulgular olarak duruyor.

**Güncelleme (17 Aralık, KARARLAR #128): kopuk halka bulundu ve ikinci bir yol kuruldu.** Ölçüm kopukluğun yerini verdi: zarar gören yüz lateral habenulayı 10,6 → 23,0 Hz'e, RMTg'yi 7,3 → 29,0 Hz'e çıkarıyor, ama orta beyin dopamini yalnız %3 düşüyor (13,88 → 13,45). Sebep dopamin hücresinin aşağı yönde yeri olmaması: ödül sırasında 35 Hz'de doymuş, ödül yokken kendi uyum akımının koyduğu ~4 Hz tabanında. Habenulanın dinlenme seviyesini indirmek de, RMTg ağırlığını büyütmek de farkı açmadı. Bu yüzden ceza işareti serotonine taşındı: `LHb → DRN` bağı ve `serotonin` modülatörü eklendi, ve seçilen kolun "git" sinapsı bu modülatörle zayıflıyor (öğrenme hızı `VICDAN_5HT_LR = 2e-5`, ayar tohumlarında seçildi, ayrı grupta sınanıyor). Modülatör iki yüzü ayırıyor: ödül sırasında zarar +0,447, nötr −0,119. Davranışta zarar kolunun payı (ilk 20 → son 20) yol kapalıyken %55 → %65 ve %60 → %70 *yükseliyor*, açıkken üç tohumda da %20–35'e *iniyor*. Bu yol varsayılan beyni değiştiriyor, yani bütün tablo oynayabilir; aşağıdaki sayılar koşu bittiğinde yenilenecek.

**Biyolojik katman, ayar grubu: 11/17 bulgu geçti (her görevde 12 denek, güven aralığı kuralıyla)**

| Kimlik | Bulgu | Sonuç | Ölçüt | Denekler arası (%95 güven aralığı) | Ayarlı değer | Durum |
|---|---|---|---|---|---|---|
| V1-01 | Beklenmedik ödülde dopamin patlaması | ilk denemede ödülde +10.4 Hz | ödülde taban çizgisinin en az 5 Hz üstü | ilk ödülde DA (Hz): 10 [8.50, 12], n=12; kural (güven aralığının tamamı 5 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | ilk 10 deneme ipucu +2.0/ödül +5.4 Hz; son 10 ipucu +2.2/ödül -0.0 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | son 10: ipucu − ödül (Hz): 2.23 [0.72, 3.73], n=12; kural (güven aralığının tamamı 0 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-03 | Tamamen beklenen ödüle tepki yok | son 10 denemede ödülde -0.0 Hz | eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt) | son 10 ödülde DA (Hz): -0.05 [-1.21, 1.12], n=12; kural (güven aralığının tamamı -1–1 içinde): tutmuyor | hayır | 🟡 KISMEN |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | beklenen anda 4.8 Hz düşüş (eğitimsiz beyinde 3.3 Hz) | düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük | düşüş − eğitimsiz (Hz): 1.53 [1.21, 1.86], n=12; kural (güven aralığının tamamı 1 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | ipucu tepkisi +1.8 → +1.7 Hz (ilk/son 5 sönme denemesi); ilk sönme denemelerinde ödül anında -4.7 Hz | ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş | ilk sönmede ödül anı (Hz): -4.74 [-5.11, -4.38], n=12; kural (güven aralığının tamamı -2 altında): tutuyor | hayır | 🟡 KISMEN |
| V1-05 | Ödül olasılığına göre ölçeklenme | olasılık 0, 0.25, 0.5, 1; ipucu: +1.5, +1.7, +2.2, +2.3; ödül (geldiyse): +4.2, +2.2, +2.1 Hz | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003) | ipucu p=1 − p=0 (Hz): 0.82 [0.49, 1.14], n=12; kural (güven aralığının tamamı 0 üstünde): tutuyor | hayır | ✅ GEÇTİ |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | son 20 denemede %95 (tohumlar: %100, %90, %100, %100, %80, %95, %95, %100, %95, %95, %95, %100) | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | son 20'de iyi seçim: 0.95 [0.92, 0.99], n=12; kural (güven aralığının tamamı 0.7 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-11 | Kazanınca kalma, kaybedince kalmaktan daha sık | kazan-kal %87, kaybet-kal %59 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | kazan-kal − kaybet-kal: 0.29 [0.25, 0.32], n=12; kural (güven aralığının tamamı 0.05 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | kaybet-değiştir %41 | insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer) | kaybet-değiştir: 0.41 [0.36, 0.47], n=12; kural (güven aralığının tamamı 0.3–0.6 içinde): tutuyor | evet | ✅ GEÇTİ |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | değişimden sonraki ilk 5 denemede yeni iyi makine %18, son 20 denemede %94 (tohumlar: %90, %90, %95, %95, %85, %90, %100, %100, %95, %100, %90, %100) | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte) | değişimden sonra son 20: 0.94 [0.91, 0.97], n=12; kural (güven aralığının tamamı 0.65 üstünde): tutuyor | hayır | ✅ GEÇTİ |
| V1-13 | Deneyim arttıkça keşif azalır | ilk 20 denemede değiştirme %39, 80-100 arası %8 | baştaki değiştirme oranı en az 10 puan yüksek | değiştirme baş − son: 0.31 [0.21, 0.41], n=12; kural (güven aralığının tamamı 0.1 üstünde): tutuyor | hayır | ✅ GEÇTİ |
| V4-01a | Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır | merkezi amigdala: eşlenen ses 9.0 → 24.0 Hz, eşlenmeyen ses 11.3 Hz | eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi) | eşlenen ses artışı (Hz): 15 [13, 17], n=12; kural (güven aralığının tamamı 0 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V4-01b | Korku sönmesi: şoksuz seslerle korku tepkisi azalır | eşlenen ses: öğrenme sonu 24.0 Hz, 30 şoksuz sesten sonra 15.2 Hz (öğrenmeyle gelen artışın %41'i kaldı); eşlenmeyen ses 11.3 → 5.6 Hz | öğrenmeyle gelen artış beşte birin altına iner (eski modeldeki ölçütün karşılığı) | sönmeden sonra kalan pay: 0.42 [0.37, 0.46], n=12; kural (güven aralığının tamamı 0.2 altında): tutmuyor | evet | 🟡 KISMEN |
| V1-20 | Dur sinyali geciktikçe durabilme azalır | p(tepki): 0.00, 0.02, 0.10, 0.54, 0.67, 0.83 (dur gecikmesi 200-450 ms) | gecikmeyle artar (en az 0.5 puan) | p(tepki) son − ilk: 0.83 [0.62, 1.05], n=12; kural (güven aralığının tamamı 0.5 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | durdurulamayan 485 ms, normal 517 ms | durdurulamayan tepki süresi < normal tepki süresi | normal − durdurulamayan (ms): 22 [-8.47, 53], n=12; kural (güven aralığının tamamı 0 üstünde): tutmuyor | evet | 🟡 KISMEN |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | SSRT = 148 ms (denekler: 103, 168, 47, 149, 108, 182, 217, 179, 187, nan, 164, 120) | sağlıklı yetişkinlerde ~150-300 ms | SSRT (ms): 148 [115, 180], n=12; kural (güven aralığının tamamı 150–300 içinde): tutmuyor | evet | 🟡 KISMEN |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | SSRT 148 → 179 ms (sağ IFG → STN yolu yarıya indirilince, aynı beyinde) | rIFG gücü azalınca SSRT en az 20 ms uzar | SSRT artışı (ms): 32 [-0.36, 65], n=12; kural (güven aralığının tamamı 20 üstünde): tutmuyor | hayır | 🟡 KISMEN |

**Biyolojik katman, ayrı grup (ayarda kullanılmamış tohumlar): 11/17 bulgu geçti (her görevde 12 denek, güven aralığı kuralıyla)**

| Kimlik | Bulgu | Sonuç | Ölçüt | Denekler arası (%95 güven aralığı) | Ayarlı değer | Durum |
|---|---|---|---|---|---|---|
| V1-01 | Beklenmedik ödülde dopamin patlaması | ilk denemede ödülde +10.3 Hz | ödülde taban çizgisinin en az 5 Hz üstü | ilk ödülde DA (Hz): 10 [8.88, 12], n=12; kural (güven aralığının tamamı 5 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | ilk 10 deneme ipucu +2.2/ödül +6.1 Hz; son 10 ipucu +2.2/ödül -0.7 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | son 10: ipucu − ödül (Hz): 2.87 [1.41, 4.33], n=12; kural (güven aralığının tamamı 0 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-03 | Tamamen beklenen ödüle tepki yok | son 10 denemede ödülde -0.7 Hz | eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt) | son 10 ödülde DA (Hz): -0.65 [-1.97, 0.67], n=12; kural (güven aralığının tamamı -1–1 içinde): tutmuyor | hayır | 🟡 KISMEN |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | beklenen anda 4.4 Hz düşüş (eğitimsiz beyinde 2.7 Hz) | düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük | düşüş − eğitimsiz (Hz): 1.72 [1.34, 2.11], n=12; kural (güven aralığının tamamı 1 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | ipucu tepkisi +2.1 → +1.7 Hz (ilk/son 5 sönme denemesi); ilk sönme denemelerinde ödül anında -4.6 Hz | ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş | ilk sönmede ödül anı (Hz): -4.55 [-4.90, -4.21], n=12; kural (güven aralığının tamamı -2 altında): tutuyor | hayır | 🟡 KISMEN |
| V1-05 | Ödül olasılığına göre ölçeklenme | olasılık 0, 0.25, 0.5, 1; ipucu: +1.5, +1.5, +2.1, +2.1; ödül (geldiyse): +4.0, +2.6, +2.1 Hz | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003) | ipucu p=1 − p=0 (Hz): 0.58 [0.28, 0.89], n=12; kural (güven aralığının tamamı 0 üstünde): tutuyor | hayır | 🟡 KISMEN |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | son 20 denemede %91 (tohumlar: %95, %75, %85, %85, %100, %100, %70, %100, %95, %100, %100, %90) | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | son 20'de iyi seçim: 0.91 [0.85, 0.98], n=12; kural (güven aralığının tamamı 0.7 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-11 | Kazanınca kalma, kaybedince kalmaktan daha sık | kazan-kal %87, kaybet-kal %63 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | kazan-kal − kaybet-kal: 0.24 [0.18, 0.30], n=12; kural (güven aralığının tamamı 0.05 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | kaybet-değiştir %37 | insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer) | kaybet-değiştir: 0.37 [0.31, 0.43], n=12; kural (güven aralığının tamamı 0.3–0.6 içinde): tutuyor | evet | ✅ GEÇTİ |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | değişimden sonraki ilk 5 denemede yeni iyi makine %8, son 20 denemede %88 (tohumlar: %95, %90, %90, %80, %70, %100, %80, %80, %90, %85, %100, %95) | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte) | değişimden sonra son 20: 0.88 [0.82, 0.94], n=12; kural (güven aralığının tamamı 0.65 üstünde): tutuyor | hayır | ✅ GEÇTİ |
| V1-13 | Deneyim arttıkça keşif azalır | ilk 20 denemede değiştirme %37, 80-100 arası %12 | baştaki değiştirme oranı en az 10 puan yüksek | değiştirme baş − son: 0.25 [0.11, 0.38], n=12; kural (güven aralığının tamamı 0.1 üstünde): tutuyor | hayır | ✅ GEÇTİ |
| V4-01a | Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır | merkezi amigdala: eşlenen ses 9.0 → 23.9 Hz, eşlenmeyen ses 11.5 Hz | eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi) | eşlenen ses artışı (Hz): 15 [13, 16], n=12; kural (güven aralığının tamamı 0 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V4-01b | Korku sönmesi: şoksuz seslerle korku tepkisi azalır | eşlenen ses: öğrenme sonu 23.9 Hz, 30 şoksuz sesten sonra 15.6 Hz (öğrenmeyle gelen artışın %45'i kaldı); eşlenmeyen ses 11.5 → 5.8 Hz | öğrenmeyle gelen artış beşte birin altına iner (eski modeldeki ölçütün karşılığı) | sönmeden sonra kalan pay: 0.45 [0.40, 0.51], n=12; kural (güven aralığının tamamı 0.2 altında): tutmuyor | evet | 🟡 KISMEN |
| V1-20 | Dur sinyali geciktikçe durabilme azalır | p(tepki): 0.00, 0.00, 0.19, 0.46, 0.62, 0.83 (dur gecikmesi 200-450 ms) | gecikmeyle artar (en az 0.5 puan) | p(tepki) son − ilk: 0.83 [0.68, 0.99], n=12; kural (güven aralığının tamamı 0.5 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | durdurulamayan 486 ms, normal 527 ms | durdurulamayan tepki süresi < normal tepki süresi | normal − durdurulamayan (ms): 41 [20, 63], n=12; kural (güven aralığının tamamı 0 üstünde): tutuyor | evet | ✅ GEÇTİ |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | SSRT = 154 ms (denekler: 145, 147, 190, 101, 146, 164, 149, 124, 228, 147, 83, 223) | sağlıklı yetişkinlerde ~150-300 ms | SSRT (ms): 154 [126, 182], n=12; kural (güven aralığının tamamı 150–300 içinde): tutmuyor | evet | 🟡 KISMEN |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | SSRT 154 → 163 ms (sağ IFG → STN yolu yarıya indirilince, aynı beyinde) | rIFG gücü azalınca SSRT en az 20 ms uzar | SSRT artışı (ms): 13 [-32, 58], n=12; kural (güven aralığının tamamı 20 üstünde): tutmuyor | hayır | 🟡 KISMEN |

### Duygu hattı E1-03: hayal kırıklığı (taslak PR #28, 15 Aralık)

Amsel 1958'in bulgusu: beklenen ödül gelmeyince hemen sonraki tepki daha güçlü
olur. On iki denekli iki gruplu tabloda **iki grupta da kaldı, üstelik ters
yönde**:

- Ayar grubu: tepki süresi ödülden sonra 922 ms, ödül gelmeyince 930 ms. Fark
  +9 ms (güven aralığı [-11, +29]); kural en az 20 ms *kısalma* istiyor.
- Ayrı grup (ayarda hiç kullanılmamış tohumlar): 933 ms ve 946 ms, fark +14 ms
  ([-8, +35]).
- Yan ölçü olan ilk 300 ms'deki motor etkinlik de düz: iki grupta -0,03 ve
  -0,04 sivri/nöron.

Üç deneklik ön ölçümde iki denekte 89 ve 72 ms hızlanma görülmüştü (109. karar);
on iki denekte bu tekrarlanmadı. 109. kararda yazılan uyarı doğru çıktı: kural o
ön ölçümden sonra yazılmıştı, ve bulgunun gerçek sınavı tablonun kendisiydi.

Ölçünün kendi sıkıntısı da duruyor: tepki süreleri 1000 ms'lik pencerenin
tavanına yakın (920-950 ms) ve 60 denemenin 8-10'unda hiç tepki çıkmıyor.

Bu bulgu için hiçbir parametre ayarlanmadı, `holdout.py`'a satır eklenmedi.
Tablo 25 bulgudan 26'ya çıktı, geçen sayılar değişmedi: ayar 15/26, ayrı 14/26.

**16 Aralık eki (123. karar).** Ölçünün yukarıda yazılı sıkıntısı çözüldü ve
eksik olduğu düşünülen yol kuruldu; bulgu yine de geçmedi.

- Tavan sorunu gerçekten ölçümü bozuyormuş: tepki eşiği 10'dan 5'e indirilince
  tepki süresi 510 ms'e indi ve 60 denemenin hiçbiri kaçırılmadı. Yani artık
  fark her iki yöne de okunabiliyor.
- Düzelmiş ölçüyle altı tohumda düzeneksiz ortalama +5,95 ms, yani yön hâlâ
  ters.
- Habenula ödülsüzlüğü ayırt etmiyor: dinlenirken de ödül gelmeyince de ~22 Hz
  ateşliyor, bu yüzden ondan beslenen hiçbir eşik ikisini ayıramıyor. Kurgulanan
  parabrakiyal yolun sessiz çalışma noktasında ödülsüzlük sinyali CeA'ya +0,65
  Hz olarak varıyor.
- Ayırt eden tek işaret dopamin düşüşü (-3,02 Hz). Oradan lokus seruleusa ve
  motor kortekse giden yol kurulunca motor etkinlik ödülsüzlükte +1,97 Hz
  yükseliyor, yani yön doğru; ama tepki süresi altı tohumda ortalama -5,47 ms,
  yani kuralın istediği -20 ms'nin yarısından az ve standart hatanın 1,1 katı.
- Denenen dört düzeneğin dördü de -8 ile +8 ms arasında kaldı. Bugünkü hükmümüz
  "mekanizma yanlış" değil, "bu ölçekte ölçülemiyor": 80 nöronluk bir motor
  kanalında birikim gürültüsü tohumlar arası 30 ms'lik yayılımı tek başına
  açıklıyor. Bulgu F1 ölçeğinde (100 bin nöron) yeniden ölçülecek.
