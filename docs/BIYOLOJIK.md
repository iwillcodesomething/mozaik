# Biyolojik katman: gerçekten ateşleyen nöronlardan bir beyin iskeleti

*13 Aralık 2026. Dal: `biyolojik-katman`. Bu belge neyin çalıştığını ve neyin henüz çalışmadığını dürüstçe yazar.*

## Ne yapıldı

Eski Mozaik (V1–V4) her bölgeyi birkaç formülle temsil ediyordu, içinde nöron yoktu (bkz. [GERCEKCILIK.md](GERCEKCILIK.md)). Biyolojik katmanda davranış formülden değil, birbirine bağlı ateşleyen nöronlardan çıkmak zorunda.

- **37 beyin bölgesi, 56 nöron topluluğu, 190 bağlantı yolu.** Küçük ağ 3.650 nöron ve yaklaşık 134 bin sinaps; büyük ağ (`buyuk-beyin` dalı, ölçek 3, ölçümlerde varsayılan) 10.950 nöron ve 1,19 milyon sinaps. Büyük ağda her nöron üç kat girdi alıyor; büyütme kuralı KARARLAR #83 ve #86'da. Her yolun kodda kaynakçası var.
- **Bölgeler:** duyu talamusu ve duyu korteksi (4 kanal), prefrontal korteks, sağ alt frontal korteks, motor korteks, motor talamus, striatum (D1, D2, hızlı ateşleyen ara nöron), globus pallidus (dış, iç), subtalamik çekirdek, ventral striatum, ventral pallidum, VTA (dopamin ve GABA), lateral habenula, RMTg, lateral hipotalamus, hipokampus (CA3 ve zaman hücreleri), amigdala (bazolateral, merkezi), hipotalamus PVN, beyincik (granül, Purkinje, derin çekirdek, alt zeytin), locus coeruleus, dorsal raphe, pedunkulopontin çekirdek, bazal önbeyin, vmPFC (infralimbik) ve amigdala ara hücreleri, globus pallidus dışın arkipallidal hücreleri, işitsel talamus (MGN) ve işitsel korteks.
- **Nöron modeli:** Izhikevich (2003). Her hücre tipinin kendi ateşleme biçimi var: düzenli ateşleyen, hızlı ateşleyen, talamik, orta dikenli (MSN), dopamin, Purkinje vb.
- **Sinapslar:** AMPA, NMDA (magnezyum bloğuyla), GABA-A, GABA-B; her sinapsın kendi gecikmesi var.
- **Öğrenme:** sinapslarda üç faktörlü kural. Girdi ve hedef nöronun birlikte ateşlemesi bir "iz" bırakır; dopamin (ödül yolları) ya da noradrenalin (korku yolu) bu izi kalıcı güçlenmeye ya da zayıflamaya çevirir. Dopamin, VTA nöronlarının gerçek ateşlemesinden okunur; formülle verilmez.
- **Dinlenme hızları gerçekçi:** her topluluğun dinlenmedeki ateşleme hızı literatürdeki değere ayarlandı (ör. striatum ~1 Hz, globus pallidus iç ~70 Hz, dopamin ~4 Hz). Bu ayar bulgulara değil, yalnızca dinlenme hızlarına yapıldı (`tools/tune_bio_rates.py`).
- **Hız:** Actions'ta 1 saniyelik beyin zamanı yaklaşık 0,5 saniyede hesaplanıyor. Telefonda aynı ağ tarayıcıda gerçek zamandan hızlı çalışıyor.

## Canlı sayfa

`mozaik-canli.html`: aynı ağ (bütün nöronlar ve sinapslar) telefonun tarayıcısında, internetsiz çalışır.

