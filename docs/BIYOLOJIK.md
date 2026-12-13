# Biyolojik katman: gerçekten ateşleyen nöronlardan bir beyin iskeleti

*13 Aralık 2026. Dal: `biyolojik-katman`. Bu belge neyin çalıştığını ve neyin henüz çalışmadığını dürüstçe yazar.*

## Ne yapıldı

Eski Mozaik (V1–V4) her bölgeyi birkaç formülle temsil ediyordu, içinde nöron yoktu (bkz. [GERCEKCILIK.md](GERCEKCILIK.md)). Biyolojik katmanda davranış formülden değil, birbirine bağlı ateşleyen nöronlardan çıkmak zorunda.

- **30 beyin bölgesi, 49 nöron topluluğu, 3.390 nöron, yaklaşık 121 bin sinaps, 168 bağlantı yolu.** Her yolun kodda kaynakçası var.
- **Bölgeler:** duyu talamusu ve duyu korteksi (4 kanal), prefrontal korteks, sağ alt frontal korteks, motor korteks, motor talamus, striatum (D1, D2, hızlı ateşleyen ara nöron), globus pallidus (dış, iç), subtalamik çekirdek, ventral striatum, ventral pallidum, VTA (dopamin ve GABA), lateral hipotalamus, hipokampus (CA3 ve zaman hücreleri), amigdala (bazolateral, merkezi), hipotalamus PVN, beyincik (granül, Purkinje, derin çekirdek, alt zeytin), locus coeruleus, dorsal raphe, pedunkulopontin çekirdek, bazal önbeyin.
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

## Bulgular (biyolojik katmanda)

Ölçüm: `python -m mozaik.bio.bulgular`. Her çalışmada Actions özetine tablo yazılır. Sonuçlar iki tohumun (seed 0, 1) ortalamasıdır.

<!-- TABLO -->

## Çalışmayanlar ve nedenleri

- **İki makine görevinde öğrenme zayıf.** 14 farklı ayar denendi. Bulunanlar:
  - Rastgele bağlantı bir kanalı baştan kazanan yapıyordu (öğrenme kapalıyken bile seçimlerin %100'ü bir makineye). Her hedef nörona eşit sayıda girdi verilerek giderildi; artık öğrenme kapalıyken seçim yaklaşık %50.
  - Klasik zamanlamaya dayalı öğrenme kuralı (STDP) rastgele ateşlemede kendini götürüyordu; bu yüzden "girdi + hedefte patlama" çakışmasına dayanan bir kural kondu (Pfister & Gerstner 2006; Yagishita 2014). Artık iyi makinenin sinapsları doğru yönde güçleniyor.
  - Ama dopamin sinyali gürültülü: 60 dopamin nöronunun kendiliğinden dalgalanması, ödülün yokluğundaki düşüş kadar büyük. Ayrıca ödül patlamasından sonra bir duraklama, düşüşten sonra bir geri sıçrama oluyor; bunlar uzun süren öğrenme iziyle birleşince kötü makine bile güçlenebiliyor. Davranış bu yüzden tohuma göre %50–85 arasında kalıyor.
- **Ödülün yokluğundaki düşüş zayıf.** Gerçek dopamin nöronları ödül gelmeyince ateşlemeyi neredeyse tamamen keser; modelde düşüş yaklaşık 1 Hz.
- **Korku sönmesi yok.** Korku öğreniliyor ama sönme (vmPFC → amigdala ara nöronları) bu iskelette henüz kurulmadı.
- **V1–V4'teki diğer bulgular biyolojik katmanda henüz denenmedi.** Eski formül modelindeki 71/76 sonucu bu katmana taşınmadı; her bulgu bu ağda yeniden kazanılmak zorunda.

## Ayarlanan değerler (ayrı grupla sınanması gerekenler)

Bunlar bir sonucu tutturmak için elle seçildi. Ekrem'in kuralına göre her biri, ayar sırasında hiç kullanılmamış ayrı bir tohum grubunda yeniden sınanacak. Biyolojik bulgular henüz hiçbiri GEÇTİ olmadığı için bu sınama şimdilik anlamlı değil; bir bulgu geçince `mozaik/validation/holdout.py` TUNED listesine eklenecek.

| Değer | Neden |
|---|---|
| `lr_dorsal` = 6e-5 | striatum öğrenme hızı (iki makine görevi) |
| `lr_value` = 3e-5, değer sinapsı üst sınırı 0,025 | ventral striatum değer öğrenmesi |
| `lr_fear` = 4e-6, noradrenalin ölü bölgesi 11 | korku öğrenmesinin sese özgü kalması |
| VS → VTA GABA-B ağırlığı 0,0045, gecikme 60 ms | beklenen ödülde dopaminin bastırılması |
| ödül gücü 5 | ödül patlaması ~25 Hz |

## Sıradaki adımlar

1. Dopamin sinyalini temizlemek: dopamin nöronlarının ödül yokluğunda ateşlemeyi kesmesini sağlayan yol (lateral habenula → RMTg → VTA) eklenecek; bu, gerçek beyinde düşüşü yaratan yol.
2. Öğrenme izinin süresini ödül sonrası duraklama ve geri sıçramadan etkilenmeyecek biçimde ayarlamak.
3. Korku sönmesi için vmPFC ve amigdala ara nöronlarını eklemek.
4. Sonra bölge bölge derinleşmek ve V1–V4 bulgularını bu ağda tek tek yeniden denemek.
