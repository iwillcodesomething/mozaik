# Biyolojik katman: gerçekten ateşleyen nöronlardan bir beyin iskeleti

*13 Aralık 2026. Dal: `biyolojik-katman`. Bu belge neyin çalıştığını ve neyin henüz çalışmadığını dürüstçe yazar.*

## Ne yapıldı

Eski Mozaik (V1–V4) her bölgeyi birkaç formülle temsil ediyordu, içinde nöron yoktu (bkz. [GERCEKCILIK.md](GERCEKCILIK.md)). Biyolojik katmanda davranış formülden değil, birbirine bağlı ateşleyen nöronlardan çıkmak zorunda.

- **32 beyin bölgesi, 51 nöron topluluğu, 3.460 nöron, yaklaşık 127 bin sinaps, 175 bağlantı yolu.** Her yolun kodda kaynakçası var.
- **Bölgeler:** duyu talamusu ve duyu korteksi (4 kanal), prefrontal korteks, sağ alt frontal korteks, motor korteks, motor talamus, striatum (D1, D2, hızlı ateşleyen ara nöron), globus pallidus (dış, iç), subtalamik çekirdek, ventral striatum, ventral pallidum, VTA (dopamin ve GABA), lateral habenula, RMTg, lateral hipotalamus, hipokampus (CA3 ve zaman hücreleri), amigdala (bazolateral, merkezi), hipotalamus PVN, beyincik (granül, Purkinje, derin çekirdek, alt zeytin), locus coeruleus, dorsal raphe, pedunkulopontin çekirdek, bazal önbeyin.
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

Ölçüm: `python -m mozaik.bio.bulgular` (ayar grubu) ve `--ayri-grup` (ayarda hiç kullanılmamış tohumlar). CI ikisini yan yana çalıştırır ve tabloları özete yazar. Ödül ve korku deneyleri iki denekle, iki makine görevi altı denekle ölçülür; tersine çevirme (V1-10) ilk üç denekte. V1-03, V1-05, V1-07, V1-10 ve V1-13 için hiçbir değer ayarlanmadı.

**Biyolojik katman, ayar grubu: 8/12 bulgu geçti**

| Kimlik | Bulgu | Sonuç | Ölçüt | Ayarlı değer | Durum |
|---|---|---|---|---|---|
| V1-01 | Beklenmedik ödülde dopamin patlaması | ilk denemede ödülde +8.8 Hz | ödülde taban çizgisinin en az 5 Hz üstü | evet | ✅ GEÇTİ |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | ilk 10 deneme ipucu +2.4/ödül +4.5 Hz; son 10 ipucu +2.0/ödül -1.5 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | evet | ✅ GEÇTİ |
| V1-03 | Tamamen beklenen ödüle tepki yok | son 10 denemede ödülde -1.5 Hz | eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt) | hayır | 🟡 KISMEN |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | beklenen anda 4.4 Hz düşüş (eğitimsiz beyinde 3.3 Hz) | düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük | evet | ✅ GEÇTİ |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | ipucu tepkisi +1.6 → +3.1 Hz (ilk/son 5 sönme denemesi); ilk sönme denemelerinde ödül anında -4.4 Hz | ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş | hayır | 🟡 KISMEN |
| V1-05 | Ödül olasılığına göre ölçeklenme | olasılık 0, 0.25, 0.5, 1; ipucu: +1.2, +1.7, +2.9, +2.0; ödül (geldiyse): +4.1, +1.8, +1.7 Hz | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003) | hayır | 🟡 KISMEN |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | son 20 denemede %86 (tohumlar: %55, %85, %90, %95, %95, %95) | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | evet | ✅ GEÇTİ |
| V1-11 | Kazanınca kalma, kaybedince kalmaktan daha sık | kazan-kal %93, kaybet-kal %62 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | evet | ✅ GEÇTİ |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | kaybet-değiştir %38 | insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer) | evet | ✅ GEÇTİ |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | değişimden sonraki ilk 5 denemede yeni iyi makine %27, son 20 denemede %72 (tohumlar: %90, %75, %50) | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte) | hayır | ✅ GEÇTİ |
| V1-13 | Deneyim arttıkça keşif azalır | ilk 20 denemede değiştirme %22, 80-100 arası %13 | baştaki değiştirme oranı en az 10 puan yüksek | hayır | 🟡 KISMEN |
| V4-01a | Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır | merkezi amigdala: eşlenen ses 10.2 → 35.4 Hz, eşlenmeyen ses 17.1 Hz | eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi; sönme henüz yok) | evet | ✅ GEÇTİ |