- Nöronların ateşlemesini (her bölgeden birkaç nöron) ve dopamin düzeyini canlı izlersin.
- **İki makine görevi:** beyin her denemede bir makine seçer; ödül olasılıkları ayarlanabilir ve yer değiştirebilir.
- **Korku koşullanması:** ses ve şok eşlenir; merkezi amigdalanın sese tepkisi izlenir.
- **Uyaran ver:** ışık, ses, ani yüksek ses, ödül, şok ya da "ses + şok" seçilir; 1 saniye önce ve 1 saniye sonra her bölgenin ateşleme değişimi (ısı haritası), dopamin, noradrenalin, serotonin ve asetilkolin çekirdekleri ve düz Türkçe bir okuma gösterilir (KARARLAR #89). Okuma bir eşleme; hissedildiğini göstermez.
- **Serbest mod:** dört uyaran, ödül, şok ve dur sinyali elle verilir.
- Bölge hasarı seçilebilir, dopamin salımı kaydırıcıyla değiştirilebilir, öğrenilenler sıfırlanabilir.
- Sayfa main'de `deneme-sayfasi` sürümüne, taslak PR'da `onizleme-biyolojik-katman` sürümüne yüklenir. Eski deneme sayfası olduğu gibi duruyor.

## Öğrenme nasıl çalışıyor (önemli mekanizmalar)

- **Ödül hatası dopamin nöronlarında doğuyor.** Ödül lateral hipotalamustan dopamin nöronlarını ateşletir. Hipokampusun zaman hücrelerinden VTA GABA nöronlarına giden yol ödülün ne zaman geleceğini öğrenir; beklenen anda GABA nöronları dopamini bastırır (Cohen 2012; Eshel 2015). Ödül gelmezse ya da şok gelirse lateral habenula → RMTg yolu dopamini susturur.
- **Dopamin alıcılar gibi okunuyor.** Patlamalar hızlı süzgeçle (D1), düşüşler yavaş süzgeçle (D2) okunur (Dreyer 2010). Patlamadan sonraki kısa sessizlik kayıp sayılmaz.
- **Hangi seçimin ödüllendiğini striatum biliyor.** Seçilen hareketin kopyası aynı kanalın striatumuna gider (Fee 2012). Sonuç geldiğinde yalnızca seçilen kanalın öğrenme izi açıktır; dopamin onu güçlendirir ya da zayıflatır.
- **Korkuyu yalnızca şok öğretiyor.** Şoktaki güçlü locus coeruleus patlaması noradrenalinle amigdala sinapslarını açar (Johansen 2014). Sıradan bir sese verilen kısa yönelme tepkisi öğrenmeyi açmaz; bu yüzden şok gelmeyen ses korkutucu olmaz.
- **Ağırlıklar yumuşak sınırlı:** sınıra yaklaşan sinaps daha yavaş güçlenir (van Rossum 2000).

## Bulgular (biyolojik katmanda)

Ölçüm: `python -m mozaik.bio.bulgular` (ayar grubu) ve `--ayri-grup` (ayarda hiç kullanılmamış tohumlar). CI ikisini yan yana çalıştırır ve tabloları özete yazar. CI'da her görev 12 denekle ölçülür (12 makineye bölünür, iki grup yaklaşık 10 dakika). Her bulgunun ana ölçüsü denek denek alınır ve %95 güven aralığı yazılır. Geçme için iki şart var: eski ölçüt ortalamada tutmalı ve ana ölçünün güven aralığının tamamı eşiğin doğru tarafında olmalı (`mozaik/bio/olcutler.py`; kurallar sonuçlar görülmeden önce yazıldı). Ortalama tutup aralık tutmazsa bulgu kısmen sayılır: etki ortalamada var ama denekler arasında güvenilir değil. Yerelde hızlı deneme için `--denek` verilmezse eski küçük denek sayıları kullanılır. V1-03, V1-05, V1-07, V1-10 ve V1-13 için hiçbir değer ayarlanmadı. Sönme (V4-01b) için dört değer ayarlandı (aşağıdaki tablo).

Durma sinyali görevi (V1-20–23, Logan & Cowan 1984): her denek önce "git" uyaranına hangi hareketin ödül getirdiğini 60 denemede öğrenir; sonra öğrenme kapatılır ve 20 "git" denemesiyle 24 "dur" denemesi karışık verilir. Dur sinyali bir sestir: işitsel talamus → işitsel korteks → sağ IFG → subtalamik çekirdek. Subtalamik çekirdek hareketi önce duraklatır (GPi'yi uyarır), arkipallidal GPe hücreleri ise striatuma "iptal" sinyali gönderir (Mallet 2016; Schmidt 2013). Tepki, motor korteksin bir kanalında biriken ateşleme eşiği geçince verilmiş sayılır; tuşa basma bundan 100 ms sonradır (kortikospinal iletim ve kas: fizyolojiden alınmış sabit, ayarlanmadı). Durdurma süresi (SSRT) bütünleştirme yöntemiyle hesaplanır (Verbruggen 2019). V1-23'te aynı beyinde sağ IFG → STN yolu yarıya indirilir. Üç denek.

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

## Çalışmayanlar ve dürüst notlar

- **İpucu tepkisi büyümüyor.** Dopaminin ödülden ipucuna "kayması" ölçütü geçiyor, ama bunun kaynağı ödül tepkisinin kaybolması. İpucuna tepki eğitimin başında ve sonunda aynı (~+2 Hz); gerçek beyinde bu tepki eğitimle büyür. V1-05 ve V1-07'nin bir grupta kısmen kalması bununla ilgili. Üç düzeltme denendi, tutmadı (KARARLAR #77).
- **Seçim davranışı denekten deneğe değişiyor.** Altı denekte son 20 denemedeki doğru seçim %85 ile %100 arasında; bir önceki sürümde bir denek kötü makineye kaymıştı.
- **Dopamin nöronları voleyle ateşliyor.** Ödül başında 60 nöron birlikte ateşliyor, sonra susuyor. Gerçekte daha dağınık.
- **Korku sönmesi kısmen var (V4-01b).** 30 şoksuz sesten sonra korkunun öğrenmeyle gelen artışının iki grupta da %39'u kalıyor (ölçüt beşte bir; önceki ölçümlerde %30–56 arasında oynadı). Sönme bir plato yapıyor ve şoklanmamış sese de bir ölçüde yayılıyor (11 → 4–7 Hz). İlk yaklaşım tutmamıştı (KARARLAR #75); şimdiki ses → vmPFC yolu #78'de.
- **Ağ büyüyünce sonuçlar oynadı; artık oynamıyor (T1).** Önceden her yeni topluluk bütün rastgele sayı dizilerini değiştiriyordu; bir bulgunun geçip kalması bazen yalnız bu yüzden değişiyordu (ör. V1-12 bir sürümde %29, öncekinde %38). Artık her topluluk, her bağlantı ve her kazanç kendi rastgele dizisini kullanıyor; yeni bir topluluk eklemek diğerlerinin sonuçlarını değiştirmiyor (`tests/test_bio_streams.py`). Bu geçiş bir kez bütün dizileri değiştirdi: V1-12 iki grupta da geçti (%43, %40), V1-22 ayrı grupta geçti, V1-04 ve V1-05 bir grupta kısmen kaldı. Bu oynama, 2–6 denekle ölçmenin yetmediğini gösteriyor; tablo artık her bulgunun denekler arası %95 güven aralığını da yazıyor ve sıradaki adım 12–20 denek.
- **Yanıltan ara sonuç (düzeltildi).** Bir ara ayarda motor döngü dinlenmede bir kanalda takılı kalıyordu; o sırada ölçülen "%100" sonuçların bir kısmı öğrenme değildi. Şimdi öğrenme kapalıyken seçim şansta, olasılıklar ters çevrilince diğer makine öğreniliyor.
- **Durma süresi denekten deneğe çok değişiyor (V1-22).** SSRT ayar grubunda 106 ms (denekler 103, 168, 47), ayrı grupta 161 ms (145, 147, 190); insanda ~150–300 ms. Bir denekte 47 ms çıkması, durdurmanın bazen ses yolunu beklemeden olduğunu gösteriyor; incelenecek.
- **Durdurulamayan tepkiler artık iki grupta da normalden hızlı (V1-21):** 465'e 514 ms ve 494'e 542 ms. Önceki ölçümde ayrı grupta kalmıştı; sonuç dar bir fark, daha çok denekle doğrulanmalı.
- **V1–V4'teki diğer bulgular biyolojik katmanda henüz denenmedi.** 76 bulgunun 17'si bu katmanda ölçülüyor; eski formül modelindeki 71/76 bu katmana henüz taşınmadı.

## Ayarlanan değerler (ayrı grupla sınananlar)

Bunlar bir sonucu tutturmak için seçildi; listesi `mozaik/validation/holdout.py` içinde `BIO_TUNED`. Tablodaki "Ayarlı değer" sütunu hangi bulguların bunlara dayandığını gösterir.

| Değer | Neden |
|---|---|
| LH → dopamin ağırlığı 0,15 | ilk ödülde fizyolojik patlama |
| zaman hücresi → VTA GABA öğrenmesi (2e-5, başlangıç 0,004, üst sınır 0,2); VTA GABA → dopamin 0,2; LH → VTA GABA 0,005 | beklenen ödülde patlamanın bastırılması |
| dopamin ölü bölgeleri 0,5 / 0,3, düşüş süzgeci 300 ms, düşüş ağırlığı 3 | patlama ve düşüşün okunması |
| striatum iz süresi 500 ms, duyu → striatum 0,02, efferens kopya 6, öğrenme hızı 1e-5 | iki makine görevi |
| noradrenalin süzgeci 200 ms, ölü bölge 6, şokun LC sürüşü 1,5 | korkunun sese özgü olması |
| ses → vmPFC öğrenme eşiği 2, hızı 3e-5, üst sınırı 0,15, geri dönüş 60 s | korku sönmesi |
| arkipallidal hücreler: dinlenme sürüşü −4, STN'den girdi 0,03, striatuma çıkış 0,1 | dur sinyalinin hareketi tümden kesmesi, "git" tepkisini bozmadan |
| sağ IFG → STN 0,2; işitsel korteks → sağ IFG 0,1 | durdurma süresi |
| tepki eşiği: kanal başına nöron başı 10 ateşleme | tepki süresi ~500 ms |

## Sıradaki adımlar

1. İpucu tepkisinin eğitimle büyümesi (değer yolunun ipucuna geri taşınması); V1-05, V1-07 ve V1-03 buna bağlı.
2. Sönmenin platosu ve şoklanmamış sese yayılması: vmPFC öğrenmesine kayan eşik (BCM) ya da amigdalanın kendi sönme nöronları.
3. Dil hattı D1 (ayrı dal): dile özgü kural olmadan ham akıştan kelime bölme; Türkçe, İngilizce ve yapay dil (YOL-HARITASI.md).
4. Sentetik tüketici (ayrı dal): fiyat, ödül ve riski farklı seçenekler arasında öğrenilmiş seçim.
5. Durma: "git" tepki sürelerinin değişkenliği ve deneme sayısı (V1-21, V1-22); sonra V1–V4 bulgularını bu ağda tek tek yeniden denemek (sırada V1-14 dopamin düzeyi ve ödül/ceza öğrenmesi).
