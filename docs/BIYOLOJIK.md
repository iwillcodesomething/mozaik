# Biyolojik katman: gerçekten ateşleyen nöronlardan bir beyin iskeleti

*13 Aralık 2026. Dal: `biyolojik-katman`. Bu belge neyin çalıştığını ve neyin henüz çalışmadığını dürüstçe yazar.*

## Ne yapıldı

Eski Mozaik (V1–V4) her bölgeyi birkaç formülle temsil ediyordu, içinde nöron yoktu (bkz. [GERCEKCILIK.md](GERCEKCILIK.md)). Biyolojik katmanda davranış formülden değil, birbirine bağlı ateşleyen nöronlardan çıkmak zorunda.

- **37 beyin bölgesi, 56 nöron topluluğu, 3.650 nöron, yaklaşık 134 bin sinaps, 190 bağlantı yolu.** Her yolun kodda kaynakçası var.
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

Ölçüm: `python -m mozaik.bio.bulgular` (ayar grubu) ve `--ayri-grup` (ayarda hiç kullanılmamış tohumlar). CI ikisini yan yana çalıştırır ve tabloları özete yazar. Ödül ve korku deneyleri iki denekle, iki makine görevi altı denekle ölçülür; tersine çevirme (V1-10) ilk üç denekte. V1-03, V1-05, V1-07, V1-10 ve V1-13 için hiçbir değer ayarlanmadı. Sönme (V4-01b) için dört değer ayarlandı (aşağıdaki tablo).

