# Mozaik doğruluk raporu

Bu rapor GitHub Actions'ta her çalıştırmada yeniden üretilir.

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
| V1-01 | Beklenmedik ödülde dopamin patlaması | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | ödülde +15.0 Hz | ödülde taban çizgisinin en az 5 Hz üstü | tasarımla | - |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | başta ipucu 0.0/ödül 15.0 Hz; sonda ipucu 11.1/ödül 0.0 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | kendiliğinden | - |
| V1-03 | Tamamen beklenen ödüle tepki yok | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | +0.00 Hz | eğitimden sonra ödüldeki tepki \|x\| < 1 Hz | kendiliğinden | - |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | en düşük nokta ödül anında (-5.0 Hz) | düşüş beklenen ödül anında ve en az 2 Hz | kendiliğinden | - |
| V1-05 | Ödül olasılığına göre ölçeklenme | Fiorillo, Tobler & Schultz 2003 | ✅ GEÇTİ | ipucu: 0.0, 3.2, 5.7, 8.2, 11.1 \| ödül: 10.8, 7.3, 4.0, 0.0 | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır | kendiliğinden | - |
| V1-06 | Olumsuz hatanın ateşlemede daha dar aralıkta kodlanması | Bayer & Glimcher 2005 | ✅ GEÇTİ | +1 hata: +15.0 Hz, -1 hata: -5.0 Hz (oran 3.0) | olumlu tepki aralığı olumsuzun en az 2 katı | tasarımla | - |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | Pavlov 1927; Pan ve ark. 2008 | ✅ GEÇTİ | ipucu tepkisi 11.1 → 0.0 Hz; ilk denemede ödül anında -5.0 Hz | 150 denemede ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında düşüş olur | kendiliğinden | - |
| V1-08 | Engelleme (blocking) | Kamin 1969; Waelti, Dickinson & Schultz 2001 | ✅ GEÇTİ | engellenen 0.00 Hz, kontrol 5.54 Hz | engellenen ipucunun tepkisi kontrolün yarısından az | kendiliğinden | - |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | Sutton & Barto 1998; Daw ve ark. 2006 | ✅ GEÇTİ | son 20 denemede %94 | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | kendiliğinden | - |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | Cools ve ark. 2002 | ✅ GEÇTİ | değişimden hemen sonra %9, 80 deneme sonra %90 | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 | kendiliğinden | - |
| V1-11 | Kazanınca aynı seçimde kalma, kaybedince kalmaktan daha sık | Worthy ve ark. 2013 | ✅ GEÇTİ | kazan-kal %86, kaybet-kal %69 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | kendiliğinden | - |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | Worthy ve ark. 2013; den Ouden ve ark. 2013 | ✅ GEÇTİ | kaybet-değiştir %31 | insanlarda yaklaşık %30-60 | ayarlandı | ✅ GEÇTİ: kaybet-değiştir %31 (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V1-13 | Deneyim arttıkça keşif azalır | Daw ve ark. 2006 | ✅ GEÇTİ | ilk 20 denemede değiştirme %31, 80-100 arası %9 | baştaki değiştirme oranı en az 10 puan yüksek | kendiliğinden | - |
| V1-14 | Dopamin yüksekken ödülden, düşükken cezadan daha iyi öğrenme | Frank, Seeberger & O'Reilly 2004 | ✅ GEÇTİ | yüksek: A-seç 0.96, B-kaçın 0.77; normal: A-seç 0.92, B-kaçın 0.82; düşük: A-seç 0.80, B-kaçın 0.89 | yüksek dopaminde A-seç > B-kaçın, düşük dopaminde B-kaçın > A-seç | tasarımla | ✅ GEÇTİ: yüksek: A-seç 0.95, B-kaçın 0.78; normal: A-seç 0.91, B-kaçın 0.82; düşük: A-seç 0.81, B-kaçın 0.89 |
| V1-15 | Kısa eğitimde amaca yönelik, uzun eğitimde alışkanlık davranışı | Adams 1982; Tricomi, Balleine & O'Doherty 2009 | ✅ GEÇTİ | kısa eğitim: doyulan/değerli oranı 0.61; uzun eğitim: doyulan/değerli oranı 0.95 | kısa eğitimde oran < 0.7, uzun eğitimde > 0.85 | ayarlandı | ✅ GEÇTİ: kısa eğitim: doyulan/değerli oranı 0.60; uzun eğitim: doyulan/değerli oranı 0.92 |
| V1-16 | Gecikmeli ödül hiperbolik biçimde indirgenir | Mazur 1987; Kirby 1997 | ✅ GEÇTİ | hiperbolik R²=0.935, üstel R²=0.781 | hiperbolik uyum üstelden iyi ve R² > 0.85 | tasarımla | - |
| V1-17 | Ortak gecikme eklenince tercih tersine döner | Ainslie 1975; Kirby & Herrnstein 1995 | ✅ GEÇTİ | bugün 80 / 30 gün sonra 100: büyük-geç %32; 90 gün sonra 80 / 120 gün sonra 100: büyük-geç %67 | yakın çiftte küçük-erken, uzak çiftte büyük-geç tercih edilir | kendiliğinden | - |
| V1-18 | Lateral PFC zayıflayınca seçim dürtüselleşir | Figner ve ark. 2010; McClure ve ark. 2004 | ✅ GEÇTİ | k: 0.0085 → 0.0145 | PFC gücü yarıya inince k en az %30 artar | kendiliğinden | - |
| V1-19 | İndirgeme katsayısı insan aralığında | Kirby, Petry & Bickel 1999 | ✅ GEÇTİ | k = 0.0085/gün | sağlıklı yetişkinlerde büyük miktarlar için ~0.002-0.05/gün | ayarlandı | ✅ GEÇTİ: k = 0.0085/gün (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V1-20 | Dur sinyali geciktikçe durabilme azalır | Logan & Cowan 1984 | ✅ GEÇTİ | p(tepki): 0.01, 0.19, 0.58, 0.84, 0.94 | gecikmeyle artar (en az 0.5 puan) | kendiliğinden | - |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | Logan & Cowan 1984 | ✅ GEÇTİ | durdurulamayan 486 ms, normal 531 ms | durdurulamayan tepki süresi < normal tepki süresi | kendiliğinden | - |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | Verbruggen ve ark. 2019 | ✅ GEÇTİ | SSRT = 232 ms | sağlıklı yetişkinlerde ~150-300 ms | ayarlandı | ✅ GEÇTİ: SSRT = 231 ms |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | Aron ve ark. 2003 | ✅ GEÇTİ | SSRT 232 → 355 ms | rIFG gücü azalınca SSRT en az 20 ms uzar | kendiliğinden | - |
| V6-01 | Uzaktaki ödüle yaklaşırken dopamin rampası | Howe ve ark. 2013 | ⬜ DENENMEDİ |  |  | - | - |
| V11-01 | Büyüklük etkisi: büyük ödüller daha az indirgenir | Green, Myerson & McFadden 1997 | ⬜ DENENMEDİ |  |  | - | - |
| V2-01 | Uyarlanır kazanç: ortam değişince tonik noradrenalin yükselir, uyum sağlanınca düşer | Aston-Jones & Cohen 2005 | ✅ GEÇTİ | değişimden önce 0.10, hemen sonra 0.43, 80 deneme sonra 0.13 | değişimden sonraki 20 denemede önceki 20'nin en az 1,5 katı; sonra yeniden düşer | kendiliğinden | - |
| V2-05 | Keşif seçimlerinden önce tonik noradrenalin daha yüksek | Jepma & Nieuwenhuis 2011 | ✅ GEÇTİ | keşif öncesi 0.395, sürdür öncesi 0.116 | keşif öncesi en az %20 yüksek | tasarımla | - |
| V2-14 | Sabitlenmiş locus coeruleus tersine çevirmeye uyumu yavaşlatır | Yu & Dayan 2005; Jepma ve ark. 2016 | ✅ GEÇTİ | değişimden sonraki 40 denemede iyi seçenek: normal LC %33, sabit LC %19 | normal LC en az 3 puan daha hızlı uyum sağlar | kendiliğinden | - |
| V2-13 | Beklenmedik sonuca fazik LC yanıtı; beklenen ödüle yanıt zayıflar | Bouret & Sara 2004; Preuschoff ve ark. 2011 | ✅ GEÇTİ | ilk ödüller 5.3 Hz, öğrenilmiş 1.5 Hz, gelmeyen ödül 6.6 Hz | beklenmedik ödül ve beklenmedik yokluk, öğrenilmiş ödülün en az 1,5 katı | tasarımla | - |
| V2-07 | Noradrenalin ile prefrontal kontrol arasında ters U (Yerkes-Dodson) | Arnsten 2009; Yerkes & Dodson 1908 | ✅ GEÇTİ | SSRT: düşük (LC hasarı) 401 ms, normal 232 ms, orta artış (atomoksetin) 220 ms, yüksek (stres) 461 ms | hem çok düşük hem çok yüksek noradrenalinde SSRT, en iyi düzeyden en az 20 ms uzun | tasarımla | - |
| V2-08 | Noradrenalin geri alım engelleyici (atomoksetin) durdurmayı hızlandırır, normal tepki hızını değiştirmez | Chamberlain ve ark. 2006 | ✅ GEÇTİ | SSRT 232 → 220 ms; normal tepki 531 → 531 ms | SSRT en az 10 ms kısalır, normal tepki süresi 20 ms'den az değişir | ayarlandı | ✅ GEÇTİ: SSRT 231 → 200 ms; normal tepki 530 → 529 ms |
| V2-04 | Stres altında amaca yönelik davranıştan alışkanlığa kayış | Schwabe & Wolf 2009, 2010 | ❌ KALDI | kontrol: doyulan/değerli oranı 0.61, değerliye basma %57; stres: doyulan/değerli oranı 0.90, değerliye basma %50 | stres oranı en az 0,2 artırır; değerli yiyeceğe basma %50'nin üstünde kalır | ayarlandı | ✅ GEÇTİ: kontrol: doyulan/değerli oranı 0.60, değerliye basma %62; stres: doyulan/değerli oranı 0.90, değerliye basma %54 |
| V2-06 | Serotonin azalınca gecikmeli ödül daha dik indirgenir | Schweighofer ve ark. 2008 | ✅ GEÇTİ | k: 0.0085 → 0.0136 | serotonin azalınca k en az %30 artar | tasarımla | - |
| V2-03 | Serotonin nöronları uyarılınca gecikmeli ödül için daha uzun beklenir | Miyazaki ve ark. 2014, 2018 | ✅ GEÇTİ | ödül gelmeyen denemelerde bekleme 7.3 → 8.6 s; ödüllü denemelerde ödüle kadar bekleme %100 / %100 | uyarım bekleme süresini en az 0,5 s uzatır; ödüllü denemelerin %90'ından fazlasında ödüle kadar beklenir | tasarımla | - |
| V2-09 | Sinyal süresi uzadıkça fark etme artar | McGaughy & Sarter 1995 | ✅ GEÇTİ | isabet: 25 ms %39, 50 ms %90, 500 ms %100; yanlış alarm %10 | isabet süreyle artar; yanlış alarm %30'un altında | kendiliğinden | ✅ GEÇTİ: isabet: 25 ms %40, 50 ms %89, 500 ms %100; yanlış alarm %9 |
| V2-10 | Dikkat dağıtıcı fark etmeyi azaltır | McGaughy & Sarter 1995; St. Peters ve ark. 2011 | ✅ GEÇTİ | ortalama isabet %76 → %71; yanlış alarm %10 → %18 | dikkat dağıtıcı ortalama isabeti en az 5 puan düşürür | tasarımla | ✅ GEÇTİ: ortalama isabet %77 → %71; yanlış alarm %9 → %15 |
| V2-11 | Bazal önbeyin kolinerjik hasarı isabeti düşürür, doğru reddi korur | McGaughy, Kaiser & Sarter 1996 | ✅ GEÇTİ | ortalama isabet %76 → %44; yanlış alarm %10 → %10 | isabet en az 20 puan düşer; yanlış alarm 10 puandan az değişir | kendiliğinden | ✅ GEÇTİ: ortalama isabet %77 → %44; yanlış alarm %9 → %9 |
| V2-12 | Dikkat dağıtıcı varken kortikal asetilkolin artar | St. Peters ve ark. 2011; Sarter, Gehring & Kozak 2006 | ✅ GEÇTİ | asetilkolin düzeyi 1.50 → 1.80 (normal dinlenme = 1) | dikkat dağıtıcıyla en az %10 artar | tasarımla | - |
| V3-01 | Sönmeden sonra yeniden öğrenme ilk öğrenmeden hızlıdır (savings) | Napier, Macrae & Kehoe 1992; Bouton 2004 | ✅ GEÇTİ | 0,35 düzeyine ilk öğrenmede 16.0, yeniden öğrenmede 2.0 deneme | yeniden öğrenme, ilk öğrenmenin yarısından az deneme sürer | kendiliğinden | - |
| V3-02 | Sönmeden sonra zaman geçince tepkinin kendiliğinden geri dönmesi | Pavlov 1927; Rescorla 2004 | ✅ GEÇTİ | tepki: hemen 0.10, 1 gün 0.18, 7 gün 0.21 (öğrenme sonu 0.54) | 7 gün sonra tepki, hemen test edilene göre en az 0,05 yüksek; tam geri dönmez | kendiliğinden | - |
| V3-03 | Bağlam değişince sönmüş tepkinin geri gelmesi (ABA yenilenme) | Bouton & Bolles 1979; Bouton 2004 | ✅ GEÇTİ | A'da test 0.40, B'de test 0.09 (sönme sonu 0.09) | öğrenme bağlamına (A) dönünce tepki, sönme bağlamındakinden en az 0,1 yüksek | kendiliğinden | - |
| V3-09 | Hipokampus baskılanınca bağlam yenilenmesi kaybolur | Corcoran & Maren 2001; Ji & Maren 2005 | ✅ GEÇTİ | baskılı: A'da test 0.15 (sönme sonu 0.18); normal: 0.40 | baskılıda test tepkisi sönme sonundan en fazla 0,05 yüksek ve normalden en az 0,1 düşük | kendiliğinden | - |
| V3-05 | Yer hücreleri: çoğu hücrenin ortamda tek bir ateşleme alanı vardır | O'Keefe & Dostrovsky 1971; Wilson & McNaughton 1993 | ✅ GEÇTİ | yer hücrelerinin %99'i tek alanlı (ortanca alan 0.06 m²); küçük üç modüldeki grid hücrelerinin %100'i üç ve daha çok alanlı | yer hücrelerinin %60'tan fazlası tek alanlı; girdi veren küçük üç modüldeki grid hücrelerinin %90'dan fazlası çok alanlı (büyük modüllerin aralığı havuzdan geniş) | ayarlandı | ✅ GEÇTİ: yer hücrelerinin %100'i tek alanlı (ortanca alan 0.06 m²); küçük üç modüldeki grid hücrelerinin %100'i üç ve daha çok alanlı |
| V3-06 | Grid hücreleri: altıgen düzende çok alan, modüller arası aralık oranı ~1,4 | Hafting ve ark. 2005; Stensola ve ark. 2012 | ✅ GEÇTİ | modül aralıkları 0.35, 0.50, 0.71, 1.00, 1.42, 2.02 m (oran 1.42) | ardışık modül aralıkları oranı 1,3-1,5; en küçük modülde hücrelerin %90'ından fazlası 6+ alanlı | tasarımla | - |
| V3-07 | Su labirentinde gizli platformun yerini öğrenme | Morris 1984 | ✅ GEÇTİ | bulma süresi 1. gün 36 s, 5. gün 20 s; sınamada hedef çeyrekte %57 | 5. gün süre 1. günün %60'ından az; sınamada hedef çeyrekte %35'ten fazla (şans %25). Yön doğru ama süre %80'in altında kalırsa KISMEN | ayarlandı | ✅ GEÇTİ: bulma süresi 1. gün 40 s, 5. gün 20 s; sınamada hedef çeyrekte %37 |
| V3-08 | Hipokampus lezyonu su labirentinde yer öğrenmeyi bozar | Morris ve ark. 1982 | ✅ GEÇTİ | 5. gün: lezyonlu 38 s, normal 20 s; sınamada hedef çeyrekte lezyonlu %25 | lezyonlunun 5. gün süresi normalin 1,5 katından fazla; hedef çeyrek tercihi yok (< %35) | kendiliğinden | - |
| V3-04 | Unutma eğrisi: hızlı başlayıp yavaşlayan unutma (kuvvet yasası) | Ebbinghaus 1885; Wixted & Ebbesen 1991; Murre & Dros 2015 | 🟡 KISMEN | hatırlama: 0.33 sa 0.84, 1 sa 0.85, 8.8 sa 0.80, 24 sa 0.76, 48 sa 0.58, 144 sa 0.25, 744 sa 0.15; kuvvet R²=0.67, üstel R²=0.95; kaybın %12'i ilk gün | eğri sürekli düşer, kuvvet yasası üstelden iyi uyar, 31 günde ilk değerin yarısının altına iner ama sıfıra inmez; biçim tutmazsa KISMEN | ayarlandı | 🟡 KISMEN: hatırlama: 0.33 sa 0.83, 1 sa 0.82, 8.8 sa 0.78, 24 sa 0.73, 48 sa 0.60, 144 sa 0.22, 744 sa 0.11; kuvvet R²=0.66, üstel R²=0.97; kaybın %15'i ilk gün |
| V3-11 | Unutulmuş bir listeyi yeniden öğrenmek yeni bir listeden kolaydır | Ebbinghaus 1885; Nelson 1978 | 🟡 KISMEN | tek zayıf tekrardan sonra: eski liste 0.32, yeni liste 0.21 | eski liste yeni listeden iki standart hatadan (0.11) fazla daha iyi; fark küçükse KISMEN | kendiliğinden | - |
| V3-10 | Öğrenme eğrisi: tekrarla artan, giderek yavaşlayan kazanç | Ebbinghaus 1885; Newell & Rosenbloom 1981 | ✅ GEÇTİ | tekrar başına hatırlama: 0.37, 0.59, 0.67, 0.73, 0.78, 0.78 | eğri düşmeden artar, son değer ilkinden en az 0,3 yüksek, kazanç sonlara doğru küçülür | kendiliğinden | - |
| V3-12 | Öğrendikten sonra uyumak, aynı süre uyanık kalmaktan daha iyi korur | Jenkins & Dallenbach 1924; Gais, Lucas & Born 2006 | ✅ GEÇTİ | uyku sonrası 0.76, uyanıklık sonrası 0.68 | uyku sonrası en az 0,05 daha iyi | kendiliğinden | - |
| V3-13 | Hipokampus hasarında eski anılar yenilerden iyi korunur (Ribot gradyanı) | Ribot 1881; Scoville & Milner 1957; Squire & Alvarez 1995 | ✅ GEÇTİ | hasarlı: 7 gün 0.24, 1 gün 0.22, 1 saat 0.00; sağlam: 7 gün 0.24, 1 gün 0.37, 1 saat 0.65 | hasarlıda 7 gün önceki liste 1 saat öncekinden en az 0,05 iyi; 1 saat önceki neredeyse tamamen kayıp (< 0,1) | kendiliğinden | - |
| V3-14 | Hipokampus hasarında yeni olay öğrenilemez, alışkanlık öğrenmesi sürer | Scoville & Milner 1957; Knowlton, Mangels & Squire 1996 | ✅ GEÇTİ | kelime çifti: sağlam 0.72, hasarlı 0.00; iyi seçenek: sağlam %97, hasarlı %97 | hasarlıda yeni çift hatırlama < 0,1; seçim öğrenmesi %75 üstü ve sağlamdan farkı 10 puandan az | kendiliğinden | - |
| V3-15 | Aralıklı tekrar, toplu tekrardan daha kalıcıdır | Ebbinghaus 1885; Cepeda ve ark. 2006 | ❌ KALDI | toplu 0.28, aralıklı 0.27 | aralıklı tekrar en az 0,05 daha iyi | kendiliğinden | - |
| V3-16 | Uykuda asetilkolin yükselirse olay belleğinin pekişmesi bozulur | Gais & Born 2004; Hasselmo 1999 | ❌ KALDI | ertesi sabah: plasebo 0.72, fizostigmin 0.72; 6 gün sonra: plasebo 0.35, fizostigmin 0.32 | ertesi sabah plasebo en az 0,05 daha iyi (Gais & Born'un ölçtüğü an); yalnızca 6 gün sonra fark varsa KISMEN | kendiliğinden | - |
| V4-01 | Korku koşullanması ve sönmesi | LeDoux 2000; Milad & Quirk 2002 | ✅ GEÇTİ | öğrenme sonu donma %81; sönmenin ilk denemesi %96, son denemeleri %1 | 8 ses-şok eşleşmesinden sonra donma %60'tan fazla; şoksuz seslerle öğrenme sonunun beşte birinin altına iner | ayarlandı | ✅ GEÇTİ: öğrenme sonu donma %81; sönmenin ilk denemesi %96, son denemeleri %1 (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V4-06 | Korkuda bağlam yenilenmesi: sönme başka kafeste olunca korku geri gelir | Bouton & Bolles 1979; Bouton 2004 | ✅ GEÇTİ | donma: A'da test %100, B'de test %27 | öğrenme kafesine (A) dönünce donma, sönme kafesindekinden en az 15 puan yüksek | kendiliğinden | - |
| V4-07 | Hipokampus baskılanınca korku yenilenmesi kaybolur | Corcoran & Maren 2001; Hobin, Ji & Maren 2006 | ✅ GEÇTİ | baskılı: A'da test %35, B'de test %35; normal A'da test %100 | baskılıda A ile B testi arasındaki fark 10 puandan az ve A testi normalden en az 15 puan düşük | kendiliğinden | - |
| V4-09 | IL (vmPFC) lezyonu: sönme oturumda olur ama ertesi gün hatırlanmaz | Quirk, Russo, Barron & Lebron 2000; Milad & Quirk 2002 | ✅ GEÇTİ | lezyonlu: sönme %96 → %30, ertesi gün %82; normal ertesi gün %36 | lezyonluda donma oturum içinde yarıdan fazla azalır, ertesi gün normalden en az 20 puan yüksektir | kendiliğinden | - |
| V4-11 | Korkuda kendiliğinden geri dönüş: sönmeden sonra zaman geçince korku kısmen döner | Pavlov 1927; Quirk 2002; Rescorla 2004 | ✅ GEÇTİ | donma: hemen (2 dk) %1, 1 gün %36, 7 gün %36 (öğrenme sonu %81) | 7 gün sonra donma, hemen test edilene göre en az 10 puan yüksek ve öğrenme sonunun altında | kendiliğinden | - |
| V4-08 | Yeniden başlatma: sönmeden sonra habersiz şoklar korkuyu geri getirir (aynı kafeste) | Rescorla & Heth 1975; Bouton & Bolles 1979 | ✅ GEÇTİ | donma: şok A'da %100, şok B'de %36, şok yok %36 | test kafesinde verilen şoklar donmayı şoksuza göre en az 20 puan artırır; başka kafeste verilen şoklar artırmaz (en az 20 puan daha düşük) | kendiliğinden | - |
| V4-04 | Korkuda engelleme: önceden şoku haber veren ses, yeni sesin öğrenilmesini engeller | Kamin 1969 | ✅ GEÇTİ | Y'ye donma: engelleme %12, kontrol %39 | engelleme grubunda Y'ye donma kontrolün yarısından az | kendiliğinden | - |
| V4-05 | Şok şiddeti arttıkça koşullanmış korku artar | Annau & Kamin 1961 | ✅ GEÇTİ | donma: şiddet 0.3: %17, şiddet 0.6: %34, şiddet 1: %56 | şiddet arttıkça donma sürekli artar; en güçlü şokta en zayıfın iki katından fazla | kendiliğinden | - |
| V4-10 | Hipokampus lezyonu bağlam korkusunu bozar, sese korku kalır | Phillips & LeDoux 1992; Kim & Fanselow 1992 | ✅ GEÇTİ | sese: normal %56, lezyonlu %55; kafese: normal %37, lezyonlu %0 | lezyonlularda sese donma normale yakın (fark %15'ten az), kafese donma normalin %30'unun altında; normalde kafese donma %15'ten fazla | kendiliğinden | - |
| V4-12 | Amigdala/hipokampus çift ayrışması: korku tepkisi ile 'ne olduğunu bilme' ayrı | Bechara ve ark. 1995 | ✅ GEÇTİ | normal: tepki %55, hatırlama %100; amigdala lezyonu: tepki %0, hatırlama %100; hipokampus lezyonu: tepki %55, hatırlama %0 | amigdala lezyonunda tepki normalin %20'sinin altında ama hatırlama korunur (%70+); hipokampus lezyonunda tepki korunur (%70+), hatırlama %30'un altında | kendiliğinden | - |
| V4-13 | Duygusal olaylar zamanla nötrlerden daha iyi hatırlanır | LaBar & Phelps 1998; Cahill & McGaugh 1998 | ✅ GEÇTİ | 30 dk: duygusal %79, nötr %85; 1 hafta: duygusal %28, nötr %8 | bir hafta sonra duygusal olanlar en az 10 puan önde ve bu fark hemen testtekinden en az 10 puan büyük | ayarlandı | ✅ GEÇTİ: 30 dk: duygusal %69, nötr %84; 1 hafta: duygusal %32, nötr %11 |
| V4-14 | Propranolol ve amigdala hasarı duygusal bellek üstünlüğünü kaldırır | Cahill, Prins, Weber & McGaugh 1994; Cahill ve ark. 1995 | ✅ GEÇTİ | 1 haftada duygusal-nötr farkı: plasebo +20 puan, propranolol -1 puan, amigdala lezyonu -5 puan | propranolol ve amigdala lezyonunda fark 5 puanın altında; plaseboda 10 puandan fazla | kendiliğinden | - |
| V4-02 | Kayıptan kaçınma: kayıp, aynı büyüklükteki kazancın yaklaşık 2 katı ağır gelir | Kahneman & Tversky 1979; Tom ve ark. 2007 | ✅ GEÇTİ | ortanca λ = 2.05 (kişiler arası 1.59-2.77) | %50 kazan/kaybet kumarlarında kabul kararlarından kestirilen λ 1,5-2,5 arası (Tom ve ark.: ortanca ~2) | tasarımla | - |
| V4-15 | Amigdala hasarı kayıptan kaçınmayı ortadan kaldırır | De Martino, Camerer & Adolphs 2010 | ✅ GEÇTİ | ortanca λ: amigdala lezyonu 1.04, normal 2.05 | lezyonlularda λ 1,4'ün altında ve normalden en az 0,4 düşük | tasarımla | - |
| V4-16 | Propranolol (beta-bloker) kayıptan kaçınmayı azaltır | Sokol-Hessner ve ark. 2015 | ✅ GEÇTİ | ortanca λ: propranolol 1.04, plasebo 2.05 | propranololde λ plasebodan en az 0,3 düşük | tasarımla | - |
| V4-03 | Uzun ufukta daha çok yönlü keşif (az bilinen seçeneği deneme) | Wilson, Geana, White, Ludvig & Cohen 2014 | ✅ GEÇTİ | bilgi primi: ufuk 1'de +0.6, ufuk 6'da +2.8 puan (fark 2.2); seçim keskinliği ufuk 1: 0.13, ufuk 6: 0.13 | uzun ufukta az bilinen seçenek en az 2 puan daha değerli; kısa ufukta prim 2 puandan küçük (Wilson ve ark.: ufuk 6'da birkaç puan) | tasarımla | - |
| V4-17 | Flanker etkisi: uyumsuz yan oklar tepkiyi yavaşlatır, hatayı ve ACC çatışmasını artırır | Eriksen & Eriksen 1974; Botvinick ve ark. 2001; van Veen & Carter 2002 | ✅ GEÇTİ | tepki süresi uyumlu 490 ms, uyumsuz 598 ms; hata %0.5 / %11.2; ACC çatışması 0.025 / 0.060 | uyumsuzda tepki 30-150 ms yavaş, hata en az 3 puan fazla, çatışma 1,5 katından büyük; yalnız yön doğruysa KISMEN | ayarlandı | ✅ GEÇTİ: tepki süresi uyumlu 489 ms, uyumsuz 602 ms; hata %0.6 / %9.6; ACC çatışması 0.023 / 0.061 |
| V4-18 | Gratton etkisi: uyumsuz denemeden sonra flanker etkisi küçülür | Gratton, Coles & Donchin 1992; Botvinick ve ark. 2001 | ✅ GEÇTİ | flanker etkisi: uyumlu sonrası 118 ms, uyumsuz sonrası 97 ms | uyumsuz denemeden sonra etki en az 10 ms küçük | ayarlandı | ✅ GEÇTİ: flanker etkisi: uyumlu sonrası 123 ms, uyumsuz sonrası 104 ms |
| V4-19 | Hatadan sonra yavaşlama | Rabbitt 1966; Yeung, Botvinick & Cohen 2004 | ✅ GEÇTİ | doğrudan sonra 539 ms, hatadan sonra 593 ms (95 hata sonrası deneme) | hatadan sonraki doğru tepkiler en az 20 ms yavaş (en az 20 örnek) | ayarlandı | ✅ GEÇTİ: doğrudan sonra 543 ms, hatadan sonra 576 ms (82 hata sonrası deneme) |
| V4-20 | Kısa bir stresten sonra kortizol 20-40 dakikada tepe yapar, ~1-2 saatte iner | Dickerson & Kemeny 2004; Kirschbaum ve ark. 1993 | ✅ GEÇTİ | tepe 36. dakikada, başlangıcın 1.9 katı; 120. dakikada artışın %15'i kalıyor | tepe 20-40. dakikada, en az 1,5 kat artış, 2 saatte artışın %30'undan azı kalır | tasarımla | - |
| V4-21 | Kortizolün günlük ritmi: uyanmadan önce tepe, gece yarısı en düşük | Weitzman ve ark. 1971 | ✅ GEÇTİ | tepe saat 8:00, en düşük saat 21:00, oran 4.4 | tepe 06-09 arası, en düşük 21-02 arası, tepe en düşüğün 3 katından fazla | tasarımla | - |
| V4-22 | Deksametazon baskılama testi: gece verilen deksametazon sabah kortizolünü bastırır | Carroll ve ark. 1981 | ✅ GEÇTİ | sabah kortizolü ilaçsız düzeyin %29'i | deksametazondan sonra sabah kortizolü ilaçsız düzeyin %35'inin altında (sağlıklı kişilerde baskılanır) | ayarlandı | ✅ GEÇTİ: sabah kortizolü ilaçsız düzeyin %29'i (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V4-23 | Hipokampus hasarı stresten sonra kortizolü daha yüksek ve uzun tutar | Herman ve ark. 1995; Jacobson & Sapolsky 1991 | ✅ GEÇTİ | lezyonlu/normal kortizol oranı: 60. dk 1.15, 90. dk 1.14; tepe 1.14; yarıya inme 103 / 100 dk | lezyonlularda stresten sonraki 60. ve 90. dakikada kortizol en az %10 yüksek | ayarlandı | ✅ GEÇTİ: lezyonlu/normal kortizol oranı: 60. dk 1.15, 90. dk 1.14; tepe 1.14; yarıya inme 103 / 100 dk (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu bağımsız sınayamıyor) |
| V4-24 | Amigdala hasarı psikolojik strese kortizol yanıtını küçültür | Feldman, Conforti, Itzik & Weidenfeld 1994; Herman ve ark. 2005 | ✅ GEÇTİ | kortizol artışı: normal 0.59, amigdala lezyonu -0.00 | lezyonlularda artış normalin yarısından az | kendiliğinden | - |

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

## Grafikler

### V1-01 Beklenmedik ödülde dopamin patlaması

Durum: ✅ GEÇTİ — ödülde +15.0 Hz

![V1-01](V1-01.png)

### V1-02 Dopamin tepkisinin ödülden ipucuna kayması

Durum: ✅ GEÇTİ — başta ipucu 0.0/ödül 15.0 Hz; sonda ipucu 11.1/ödül 0.0 Hz

![V1-02](V1-02.png)

### V1-04 Beklenen ödül gelmezse tam beklenen anda düşüş

Durum: ✅ GEÇTİ — en düşük nokta ödül anında (-5.0 Hz)

![V1-04](V1-04.png)

### V1-05 Ödül olasılığına göre ölçeklenme

Durum: ✅ GEÇTİ — ipucu: 0.0, 3.2, 5.7, 8.2, 11.1 | ödül: 10.8, 7.3, 4.0, 0.0

![V1-05](V1-05.png)

### V1-07 Sönme: ödül kesilince ipucu tepkisi ve değer söner

Durum: ✅ GEÇTİ — ipucu tepkisi 11.1 → 0.0 Hz; ilk denemede ödül anında -5.0 Hz

![V1-07](V1-07.png)

### V1-08 Engelleme (blocking)

Durum: ✅ GEÇTİ — engellenen 0.00 Hz, kontrol 5.54 Hz

![V1-08](V1-08.png)

### V1-09 İki seçenekli görevde iyi seçeneği öğrenme

Durum: ✅ GEÇTİ — son 20 denemede %94

![V1-09](V1-09.png)

### V1-14 Dopamin yüksekken ödülden, düşükken cezadan daha iyi öğrenme

Durum: ✅ GEÇTİ — yüksek: A-seç 0.96, B-kaçın 0.77; normal: A-seç 0.92, B-kaçın 0.82; düşük: A-seç 0.80, B-kaçın 0.89

![V1-14](V1-14.png)

### V1-15 Kısa eğitimde amaca yönelik, uzun eğitimde alışkanlık davranışı

Durum: ✅ GEÇTİ — kısa eğitim: doyulan/değerli oranı 0.61; uzun eğitim: doyulan/değerli oranı 0.95

![V1-15](V1-15.png)

### V1-16 Gecikmeli ödül hiperbolik biçimde indirgenir

Durum: ✅ GEÇTİ — hiperbolik R²=0.935, üstel R²=0.781

![V1-16](V1-16.png)

### V1-20 Dur sinyali geciktikçe durabilme azalır

Durum: ✅ GEÇTİ — p(tepki): 0.01, 0.19, 0.58, 0.84, 0.94

![V1-20](V1-20.png)

### V2-01 Uyarlanır kazanç: ortam değişince tonik noradrenalin yükselir, uyum sağlanınca düşer

Durum: ✅ GEÇTİ — değişimden önce 0.10, hemen sonra 0.43, 80 deneme sonra 0.13

![V2-01](V2-01.png)

### V2-05 Keşif seçimlerinden önce tonik noradrenalin daha yüksek

Durum: ✅ GEÇTİ — keşif öncesi 0.395, sürdür öncesi 0.116

![V2-05](V2-05.png)

### V2-14 Sabitlenmiş locus coeruleus tersine çevirmeye uyumu yavaşlatır

Durum: ✅ GEÇTİ — değişimden sonraki 40 denemede iyi seçenek: normal LC %33, sabit LC %19

![V2-14](V2-14.png)

### V2-13 Beklenmedik sonuca fazik LC yanıtı; beklenen ödüle yanıt zayıflar

Durum: ✅ GEÇTİ — ilk ödüller 5.3 Hz, öğrenilmiş 1.5 Hz, gelmeyen ödül 6.6 Hz

![V2-13](V2-13.png)

### V2-07 Noradrenalin ile prefrontal kontrol arasında ters U (Yerkes-Dodson)

Durum: ✅ GEÇTİ — SSRT: düşük (LC hasarı) 401 ms, normal 232 ms, orta artış (atomoksetin) 220 ms, yüksek (stres) 461 ms

![V2-07](V2-07.png)

### V2-04 Stres altında amaca yönelik davranıştan alışkanlığa kayış

Durum: ❌ KALDI — kontrol: doyulan/değerli oranı 0.61, değerliye basma %57; stres: doyulan/değerli oranı 0.90, değerliye basma %50

![V2-04](V2-04.png)

### V2-06 Serotonin azalınca gecikmeli ödül daha dik indirgenir

Durum: ✅ GEÇTİ — k: 0.0085 → 0.0136

![V2-06](V2-06.png)

### V2-03 Serotonin nöronları uyarılınca gecikmeli ödül için daha uzun beklenir

Durum: ✅ GEÇTİ — ödül gelmeyen denemelerde bekleme 7.3 → 8.6 s; ödüllü denemelerde ödüle kadar bekleme %100 / %100

![V2-03](V2-03.png)

### V2-09 Sinyal süresi uzadıkça fark etme artar

Durum: ✅ GEÇTİ — isabet: 25 ms %39, 50 ms %90, 500 ms %100; yanlış alarm %10

![V2-09](V2-09.png)

### V3-01 Sönmeden sonra yeniden öğrenme ilk öğrenmeden hızlıdır (savings)

Durum: ✅ GEÇTİ — 0,35 düzeyine ilk öğrenmede 16.0, yeniden öğrenmede 2.0 deneme

![V3-01](V3-01.png)

### V3-02 Sönmeden sonra zaman geçince tepkinin kendiliğinden geri dönmesi

Durum: ✅ GEÇTİ — tepki: hemen 0.10, 1 gün 0.18, 7 gün 0.21 (öğrenme sonu 0.54)

![V3-02](V3-02.png)

### V3-03 Bağlam değişince sönmüş tepkinin geri gelmesi (ABA yenilenme)

Durum: ✅ GEÇTİ — A'da test 0.40, B'de test 0.09 (sönme sonu 0.09)

![V3-03](V3-03.png)

### V3-09 Hipokampus baskılanınca bağlam yenilenmesi kaybolur

Durum: ✅ GEÇTİ — baskılı: A'da test 0.15 (sönme sonu 0.18); normal: 0.40

![V3-09](V3-09.png)

### V3-05 Yer hücreleri: çoğu hücrenin ortamda tek bir ateşleme alanı vardır

Durum: ✅ GEÇTİ — yer hücrelerinin %99'i tek alanlı (ortanca alan 0.06 m²); küçük üç modüldeki grid hücrelerinin %100'i üç ve daha çok alanlı

![V3-05](V3-05.png)

### V3-06 Grid hücreleri: altıgen düzende çok alan, modüller arası aralık oranı ~1,4

Durum: ✅ GEÇTİ — modül aralıkları 0.35, 0.50, 0.71, 1.00, 1.42, 2.02 m (oran 1.42)

![V3-06](V3-06.png)

### V3-07 Su labirentinde gizli platformun yerini öğrenme

Durum: ✅ GEÇTİ — bulma süresi 1. gün 36 s, 5. gün 20 s; sınamada hedef çeyrekte %57

![V3-07](V3-07.png)

### V3-08 Hipokampus lezyonu su labirentinde yer öğrenmeyi bozar

Durum: ✅ GEÇTİ — 5. gün: lezyonlu 38 s, normal 20 s; sınamada hedef çeyrekte lezyonlu %25

![V3-08](V3-08.png)

### V3-04 Unutma eğrisi: hızlı başlayıp yavaşlayan unutma (kuvvet yasası)

Durum: 🟡 KISMEN — hatırlama: 0.33 sa 0.84, 1 sa 0.85, 8.8 sa 0.80, 24 sa 0.76, 48 sa 0.58, 144 sa 0.25, 744 sa 0.15; kuvvet R²=0.67, üstel R²=0.95; kaybın %12'i ilk gün

![V3-04](V3-04.png)

### V3-11 Unutulmuş bir listeyi yeniden öğrenmek yeni bir listeden kolaydır

Durum: 🟡 KISMEN — tek zayıf tekrardan sonra: eski liste 0.32, yeni liste 0.21

![V3-11](V3-11.png)

### V3-10 Öğrenme eğrisi: tekrarla artan, giderek yavaşlayan kazanç

Durum: ✅ GEÇTİ — tekrar başına hatırlama: 0.37, 0.59, 0.67, 0.73, 0.78, 0.78

![V3-10](V3-10.png)

### V3-12 Öğrendikten sonra uyumak, aynı süre uyanık kalmaktan daha iyi korur

Durum: ✅ GEÇTİ — uyku sonrası 0.76, uyanıklık sonrası 0.68

![V3-12](V3-12.png)

### V3-13 Hipokampus hasarında eski anılar yenilerden iyi korunur (Ribot gradyanı)

Durum: ✅ GEÇTİ — hasarlı: 7 gün 0.24, 1 gün 0.22, 1 saat 0.00; sağlam: 7 gün 0.24, 1 gün 0.37, 1 saat 0.65

![V3-13](V3-13.png)

### V3-14 Hipokampus hasarında yeni olay öğrenilemez, alışkanlık öğrenmesi sürer

Durum: ✅ GEÇTİ — kelime çifti: sağlam 0.72, hasarlı 0.00; iyi seçenek: sağlam %97, hasarlı %97

![V3-14](V3-14.png)

### V3-15 Aralıklı tekrar, toplu tekrardan daha kalıcıdır

Durum: ❌ KALDI — toplu 0.28, aralıklı 0.27

![V3-15](V3-15.png)

### V3-16 Uykuda asetilkolin yükselirse olay belleğinin pekişmesi bozulur

Durum: ❌ KALDI — ertesi sabah: plasebo 0.72, fizostigmin 0.72; 6 gün sonra: plasebo 0.35, fizostigmin 0.32

![V3-16](V3-16.png)

### V4-01 Korku koşullanması ve sönmesi

Durum: ✅ GEÇTİ — öğrenme sonu donma %81; sönmenin ilk denemesi %96, son denemeleri %1

![V4-01](V4-01.png)

### V4-06 Korkuda bağlam yenilenmesi: sönme başka kafeste olunca korku geri gelir

Durum: ✅ GEÇTİ — donma: A'da test %100, B'de test %27

![V4-06](V4-06.png)

### V4-07 Hipokampus baskılanınca korku yenilenmesi kaybolur

Durum: ✅ GEÇTİ — baskılı: A'da test %35, B'de test %35; normal A'da test %100

![V4-07](V4-07.png)

### V4-09 IL (vmPFC) lezyonu: sönme oturumda olur ama ertesi gün hatırlanmaz

Durum: ✅ GEÇTİ — lezyonlu: sönme %96 → %30, ertesi gün %82; normal ertesi gün %36

![V4-09](V4-09.png)

### V4-11 Korkuda kendiliğinden geri dönüş: sönmeden sonra zaman geçince korku kısmen döner

Durum: ✅ GEÇTİ — donma: hemen (2 dk) %1, 1 gün %36, 7 gün %36 (öğrenme sonu %81)

![V4-11](V4-11.png)

### V4-08 Yeniden başlatma: sönmeden sonra habersiz şoklar korkuyu geri getirir (aynı kafeste)

Durum: ✅ GEÇTİ — donma: şok A'da %100, şok B'de %36, şok yok %36

![V4-08](V4-08.png)

### V4-04 Korkuda engelleme: önceden şoku haber veren ses, yeni sesin öğrenilmesini engeller

Durum: ✅ GEÇTİ — Y'ye donma: engelleme %12, kontrol %39

![V4-04](V4-04.png)

### V4-05 Şok şiddeti arttıkça koşullanmış korku artar

Durum: ✅ GEÇTİ — donma: şiddet 0.3: %17, şiddet 0.6: %34, şiddet 1: %56

![V4-05](V4-05.png)

### V4-10 Hipokampus lezyonu bağlam korkusunu bozar, sese korku kalır

Durum: ✅ GEÇTİ — sese: normal %56, lezyonlu %55; kafese: normal %37, lezyonlu %0

![V4-10](V4-10.png)

### V4-12 Amigdala/hipokampus çift ayrışması: korku tepkisi ile 'ne olduğunu bilme' ayrı

Durum: ✅ GEÇTİ — normal: tepki %55, hatırlama %100; amigdala lezyonu: tepki %0, hatırlama %100; hipokampus lezyonu: tepki %55, hatırlama %0

![V4-12](V4-12.png)

### V4-13 Duygusal olaylar zamanla nötrlerden daha iyi hatırlanır

Durum: ✅ GEÇTİ — 30 dk: duygusal %79, nötr %85; 1 hafta: duygusal %28, nötr %8

![V4-13](V4-13.png)

### V4-14 Propranolol ve amigdala hasarı duygusal bellek üstünlüğünü kaldırır

Durum: ✅ GEÇTİ — 1 haftada duygusal-nötr farkı: plasebo +20 puan, propranolol -1 puan, amigdala lezyonu -5 puan

![V4-14](V4-14.png)

### V4-02 Kayıptan kaçınma: kayıp, aynı büyüklükteki kazancın yaklaşık 2 katı ağır gelir

Durum: ✅ GEÇTİ — ortanca λ = 2.05 (kişiler arası 1.59-2.77)

![V4-02](V4-02.png)

### V4-15 Amigdala hasarı kayıptan kaçınmayı ortadan kaldırır

Durum: ✅ GEÇTİ — ortanca λ: amigdala lezyonu 1.04, normal 2.05

![V4-15](V4-15.png)

### V4-16 Propranolol (beta-bloker) kayıptan kaçınmayı azaltır

Durum: ✅ GEÇTİ — ortanca λ: propranolol 1.04, plasebo 2.05

![V4-16](V4-16.png)

### V4-03 Uzun ufukta daha çok yönlü keşif (az bilinen seçeneği deneme)

Durum: ✅ GEÇTİ — bilgi primi: ufuk 1'de +0.6, ufuk 6'da +2.8 puan (fark 2.2); seçim keskinliği ufuk 1: 0.13, ufuk 6: 0.13

![V4-03](V4-03.png)

### V4-17 Flanker etkisi: uyumsuz yan oklar tepkiyi yavaşlatır, hatayı ve ACC çatışmasını artırır

Durum: ✅ GEÇTİ — tepki süresi uyumlu 490 ms, uyumsuz 598 ms; hata %0.5 / %11.2; ACC çatışması 0.025 / 0.060

![V4-17](V4-17.png)

### V4-18 Gratton etkisi: uyumsuz denemeden sonra flanker etkisi küçülür

Durum: ✅ GEÇTİ — flanker etkisi: uyumlu sonrası 118 ms, uyumsuz sonrası 97 ms

![V4-18](V4-18.png)

### V4-19 Hatadan sonra yavaşlama

Durum: ✅ GEÇTİ — doğrudan sonra 539 ms, hatadan sonra 593 ms (95 hata sonrası deneme)

![V4-19](V4-19.png)

### V4-20 Kısa bir stresten sonra kortizol 20-40 dakikada tepe yapar, ~1-2 saatte iner

Durum: ✅ GEÇTİ — tepe 36. dakikada, başlangıcın 1.9 katı; 120. dakikada artışın %15'i kalıyor

![V4-20](V4-20.png)

### V4-21 Kortizolün günlük ritmi: uyanmadan önce tepe, gece yarısı en düşük

Durum: ✅ GEÇTİ — tepe saat 8:00, en düşük saat 21:00, oran 4.4

![V4-21](V4-21.png)

### V4-22 Deksametazon baskılama testi: gece verilen deksametazon sabah kortizolünü bastırır

Durum: ✅ GEÇTİ — sabah kortizolü ilaçsız düzeyin %29'i

![V4-22](V4-22.png)

### V4-23 Hipokampus hasarı stresten sonra kortizolü daha yüksek ve uzun tutar

Durum: ✅ GEÇTİ — lezyonlu/normal kortizol oranı: 60. dk 1.15, 90. dk 1.14; tepe 1.14; yarıya inme 103 / 100 dk

![V4-23](V4-23.png)

### V4-24 Amigdala hasarı psikolojik strese kortizol yanıtını küçültür

Durum: ✅ GEÇTİ — kortizol artışı: normal 0.59, amigdala lezyonu -0.00

![V4-24](V4-24.png)
