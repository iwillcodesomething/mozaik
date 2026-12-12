# Doğruluk tablosu

Doğruluk her zaman **"kaç bilinen bulguyu tekrar üretiyor"** ile ölçülür. Tablo `python -m mozaik.validation --update-docs` ile üretilir; GitHub Actions her çalıştırmada aynı testleri baştan koşar, tabloyu iş özetine yazar ve grafikleri **mozaik-rapor** dosyası olarak yükler.

**Durumlar:** ✅ GEÇTİ · 🟡 KISMEN (yön doğru, ölçüt tam tutmadı) · ❌ KALDI · ⬜ DENENMEDİ (sonraki sürümün hedefi)

**"Nasıl" sütunu (dürüstlük için):**
- *kendiliğinden*: mekanizmadan kendiliğinden çıkıyor, bu test için hiçbir şey ayarlanmadı
- *ayarlandı*: parametre bu hedefi tutturmak için seçildi
- *tasarımla*: mekanizmanın tanımında zaten var (yine de bütün sistemde çalıştığı test ediliyor)

**Gerileme kuralı:** `docs/dogruluk.json` içinde geçtiği kayıtlı bir bulgu sonraki bir değişiklikte geçmezse CI kırmızı olur.

Bulgu adına dokununca grafiği açılır.

<!-- DOGRULUK-TABLOSU:BASLA -->
**Toplam: denenen 23 bulgunun 22 tanesi geçti (listedeki 36 bulgunun 22 tanesi).**

| Sürüm | Geçti | Kısmen | Kaldı | Denenmedi |
|---|---|---|---|---|
| V1 | 22 | 0 | 1 | 0 |
| V2 | 0 | 0 | 0 | 4 |
| V3 | 0 | 0 | 0 | 5 |
| V4 | 0 | 0 | 0 | 2 |
| V6 | 0 | 0 | 0 | 1 |
| V11 | 0 | 0 | 0 | 1 |