Durma sinyali görevi (V1-20–23, Logan & Cowan 1984): her denek önce "git" uyaranına hangi hareketin ödül getirdiğini 60 denemede öğrenir; sonra öğrenme kapatılır ve 20 "git" denemesiyle 24 "dur" denemesi karışık verilir. Dur sinyali bir sestir: işitsel talamus → işitsel korteks → sağ IFG → subtalamik çekirdek. Subtalamik çekirdek hareketi önce duraklatır (GPi'yi uyarır), arkipallidal GPe hücreleri ise striatuma "iptal" sinyali gönderir (Mallet 2016; Schmidt 2013). Tepki, motor korteksin bir kanalında biriken ateşleme eşiği geçince verilmiş sayılır; tuşa basma bundan 100 ms sonradır (kortikospinal iletim ve kas: fizyolojiden alınmış sabit, ayarlanmadı). Durdurma süresi (SSRT) bütünleştirme yöntemiyle hesaplanır (Verbruggen 2019). V1-23'te aynı beyinde sağ IFG → STN yolu yarıya indirilir. Üç denek.

**Biyolojik katman, ayar grubu: 13/17 bulgu geçti**

| Kimlik | Bulgu | Sonuç | Ölçüt | Ayarlı değer | Durum |
|---|---|---|---|---|---|
| V1-01 | Beklenmedik ödülde dopamin patlaması | ilk denemede ödülde +12.9 Hz | ödülde taban çizgisinin en az 5 Hz üstü | evet | ✅ GEÇTİ |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | ilk 10 deneme ipucu +2.6/ödül +5.5 Hz; son 10 ipucu +2.2/ödül -0.1 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | evet | ✅ GEÇTİ |
| V1-03 | Tamamen beklenen ödüle tepki yok | son 10 denemede ödülde -0.1 Hz | eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt) | hayır | ✅ GEÇTİ |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | beklenen anda 4.4 Hz düşüş (eğitimsiz beyinde 3.2 Hz) | düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük | evet | ✅ GEÇTİ |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | ipucu tepkisi +2.5 → +0.5 Hz (ilk/son 5 sönme denemesi); ilk sönme denemelerinde ödül anında -4.6 Hz | ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş | hayır | ✅ GEÇTİ |
| V1-05 | Ödül olasılığına göre ölçeklenme | olasılık 0, 0.25, 0.5, 1; ipucu: +1.1, +1.4, +2.4, +2.0; ödül (geldiyse): +4.5, +2.6, +1.6 Hz | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003) | hayır | 🟡 KISMEN |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | son 20 denemede %92 (tohumlar: %100, %90, %95, %85, %100, %85) | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | evet | ✅ GEÇTİ |
| V1-11 | Kazanınca kalma, kaybedince kalmaktan daha sık | kazan-kal %89, kaybet-kal %71 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | evet | ✅ GEÇTİ |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | kaybet-değiştir %29 | insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer) | evet | ❌ KALDI |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | değişimden sonraki ilk 5 denemede yeni iyi makine %13, son 20 denemede %93 (tohumlar: %100, %90, %90) | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte) | hayır | ✅ GEÇTİ |
| V1-13 | Deneyim arttıkça keşif azalır | ilk 20 denemede değiştirme %26, 80-100 arası %12 | baştaki değiştirme oranı en az 10 puan yüksek | hayır | ✅ GEÇTİ |
| V4-01a | Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır | merkezi amigdala: eşlenen ses 8.0 → 21.1 Hz, eşlenmeyen ses 11.1 Hz | eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi) | evet | ✅ GEÇTİ |
| V4-01b | Korku sönmesi: şoksuz seslerle korku tepkisi azalır | eşlenen ses: öğrenme sonu 21.1 Hz, 30 şoksuz sesten sonra 15.4 Hz (öğrenmeyle gelen artışın %56'i kaldı); eşlenmeyen ses 11.1 → 4.4 Hz | öğrenmeyle gelen artış beşte birin altına iner (eski modeldeki ölçütün karşılığı) | evet | 🟡 KISMEN |
| V1-20 | Dur sinyali geciktikçe durabilme azalır | p(tepki): 0.00, 0.08, 0.25, 0.50, 0.83, 0.83 (dur gecikmesi 200-450 ms) | gecikmeyle artar (en az 0.5 puan) | evet | ✅ GEÇTİ |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | durdurulamayan 486 ms, normal 495 ms | durdurulamayan tepki süresi < normal tepki süresi | evet | ✅ GEÇTİ |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | SSRT = 146 ms (denekler: 113, 170, 154) | sağlıklı yetişkinlerde ~150-300 ms | evet | 🟡 KISMEN |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | SSRT 146 → 205 ms (sağ IFG → STN yolu yarıya indirilince, aynı beyinde) | rIFG gücü azalınca SSRT en az 20 ms uzar | hayır | ✅ GEÇTİ |

**Biyolojik katman, ayrı grup (ayarda kullanılmamış tohumlar): 13/17 bulgu geçti**

| Kimlik | Bulgu | Sonuç | Ölçüt | Ayarlı değer | Durum |
|---|---|---|---|---|---|
| V1-01 | Beklenmedik ödülde dopamin patlaması | ilk denemede ödülde +10.2 Hz | ödülde taban çizgisinin en az 5 Hz üstü | evet | ✅ GEÇTİ |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | ilk 10 deneme ipucu +1.3/ödül +5.4 Hz; son 10 ipucu +2.1/ödül +0.4 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | evet | ✅ GEÇTİ |
| V1-03 | Tamamen beklenen ödüle tepki yok | son 10 denemede ödülde +0.4 Hz | eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt) | hayır | ✅ GEÇTİ |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | beklenen anda 4.5 Hz düşüş (eğitimsiz beyinde 2.3 Hz) | düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük | evet | ✅ GEÇTİ |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | ipucu tepkisi +3.7 → +2.3 Hz (ilk/son 5 sönme denemesi); ilk sönme denemelerinde ödül anında -4.0 Hz | ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş | hayır | 🟡 KISMEN |
| V1-05 | Ödül olasılığına göre ölçeklenme | olasılık 0, 0.25, 0.5, 1; ipucu: +1.3, +1.9, +2.0, +2.5; ödül (geldiyse): +4.0, +2.7, +2.4 Hz | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003) | hayır | ✅ GEÇTİ |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | son 20 denemede %90 (tohumlar: %90, %95, %95, %85, %90, %85) | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | evet | ✅ GEÇTİ |
| V1-11 | Kazanınca kalma, kaybedince kalmaktan daha sık | kazan-kal %87, kaybet-kal %62 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | evet | ✅ GEÇTİ |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | kaybet-değiştir %38 | insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer) | evet | ✅ GEÇTİ |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | değişimden sonraki ilk 5 denemede yeni iyi makine %13, son 20 denemede %93 (tohumlar: %95, %90, %95) | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte) | hayır | ✅ GEÇTİ |
| V1-13 | Deneyim arttıkça keşif azalır | ilk 20 denemede değiştirme %37, 80-100 arası %19 | baştaki değiştirme oranı en az 10 puan yüksek | hayır | ✅ GEÇTİ |
| V4-01a | Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır | merkezi amigdala: eşlenen ses 8.3 → 24.7 Hz, eşlenmeyen ses 11.6 Hz | eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi) | evet | ✅ GEÇTİ |
| V4-01b | Korku sönmesi: şoksuz seslerle korku tepkisi azalır | eşlenen ses: öğrenme sonu 24.7 Hz, 30 şoksuz sesten sonra 16.2 Hz (öğrenmeyle gelen artışın %48'i kaldı); eşlenmeyen ses 11.6 → 7.2 Hz | öğrenmeyle gelen artış beşte birin altına iner (eski modeldeki ölçütün karşılığı) | evet | 🟡 KISMEN |
| V1-20 | Dur sinyali geciktikçe durabilme azalır | p(tepki): 0.00, 0.00, 0.17, 0.58, 0.92, 1.00 (dur gecikmesi 200-450 ms) | gecikmeyle artar (en az 0.5 puan) | evet | ✅ GEÇTİ |
| V1-21 | Durdurulamayan tepkiler normal tepkilerden hızlı | durdurulamayan 482 ms, normal 478 ms | durdurulamayan tepki süresi < normal tepki süresi | evet | ❌ KALDI |
| V1-22 | Durdurma süresi (SSRT) yaklaşık 200 ms | SSRT = 130 ms (denekler: 160, 122, 106) | sağlıklı yetişkinlerde ~150-300 ms | evet | 🟡 KISMEN |
| V1-23 | Sağ alt frontal korteks zayıflayınca durdurma yavaşlar | SSRT 130 → 187 ms (sağ IFG → STN yolu yarıya indirilince, aynı beyinde) | rIFG gücü azalınca SSRT en az 20 ms uzar | hayır | ✅ GEÇTİ |

## Çalışmayanlar ve dürüst notlar

- **İpucu tepkisi büyümüyor.** Dopaminin ödülden ipucuna "kayması" ölçütü geçiyor, ama bunun kaynağı ödül tepkisinin kaybolması. İpucuna tepki eğitimin başında ve sonunda aynı (~+2 Hz); gerçek beyinde bu tepki eğitimle büyür. V1-05 ve V1-07'nin bir grupta kısmen kalması bununla ilgili. Üç düzeltme denendi, tutmadı (KARARLAR #77).
- **Seçim davranışı denekten deneğe değişiyor.** Altı denekte son 20 denemedeki doğru seçim %85 ile %100 arasında; bir önceki sürümde bir denek kötü makineye kaymıştı.
- **Dopamin nöronları voleyle ateşliyor.** Ödül başında 60 nöron birlikte ateşliyor, sonra susuyor. Gerçekte daha dağınık.
- **Korku sönmesi kısmen var (V4-01b).** 30 şoksuz sesten sonra korkunun öğrenmeyle gelen artışının %48–56'sı kalıyor (ölçüt beşte bir; bir önceki sürümde %30–39'du, ağa yeni topluluklar eklenince kötüleşti). Sönme bir plato yapıyor ve şoklanmamış sese de bir ölçüde yayılıyor (11 → 4–7 Hz). İlk yaklaşım tutmamıştı (KARARLAR #75); şimdiki ses → vmPFC yolu #78'de.
- **Ağ büyüyünce sonuçlar oynadı.** Her yeni topluluk rastgele sayı dizilerini değiştiriyor. Durma devresi eklenince V1-03 ve V1-13 iki grupta da geçti; V1-12 ayar grubunda sınırın altına düştü, sönme kötüleşti, V1-05 ve V1-07 gruplar arasında yer değiştirdi. Sonuçların bu kadar oynaması, denek sayısının hâlâ az olduğunu gösteriyor.
- **Yanıltan ara sonuç (düzeltildi).** Bir ara ayarda motor döngü dinlenmede bir kanalda takılı kalıyordu; o sırada ölçülen "%100" sonuçların bir kısmı öğrenme değildi. Şimdi öğrenme kapalıyken seçim şansta, olasılıklar ters çevrilince diğer makine öğreniliyor.
- **Durma süresi biraz kısa (V1-22).** SSRT ayar grubunda 146 ms, ayrı grupta 130 ms; insanda ~150–300 ms. Dur sinyali doğrudan sağ IFG'ye verildiğinde 30–80 ms çıkıyordu; sesin işitsel yoldan gelmesi ve tuşa basma gecikmesi eklenince yükseldi. Bu sürenin 100 ms'si nöronla değil sabit bir gecikmeyle temsil ediliyor.
- **Durdurulamayan tepkiler normal tepkilerle neredeyse aynı hızda (V1-21).** Ayar grubunda 486'ya 495 ms (geçti), ayrı grupta 482'ye 478 ms (kaldı). Modelin "git" tepki süreleri gerçeğe göre az değişken; yarış modelinin bu öngörüsü ancak hızlı tepkiler yeterince sık olunca belirgin çıkar. Dur yolunu zayıflatmayı denedim (0,15 ve 0,12): durdurulamayan tepkiler yavaşladı, çünkü dur sinyali hareketi tümden kesemeyince birikimi yavaşlatıyor. Ayarı geri aldım (KARARLAR #79).
- **Kaybedince değiştirme sınırın hemen altında (V1-12, ayar grubunda %29).** Ağa üç topluluk eklenince rastgele diziler yine değişti; ayrı grupta %38 ile geçiyor.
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
