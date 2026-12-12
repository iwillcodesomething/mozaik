# Mozaik doğruluk raporu

Bu rapor GitHub Actions'ta her çalıştırmada yeniden üretilir.

**Toplam: denenen 36 bulgunun 36 tanesi geçti (listedeki 46 bulgunun 36 tanesi).**

| Sürüm | Geçti | Kısmen | Kaldı | Denenmedi |
|---|---|---|---|---|
| V1 | 23 | 0 | 0 | 0 |
| V4 | 0 | 0 | 0 | 3 |
| V3 | 0 | 0 | 0 | 5 |
| V6 | 0 | 0 | 0 | 1 |
| V11 | 0 | 0 | 0 | 1 |
| V2 | 13 | 0 | 0 | 0 |

| Kod | Bulgu | Kaynak | Durum | Ölçülen | Ölçüt | Nasıl |
|---|---|---|---|---|---|---|
| V1-01 | Beklenmedik ödülde dopamin patlaması | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | ödülde +15.0 Hz | ödülde taban çizgisinin en az 5 Hz üstü | tasarımla |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | başta ipucu 0.0/ödül 15.0 Hz; sonda ipucu 11.1/ödül 0.0 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | kendiliğinden |
| V1-03 | Tamamen beklenen ödüle tepki yok | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | +0.00 Hz | eğitimden sonra ödüldeki tepki \|x\| < 1 Hz | kendiliğinden |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | en düşük nokta ödül anında (-5.0 Hz) | düşüş beklenen ödül anında ve en az 2 Hz | kendiliğinden |
| V1-05 | Ödül olasılığına göre ölçeklenme | Fiorillo, Tobler & Schultz 2003 | ✅ GEÇTİ | ipucu: 0.0, 3.2, 5.7, 8.2, 11.1 \| ödül: 10.8, 7.3, 4.0, 0.0 | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır | kendiliğinden |
| V1-06 | Olumsuz hatanın ateşlemede daha dar aralıkta kodlanması | Bayer & Glimcher 2005 | ✅ GEÇTİ | +1 hata: +15.0 Hz, -1 hata: -5.0 Hz (oran 3.0) | olumlu tepki aralığı olumsuzun en az 2 katı | tasarımla |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | Pavlov 1927; Pan ve ark. 2008 | ✅ GEÇTİ | ipucu tepkisi 11.1 → 0.0 Hz; ilk denemede ödül anında -5.0 Hz | 150 denemede ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında düşüş olur | kendiliğinden |
| V1-08 | Engelleme (blocking) | Kamin 1969; Waelti, Dickinson & Schultz 2001 | ✅ GEÇTİ | engellenen 0.00 Hz, kontrol 5.54 Hz | engellenen ipucunun tepkisi kontrolün yarısından az | kendiliğinden |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | Sutton & Barto 1998; Daw ve ark. 2006 | ✅ GEÇTİ | son 20 denemede %90 | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | kendiliğinden |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | Cools ve ark. 2002 | ✅ GEÇTİ | değişimden hemen sonra %12, 80 deneme sonra %88 | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 | kendiliğinden |
| V1-11 | Kazanınca aynı seçimde kalma, kaybedince kalmaktan daha sık | Worthy ve ark. 2013 | ✅ GEÇTİ | kazan-kal %86, kaybet-kal %69 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | kendiliğinden |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | Worthy ve ark. 2013; den Ouden ve ark. 2013 | ✅ GEÇTİ | kaybet-değiştir %31 | insanlarda yaklaşık %30-60 | ayarlandı |
| V1-13 | Deneyim arttıkça keşif azalır | Daw ve ark. 2006 | ✅ GEÇTİ | ilk 20 denemede değiştirme %29, 80-100 arası %15 | baştaki değiştirme oranı en az 10 puan yüksek | kendiliğinden |
| V1-14 | Dopamin yüksekken ödülden, düşükken cezadan daha iyi öğrenme | Frank, Seeberger & O'Reilly 2004 | ✅ GEÇTİ | yüksek: A-seç 0.94, B-kaçın 0.76; normal: A-seç 0.91, B-kaçın 0.83; düşük: A-seç 0.80, B-kaçın 0.89 | yüksek dopaminde A-seç > B-kaçın, düşük dopaminde B-kaçın > A-seç | tasarımla |
| V1-15 | Kısa eğitimde amaca yönelik, uzun eğitimde alışkanlık davranışı | Adams 1982; Tricomi, Balleine & O'Doherty 2009 | ✅ GEÇTİ | kısa eğitim: doyulan/değerli oranı 0.57; uzun eğitim: doyulan/değerli oranı 1.03 | kısa eğitimde oran < 0.7, uzun eğitimde > 0.85 | ayarlandı |
| V1-16 | Gecikmeli ödül hiperbolik biçimde indirgenir | Mazur 1987; Kirby 1997 | ✅ GEÇTİ | hiperbolik R²=0.935, üstel R²=0.781 | hiperbolik uyum üstelden iyi ve R² > 0.85 | tasarımla |
| V1-17 | Ortak gecikme eklenince tercih tersine döner | Ainslie 1975; Kirby & Herrnstein 1995 | ✅ GEÇTİ | bugün 80 / 30 gün sonra 100: büyük-geç %32; 90 gün sonra 80 / 120 gün sonra 100: büyük-geç %67 | yakın çiftte küçük-erken, uzak çiftte büyük-geç tercih edilir | kendiliğinden |
| V1-18 | Lateral PFC zayıflayınca seçim dürtüselleşir | Figner ve ark. 2010; McClure ve ark. 2004 | ✅ GEÇTİ | k: 0.0085 → 0.0145 | PFC gücü yarıya inince k en az %30 artar | kendiliğinden |
| V1-19 | İndirgeme katsayısı insan aralığında | Kirby, Petry & Bickel 1999 | ✅ GEÇTİ | k = 0.0085/gün | sağlıklı yetişkinlerde büyük miktarlar için ~0.002-0.05/gün | ayarlandı |
| V1-20 | Dur sinyali geciktikçe durabilme azalır | Logan & Cowan 1984 | ✅ GEÇTİ | p(tepki): 0.01, 0.14, 0.62, 0.81, 0.94 | gecikmeyle artar (en az 0.5 puan) | kendiliğinden |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | Logan & Cowan 1984 | ✅ GEÇTİ | durdurulamayan 486 ms, normal 532 ms | durdurulamayan tepki süresi < normal tepki süresi | kendiliğinden |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | Verbruggen ve ark. 2019 | ✅ GEÇTİ | SSRT = 226 ms | sağlıklı yetişkinlerde ~150-300 ms | ayarlandı |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | Aron ve ark. 2003 | ✅ GEÇTİ | SSRT 226 → 349 ms | rIFG gücü azalınca SSRT en az 20 ms uzar | kendiliğinden |
| V4-03 | Uzun ufukta daha çok yönlü keşif (önce V2-02 olarak planlandı; frontal kutup/ACC ile V4'e ertelendi) | Wilson ve ark. 2014 | ⬜ DENENMEDİ |  |  | - |
| V3-01 | Yeniden öğrenmede hızlanma (savings) | Napier ve ark. 1992 | ⬜ DENENMEDİ |  |  | - |
| V3-02 | Sönmeden sonra kendiliğinden geri dönüş | Pavlov 1927; Bouton 2004 | ⬜ DENENMEDİ |  |  | - |
| V3-03 | Bağlam değişince sönmüş tepkinin geri gelmesi (renewal) | Bouton 2004 | ⬜ DENENMEDİ |  |  | - |
| V3-04 | Ebbinghaus unutma eğrisi | Ebbinghaus 1885 | ⬜ DENENMEDİ |  |  | - |
| V3-05 | Yer hücreleri ve yer bulma | O'Keefe & Dostrovsky 1971; Morris 1984 | ⬜ DENENMEDİ |  |  | - |
| V4-01 | Korku koşullanması ve sönmesi | LeDoux 2000; Milad & Quirk 2002 | ⬜ DENENMEDİ |  |  | - |
| V4-02 | Kayıptan kaçınma (kayıp ~2 kat ağır) | Kahneman & Tversky 1979 | ⬜ DENENMEDİ |  |  | - |
| V6-01 | Uzaktaki ödüle yaklaşırken dopamin rampası | Howe ve ark. 2013 | ⬜ DENENMEDİ |  |  | - |
| V11-01 | Büyüklük etkisi: büyük ödüller daha az indirgenir | Green, Myerson & McFadden 1997 | ⬜ DENENMEDİ |  |  | - |
| V2-01 | Uyarlanır kazanç: ortam değişince tonik noradrenalin yükselir, uyum sağlanınca düşer | Aston-Jones & Cohen 2005 | ✅ GEÇTİ | değişimden önce 0.14, hemen sonra 0.42, 80 deneme sonra 0.14 | değişimden sonraki 20 denemede önceki 20'nin en az 1,5 katı; sonra yeniden düşer | kendiliğinden |
| V2-05 | Keşif seçimlerinden önce tonik noradrenalin daha yüksek | Jepma & Nieuwenhuis 2011 | ✅ GEÇTİ | keşif öncesi 0.413, sürdür öncesi 0.121 | keşif öncesi en az %20 yüksek | tasarımla |
| V2-14 | Sabitlenmiş locus coeruleus tersine çevirmeye uyumu yavaşlatır | Yu & Dayan 2005; Jepma ve ark. 2016 | ✅ GEÇTİ | değişimden sonraki 40 denemede iyi seçenek: normal LC %34, sabit LC %19 | normal LC en az 3 puan daha hızlı uyum sağlar | kendiliğinden |
| V2-13 | Beklenmedik sonuca fazik LC yanıtı; beklenen ödüle yanıt zayıflar | Bouret & Sara 2004; Preuschoff ve ark. 2011 | ✅ GEÇTİ | ilk ödüller 5.3 Hz, öğrenilmiş 1.5 Hz, gelmeyen ödül 6.6 Hz | beklenmedik ödül ve beklenmedik yokluk, öğrenilmiş ödülün en az 1,5 katı | tasarımla |
| V2-07 | Noradrenalin ile prefrontal kontrol arasında ters U (Yerkes-Dodson) | Arnsten 2009; Yerkes & Dodson 1908 | ✅ GEÇTİ | SSRT: düşük (LC hasarı) 393 ms, normal 226 ms, orta artış (atomoksetin) 196 ms, yüksek (stres) 440 ms | hem çok düşük hem çok yüksek noradrenalinde SSRT, en iyi düzeyden en az 20 ms uzun | tasarımla |
| V2-08 | Noradrenalin geri alım engelleyici (atomoksetin) durdurmayı hızlandırır, normal tepki hızını değiştirmez | Chamberlain ve ark. 2006 | ✅ GEÇTİ | SSRT 226 → 196 ms; normal tepki 532 → 527 ms | SSRT en az 10 ms kısalır, normal tepki süresi 20 ms'den az değişir | ayarlandı |
| V2-04 | Stres altında amaca yönelik davranıştan alışkanlığa kayış | Schwabe & Wolf 2009, 2010 | ✅ GEÇTİ | kontrol: doyulan/değerli oranı 0.57, değerliye basma %63; stres: doyulan/değerli oranı 0.85, değerliye basma %52 | stres oranı en az 0,2 artırır; değerli yiyeceğe basma %50'nin üstünde kalır | ayarlandı |
| V2-06 | Serotonin azalınca gecikmeli ödül daha dik indirgenir | Schweighofer ve ark. 2008 | ✅ GEÇTİ | k: 0.0085 → 0.0136 | serotonin azalınca k en az %30 artar | tasarımla |
| V2-03 | Serotonin nöronları uyarılınca gecikmeli ödül için daha uzun beklenir | Miyazaki ve ark. 2014, 2018 | ✅ GEÇTİ | ödül gelmeyen denemelerde bekleme 7.4 → 8.6 s; ödüllü denemelerde ödüle kadar bekleme %100 / %100 | uyarım bekleme süresini en az 0,5 s uzatır; ödüllü denemelerin %90'ından fazlasında ödüle kadar beklenir | tasarımla |
| V2-09 | Sinyal süresi uzadıkça fark etme artar | McGaughy & Sarter 1995 | ✅ GEÇTİ | isabet: 25 ms %41, 50 ms %88, 500 ms %100; yanlış alarm %10 | isabet süreyle artar; yanlış alarm %30'un altında | kendiliğinden |
| V2-10 | Dikkat dağıtıcı fark etmeyi azaltır | McGaughy & Sarter 1995; St. Peters ve ark. 2011 | ✅ GEÇTİ | ortalama isabet %76 → %70; yanlış alarm %10 → %18 | dikkat dağıtıcı ortalama isabeti en az 5 puan düşürür | tasarımla |
| V2-11 | Bazal önbeyin kolinerjik hasarı isabeti düşürür, doğru reddi korur | McGaughy, Kaiser & Sarter 1996 | ✅ GEÇTİ | ortalama isabet %76 → %43; yanlış alarm %10 → %10 | isabet en az 20 puan düşer; yanlış alarm 10 puandan az değişir | kendiliğinden |
| V2-12 | Dikkat dağıtıcı varken kortikal asetilkolin artar | St. Peters ve ark. 2011; Sarter, Gehring & Kozak 2006 | ✅ GEÇTİ | asetilkolin düzeyi 1.50 → 1.80 (normal dinlenme = 1) | dikkat dağıtıcıyla en az %10 artar | tasarımla |

**Açıklamalar:**

- **V1-12**: V1'de %21 ile kalmıştı (model fazla ısrarcıydı). V2'de kayıp sürprizi locus coeruleus'u uyarıyor, yükselen noradrenalin bir sonraki seçimde kazancı düşürüyor. LC parametreleri bu aralığa girecek biçimde seçildi.
- **V1-15**: Alışkanlığa geçiş hızı (habit_trials) bu bulguya göre seçildi.
- **V1-16**: Biçim, striatumdaki farklı indirgeme hızlarına sahip birimler topluluğundan geliyor (Tanaka ve ark. 2004).
- **V2-01**: LC, sonuç sürprizinin hızlı ortalamasını yavaş ortalamasıyla karşılaştırıyor (Yu & Dayan 2005).
- **V2-05**: Yüksek noradrenalinin seçim kazancını düşürmesi modele konuldu; ölçülen, bunun davranışta görünmesi.
- **V2-13**: LC işaretsiz sürprizle (|tahmin hatası|) sürülüyor; bu V2'de VTA'dan kısayolla geliyor.
- **V2-07**: Ters U biçimi prefrontal modele doğrudan konuldu; burada sınanan, durdurma davranışına doğru yansıması.
- **V2-08**: Ters U'nun tepe noktası (ne_opt=1,4) bu bulguyu verecek biçimde normalin biraz üstüne kondu.
- **V2-04**: Mekanizma: stres LC üzerinden noradrenalini yükseltiyor; bu prefrontal amaç değerlerini zayıflatıyor ve seçim kazancını düşürüyor. Yalnız test sırasındaki stres modellendi (Schwabe & Wolf 2010); eğitim öncesi stres (2009) henüz modelde etkisiz. Stres düzeyi 1 seçildi; 1,5'te seçim kazancı o kadar düşüyor ki değerli yiyeceğe basma da %49'a iniyordu.
- **V2-06**: İnsan verisi karışık: Schweighofer ve ark. 2008 etki buldu, Crockett ve ark. 2010 bulamadı. Model, serotoninin gecikmeleri kısa hissettirdiği varsayımını kullanıyor (Doya 2002).
- **V2-03**: Serotoninin 'ödül gelecek' önsel inancını artırdığı varsayımı (Miyazaki ve ark. 2018) modele konuldu.
- **V2-09**: Eşik ve sinyal kazancı, kabaca sıçan verisine (kısa sinyalde düşük, uzunda yüksek isabet) benzeyecek biçimde seçildi. Uzun sinyalde isabet %100'e dayanıyor; sıçanlarda yaklaşık %85-90.
- **V2-10**: Dikkat dağıtıcının hedefle işlem kaynağı için yarışması (bölücü normalleştirme) modele konuldu.
- **V2-12**: Prefrontal korteksin dikkat dağıtıcı varken bazal önbeyinden daha çok asetilkolin istemesi modele konuldu ('dikkat çabası').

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

Durum: ✅ GEÇTİ — son 20 denemede %90

![V1-09](V1-09.png)

### V1-14 Dopamin yüksekken ödülden, düşükken cezadan daha iyi öğrenme

Durum: ✅ GEÇTİ — yüksek: A-seç 0.94, B-kaçın 0.76; normal: A-seç 0.91, B-kaçın 0.83; düşük: A-seç 0.80, B-kaçın 0.89

![V1-14](V1-14.png)

### V1-15 Kısa eğitimde amaca yönelik, uzun eğitimde alışkanlık davranışı

Durum: ✅ GEÇTİ — kısa eğitim: doyulan/değerli oranı 0.57; uzun eğitim: doyulan/değerli oranı 1.03

![V1-15](V1-15.png)

### V1-16 Gecikmeli ödül hiperbolik biçimde indirgenir

Durum: ✅ GEÇTİ — hiperbolik R²=0.935, üstel R²=0.781

![V1-16](V1-16.png)

### V1-20 Dur sinyali geciktikçe durabilme azalır

Durum: ✅ GEÇTİ — p(tepki): 0.01, 0.14, 0.62, 0.81, 0.94

![V1-20](V1-20.png)

### V2-01 Uyarlanır kazanç: ortam değişince tonik noradrenalin yükselir, uyum sağlanınca düşer

Durum: ✅ GEÇTİ — değişimden önce 0.14, hemen sonra 0.42, 80 deneme sonra 0.14

![V2-01](V2-01.png)

### V2-05 Keşif seçimlerinden önce tonik noradrenalin daha yüksek

Durum: ✅ GEÇTİ — keşif öncesi 0.413, sürdür öncesi 0.121

![V2-05](V2-05.png)

### V2-14 Sabitlenmiş locus coeruleus tersine çevirmeye uyumu yavaşlatır

Durum: ✅ GEÇTİ — değişimden sonraki 40 denemede iyi seçenek: normal LC %34, sabit LC %19

![V2-14](V2-14.png)

### V2-13 Beklenmedik sonuca fazik LC yanıtı; beklenen ödüle yanıt zayıflar

Durum: ✅ GEÇTİ — ilk ödüller 5.3 Hz, öğrenilmiş 1.5 Hz, gelmeyen ödül 6.6 Hz

![V2-13](V2-13.png)

### V2-07 Noradrenalin ile prefrontal kontrol arasında ters U (Yerkes-Dodson)

Durum: ✅ GEÇTİ — SSRT: düşük (LC hasarı) 393 ms, normal 226 ms, orta artış (atomoksetin) 196 ms, yüksek (stres) 440 ms

![V2-07](V2-07.png)

### V2-04 Stres altında amaca yönelik davranıştan alışkanlığa kayış

Durum: ✅ GEÇTİ — kontrol: doyulan/değerli oranı 0.57, değerliye basma %63; stres: doyulan/değerli oranı 0.85, değerliye basma %52

![V2-04](V2-04.png)

### V2-06 Serotonin azalınca gecikmeli ödül daha dik indirgenir

Durum: ✅ GEÇTİ — k: 0.0085 → 0.0136

![V2-06](V2-06.png)

### V2-03 Serotonin nöronları uyarılınca gecikmeli ödül için daha uzun beklenir

Durum: ✅ GEÇTİ — ödül gelmeyen denemelerde bekleme 7.4 → 8.6 s; ödüllü denemelerde ödüle kadar bekleme %100 / %100

![V2-03](V2-03.png)

### V2-09 Sinyal süresi uzadıkça fark etme artar

Durum: ✅ GEÇTİ — isabet: 25 ms %41, 50 ms %88, 500 ms %100; yanlış alarm %10

![V2-09](V2-09.png)