| Kod | Bulgu | Kaynak | Durum | Ölçülen | Ölçüt | Nasıl |
|---|---|---|---|---|---|---|
| V1-01 | [Beklenmedik ödülde dopamin patlaması](rapor/V1-01.png) | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | ödülde +15.0 Hz | ödülde taban çizgisinin en az 5 Hz üstü | tasarımla |
| V1-02 | [Dopamin tepkisinin ödülden ipucuna kayması](rapor/V1-02.png) | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | başta ipucu 0.0/ödül 15.0 Hz; sonda ipucu 11.1/ödül 0.0 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | kendiliğinden |
| V1-03 | Tamamen beklenen ödüle tepki yok | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | +0.00 Hz | eğitimden sonra ödüldeki tepki \|x\| < 1 Hz | kendiliğinden |
| V1-04 | [Beklenen ödül gelmezse tam beklenen anda düşüş](rapor/V1-04.png) | Schultz, Dayan & Montague 1997 | ✅ GEÇTİ | en düşük nokta ödül anında (-5.0 Hz) | düşüş beklenen ödül anında ve en az 2 Hz | kendiliğinden |
| V1-05 | [Ödül olasılığına göre ölçeklenme](rapor/V1-05.png) | Fiorillo, Tobler & Schultz 2003 | ✅ GEÇTİ | ipucu: 0.0, 3.2, 5.7, 8.2, 11.1 \| ödül: 10.8, 7.3, 4.0, 0.0 | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır | kendiliğinden |
| V1-06 | Olumsuz hatanın ateşlemede daha dar aralıkta kodlanması | Bayer & Glimcher 2005 | ✅ GEÇTİ | +1 hata: +15.0 Hz, -1 hata: -5.0 Hz (oran 3.0) | olumlu tepki aralığı olumsuzun en az 2 katı | tasarımla |
| V1-07 | [Sönme: ödül kesilince ipucu tepkisi ve değer söner](rapor/V1-07.png) | Pavlov 1927; Pan ve ark. 2008 | ✅ GEÇTİ | ipucu tepkisi 11.1 → 0.0 Hz; ilk denemede ödül anında -5.0 Hz | 150 denemede ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında düşüş olur | kendiliğinden |
| V1-08 | [Engelleme (blocking)](rapor/V1-08.png) | Kamin 1969; Waelti, Dickinson & Schultz 2001 | ✅ GEÇTİ | engellenen 0.00 Hz, kontrol 5.54 Hz | engellenen ipucunun tepkisi kontrolün yarısından az | kendiliğinden |
| V1-09 | [İki seçenekli görevde iyi seçeneği öğrenme](rapor/V1-09.png) | Sutton & Barto 1998; Daw ve ark. 2006 | ✅ GEÇTİ | son 20 denemede %97 | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | kendiliğinden |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | Cools ve ark. 2002 | ✅ GEÇTİ | değişimden hemen sonra %4, 80 deneme sonra %79 | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 | kendiliğinden |
| V1-11 | Kazanınca aynı seçimde kalma, kaybedince kalmaktan daha sık | Worthy ve ark. 2013 | ✅ GEÇTİ | kazan-kal %89, kaybet-kal %79 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | kendiliğinden |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | Worthy ve ark. 2013; den Ouden ve ark. 2013 | ❌ KALDI | kaybet-değiştir %21 | insanlarda yaklaşık %30-60 | - |
| V1-13 | Deneyim arttıkça keşif azalır | Daw ve ark. 2006 | ✅ GEÇTİ | ilk 20 denemede değiştirme %29, 80-100 arası %5 | baştaki değiştirme oranı en az 10 puan yüksek | kendiliğinden |
| V1-14 | [Dopamin yüksekken ödülden, düşükken cezadan daha iyi öğrenme](rapor/V1-14.png) | Frank, Seeberger & O'Reilly 2004 | ✅ GEÇTİ | yüksek: A-seç 0.96, B-kaçın 0.71; normal: A-seç 0.88, B-kaçın 0.76; düşük: A-seç 0.78, B-kaçın 0.80 | yüksek dopaminde A-seç > B-kaçın, düşük dopaminde B-kaçın > A-seç | tasarımla |
| V1-15 | [Kısa eğitimde amaca yönelik, uzun eğitimde alışkanlık davranışı](rapor/V1-15.png) | Adams 1982; Tricomi, Balleine & O'Doherty 2009 | ✅ GEÇTİ | kısa eğitim: doyulan/değerli oranı 0.51; uzun eğitim: doyulan/değerli oranı 0.93 | kısa eğitimde oran < 0.7, uzun eğitimde > 0.85 | ayarlandı |
| V1-16 | [Gecikmeli ödül hiperbolik biçimde indirgenir](rapor/V1-16.png) | Mazur 1987; Kirby 1997 | ✅ GEÇTİ | hiperbolik R²=0.935, üstel R²=0.781 | hiperbolik uyum üstelden iyi ve R² > 0.85 | tasarımla |
| V1-17 | Ortak gecikme eklenince tercih tersine döner | Ainslie 1975; Kirby & Herrnstein 1995 | ✅ GEÇTİ | bugün 80 / 30 gün sonra 100: büyük-geç %32; 90 gün sonra 80 / 120 gün sonra 100: büyük-geç %67 | yakın çiftte küçük-erken, uzak çiftte büyük-geç tercih edilir | kendiliğinden |
| V1-18 | Lateral PFC zayıflayınca seçim dürtüselleşir | Figner ve ark. 2010; McClure ve ark. 2004 | ✅ GEÇTİ | k: 0.0085 → 0.0145 | PFC gücü yarıya inince k en az %30 artar | kendiliğinden |
| V1-19 | İndirgeme katsayısı insan aralığında | Kirby, Petry & Bickel 1999 | ✅ GEÇTİ | k = 0.0085/gün | sağlıklı yetişkinlerde büyük miktarlar için ~0.002-0.05/gün | ayarlandı |
| V1-20 | [Dur sinyali geciktikçe durabilme azalır](rapor/V1-20.png) | Logan & Cowan 1984 | ✅ GEÇTİ | p(tepki): 0.01, 0.14, 0.62, 0.81, 0.94 | gecikmeyle artar (en az 0.5 puan) | kendiliğinden |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | Logan & Cowan 1984 | ✅ GEÇTİ | durdurulamayan 486 ms, normal 532 ms | durdurulamayan tepki süresi < normal tepki süresi | kendiliğinden |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | Verbruggen ve ark. 2019 | ✅ GEÇTİ | SSRT = 226 ms | sağlıklı yetişkinlerde ~150-300 ms | ayarlandı |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | Aron ve ark. 2003 | ✅ GEÇTİ | SSRT 226 → 349 ms | rIFG gücü azalınca SSRT en az 20 ms uzar | kendiliğinden |
| V2-01 | Uyarılmaya göre keşif/sürdür geçişi (uyarlanır kazanç) | Aston-Jones & Cohen 2005 | ⬜ DENENMEDİ |  |  | - |
| V2-02 | Uzun ufukta daha çok yönlü keşif | Wilson ve ark. 2014 | ⬜ DENENMEDİ |  |  | - |
| V2-03 | Serotonin azalınca sabırsızlık artar | Miyazaki ve ark. 2014 | ⬜ DENENMEDİ |  |  | - |
| V2-04 | Stres altında alışkanlığa kayış | Schwabe & Wolf 2009 | ⬜ DENENMEDİ |  |  | - |
| V3-01 | Yeniden öğrenmede hızlanma (savings) | Napier ve ark. 1992 | ⬜ DENENMEDİ |  |  | - |
| V3-02 | Sönmeden sonra kendiliğinden geri dönüş | Pavlov 1927; Bouton 2004 | ⬜ DENENMEDİ |  |  | - |
| V3-03 | Bağlam değişince sönmüş tepkinin geri gelmesi (renewal) | Bouton 2004 | ⬜ DENENMEDİ |  |  | - |
| V3-04 | Ebbinghaus unutma eğrisi | Ebbinghaus 1885 | ⬜ DENENMEDİ |  |  | - |
| V3-05 | Yer hücreleri ve yer bulma | O'Keefe & Dostrovsky 1971; Morris 1984 | ⬜ DENENMEDİ |  |  | - |
| V4-01 | Korku koşullanması ve sönmesi | LeDoux 2000; Milad & Quirk 2002 | ⬜ DENENMEDİ |  |  | - |
| V4-02 | Kayıptan kaçınma (kayıp ~2 kat ağır) | Kahneman & Tversky 1979 | ⬜ DENENMEDİ |  |  | - |
| V6-01 | Uzaktaki ödüle yaklaşırken dopamin rampası | Howe ve ark. 2013 | ⬜ DENENMEDİ |  |  | - |
| V11-01 | Büyüklük etkisi: büyük ödüller daha az indirgenir | Green, Myerson & McFadden 1997 | ⬜ DENENMEDİ |  |  | - |

**Açıklamalar:**

- **V1-12**: Model insanlardan daha ısrarcı: Go/NoGo ağırlıkları ayrıştıktan sonra seçim fazla kararlı hale geliyor. V2'de noradrenalin (uyarılma) ile keşif ayarı bunu düzeltmek için ilk aday.
- **V1-14**: Geçti, ama düşük dopamindeki fark çok küçük (0.01); insan verisinde daha belirgin.
- **V1-15**: Alışkanlığa geçiş hızı (habit_trials) bu bulguya göre seçildi.
- **V1-16**: Biçim, striatumdaki farklı indirgeme hızlarına sahip birimler topluluğundan geliyor (Tanaka ve ark. 2004).
<!-- DOGRULUK-TABLOSU:BITIR -->