**Biyolojik katman, ayrı grup (ayarda kullanılmamış tohumlar): 8/12 bulgu geçti**

| Kimlik | Bulgu | Sonuç | Ölçüt | Ayarlı değer | Durum |
|---|---|---|---|---|---|
| V1-01 | Beklenmedik ödülde dopamin patlaması | ilk denemede ödülde +6.9 Hz | ödülde taban çizgisinin en az 5 Hz üstü | evet | ✅ GEÇTİ |
| V1-02 | Dopamin tepkisinin ödülden ipucuna kayması | ilk 10 deneme ipucu +2.5/ödül +6.0 Hz; son 10 ipucu +2.1/ödül -1.1 Hz | başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az | evet | ✅ GEÇTİ |
| V1-03 | Tamamen beklenen ödüle tepki yok | son 10 denemede ödülde -1.1 Hz | eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt) | hayır | 🟡 KISMEN |
| V1-04 | Beklenen ödül gelmezse tam beklenen anda düşüş | beklenen anda 4.2 Hz düşüş (eğitimsiz beyinde 3.1 Hz) | düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük | evet | ✅ GEÇTİ |
| V1-07 | Sönme: ödül kesilince ipucu tepkisi ve değer söner | ipucu tepkisi +3.1 → +2.2 Hz (ilk/son 5 sönme denemesi); ilk sönme denemelerinde ödül anında -4.2 Hz | ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş | hayır | 🟡 KISMEN |
| V1-05 | Ödül olasılığına göre ölçeklenme | olasılık 0, 0.25, 0.5, 1; ipucu: +1.0, +2.1, +2.4, +2.1; ödül (geldiyse): +3.6, +2.7, +1.7 Hz | ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003) | hayır | 🟡 KISMEN |
| V1-09 | İki seçenekli görevde iyi seçeneği öğrenme | son 20 denemede %94 (tohumlar: %90, %90, %100, %100, %95, %90) | 100 denemeden sonra iyi seçeneği %70'ten fazla seçer | evet | ✅ GEÇTİ |
| V1-11 | Kazanınca kalma, kaybedince kalmaktan daha sık | kazan-kal %96, kaybet-kal %63 | kazan-kal, kaybet-kal oranından en az 5 puan yüksek | evet | ✅ GEÇTİ |
| V1-12 | Kaybettikten sonra değiştirme oranı insan aralığında | kaybet-değiştir %37 | insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer) | evet | ✅ GEÇTİ |
| V1-10 | Tersine çevirmede önce ısrar, sonra uyum | değişimden sonraki ilk 5 denemede yeni iyi makine %40, son 20 denemede %85 (tohumlar: %100, %75, %80) | ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte) | hayır | ✅ GEÇTİ |
| V1-13 | Deneyim arttıkça keşif azalır | ilk 20 denemede değiştirme %17, 80-100 arası %10 | baştaki değiştirme oranı en az 10 puan yüksek | hayır | 🟡 KISMEN |
| V4-01a | Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır | merkezi amigdala: eşlenen ses 10.7 → 34.7 Hz, eşlenmeyen ses 16.6 Hz | eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi; sönme henüz yok) | evet | ✅ GEÇTİ |

## Çalışmayanlar ve dürüst notlar

- **İpucu tepkisi büyümüyor.** Dopaminin ödülden ipucuna "kayması" ölçütü geçiyor, ama bunun kaynağı ödül tepkisinin kaybolması. İpucuna tepki eğitimin başında ve sonunda aynı (~+2 Hz); gerçek beyinde bu tepki eğitimle büyür. Kısmen kalan dört bulgunun üçü (V1-05, V1-07 ve V1-03'teki ödül sonrası düşüş) bununla ilgili. Üç düzeltme denendi, tutmadı (KARARLAR #77).
- **Beklenen ödülde tepki tam sıfır değil (V1-03).** Eğitimden sonra ödülde −1,5 Hz (ayrı grupta −1,1): beklenti biraz fazla bastırıyor.
- **Keşif azalıyor ama yeterince değil (V1-13).** Değiştirme oranı %22'den %13'e iniyor (ölçüt 10 puan).
- **Seçim davranışı denekten deneğe değişiyor.** Altı denekten biri son 20 denemede kötü makineye kaydı (%55), biri ortada bir blok kaydı. Ortalama %86.
- **Dopamin nöronları voleyle ateşliyor.** Ödül başında 60 nöron birlikte ateşliyor, sonra susuyor. Gerçekte daha dağınık.
- **Korku sönmesi yok.** vmPFC → amigdala ara hücreleri (ITC) yoluyla ilk deneme tutmadı: şokun gelmemesindeki dopamin "rahatlama" patlaması çok küçük kaldı ve vmPFC hiç şoklanmamış seste de öğrendi (KARARLAR #75). Değişiklik dala alınmadı.
- **Yanıltan ara sonuç (düzeltildi).** Bir ara ayarda motor döngü dinlenmede bir kanalda takılı kalıyordu; o sırada ölçülen "%100" sonuçların bir kısmı öğrenme değildi. Şimdi öğrenme kapalıyken seçim şansta, olasılıklar ters çevrilince diğer makine öğreniliyor.
- **V1–V4'teki diğer bulgular biyolojik katmanda henüz denenmedi.** 76 bulgunun 12'si bu katmanda ölçülüyor; eski formül modelindeki 71/76 bu katmana henüz taşınmadı.

## Ayarlanan değerler (ayrı grupla sınananlar)

Bunlar bir sonucu tutturmak için seçildi; listesi `mozaik/validation/holdout.py` içinde `BIO_TUNED`. Tablodaki "Ayarlı değer" sütunu hangi bulguların bunlara dayandığını gösterir.

| Değer | Neden |
|---|---|
| LH → dopamin ağırlığı 0,15 | ilk ödülde fizyolojik patlama |
| zaman hücresi → VTA GABA öğrenmesi (2e-5, başlangıç 0,004, üst sınır 0,2); VTA GABA → dopamin 0,2; LH → VTA GABA 0,005 | beklenen ödülde patlamanın bastırılması |
| dopamin ölü bölgeleri 0,5 / 0,3, düşüş süzgeci 300 ms, düşüş ağırlığı 3 | patlama ve düşüşün okunması |
| striatum iz süresi 500 ms, duyu → striatum 0,02, efferens kopya 6, öğrenme hızı 1e-5 | iki makine görevi |
| noradrenalin süzgeci 200 ms, ölü bölge 6, şokun LC sürüşü 1,5 | korkunun sese özgü olması |

## Sıradaki adımlar

1. Korku sönmesi: koşullanmış ses sonunda şok gelmeyince dopaminin geri sıçraması (rahatlama) vmPFC'ye ses → güvenlik öğretecek; vmPFC → ITC → merkezi amigdala korkuyu bastıracak.
2. İpucu tepkisinin eğitimle büyümesi (değer yolunun ipucuna geri taşınması).
3. Sonra bölge bölge derinleşmek ve V1–V4 bulgularını bu ağda tek tek yeniden denemek.
