# Veri setleri ve lisanslar

Çalışma zamanında dış API kullanılmaz. Halka açık veri setleri bir kez indirilip türetilmiş tablo olarak repoya konur ve burada lisanslarıyla listelenir. İndirmeyi Actions'taki `veri-cek` iş akışı yapar; ham veri depoya hiç girmez. Yeniden dağıtanlar için aynı liste, lisans metinleriyle birlikte, kök dizindeki [THIRD_PARTY.md](../THIRD_PARTY.md) dosyasında.

Her kaynak için üç kural: çalışma zamanında indirme yok; ham veri yeniden dağıtılmaz, yalnız ondan türetilen küçük tablo ve onu üreten betik konur; yalnız AGPL-3.0'ın yanında yeniden dağıtılabilen lisanslar kullanılır. Yeniden dağıtımı yasaklayan ya da yalnız ticari olmayan kullanıma izin veren bir kaynak, ne kadar değerli olursa olsun, eklenmez.

| Veri | Kaynak | Lisans | Nerede | Hangi sürüm |
|---|---|---|---|---|
| İnsan yapısal bağlantı matrisi (88 sağlıklı yetişkin, AAL 90 bölge) | Škoch ve ark., Scientific Data 9, 486 (2022); veri OSF'te, DOI [10.17605/OSF.IO/YW5VF](https://doi.org/10.17605/OSF.IO/YW5VF) | CC BY 4.0 | `mozaik/veri/aal_baglanti.csv` (türetilmiş tablo; ham veri depoda değil) | OSF deposunun indirme tarihindeki hâli, `mozaik/veri/KAYNAK.md` içinde |

Dil hattının cümleleri bu proje için yazıldı ve bu deponun lisansıyla (AGPL-3.0) dağıtılır. Bulguların sayısal ölçütleri yayımlanmış makalelerden alındı; kaynakları [DOGRULUK.md](DOGRULUK.md) tablosunda.

## AAL bağlantı tablosu ne söyler, ne söylemez

Tablo, 88 yetişkinin difüzyon MR'ıyla ölçülmüş yapısal bağlantı matrislerinin ortalaması; 90 atlas bölgesi Mozaik'in topluluklarına katlandı ve değerler en büyük hücreye göre 0-1 aralığına çekildi. Hangi atlas bölgesinin hangi topluluğu temsil ettiği `scripts/veri/aal_eslesme.py` içinde yazılı.

Üç şeyi söyleyemez, bu yüzden kodda da söylemesine izin verilmez:

- **Yön söylemez.** Olasılıksal lif takibi bir yolun hangi yöne gittiğini ölçmez; her çift için tek bir sayı vardır ve tablo iki yönü de aynı sayıyla doldurur.
- **Boş hücre "yol yok" demek değildir.** Lif takibi uzun ve çaprazlaşan yolları kaçırır. Bu yüzden sıfır bir hücre "ölçülmedi" diye okunur ve o bağın literatürden gelen ağırlığına dokunulmaz; kaç kez olduğu `atlas.rapor()` ile sayılır.
- **Beyin sapını ve hipotalamusu hiç kapsamaz.** 90 bölgelik ayrıştırma VTA'yı, lokus seruleusu, rafe çekirdeklerini, habenulayı, RMTg'yi, PPN'yi, PVN'yi, alt zeytini ve bazal ön beyni içermez; ventral striatumu, ara hücreleri (ITC) ve subtalamik çekirdeği ayırmaz; beyinciği de bu sürümde dışarıda bırakır. Bu toplulukların bağları atlastan hiç etkilenmez. Mozaik'in 74 topluluğundan 20'si atlasta bir karşılık bulur.

Tablo literatür kablolamasının yerine geçmez, onu büker: her bağ literatürden gelen ağırlığını korur ve o çiftin atlas değerinin ortalama çiftten ne kadar uzak olduğuyla çarpılır. `skeleton.ATLAS_W` bayrağı atlasın ne kadar çekebileceğini söyler: 0'da hiçbir şey değişmez ve kurulan beyin bit bit aynıdır (varsayılan), 1'de göreli güçleri atlas belirler. Tek bir çift en fazla 4 kat büyütülüp 4'te birine indirilebilir; tablonun uçları, lif takibine en az güvenilen yerlerdir.

## Plandaki veri setleri ve lisans durumu

İndirmeden önce her birinin kullanım koşulları okunup bu tabloya yazılır. Sözleşme ya da kayıt isteyen bir veri seti, proje sahibinin onayı olmadan indirilmez.

| Veri | Amaç | Bilinen durum | Açık depo için |
|---|---|---|---|
| Julich-Brain sitomimari haritaları (EBRAINS) | Korteks alanlarının sınırları ve hacimleri | CC BY-SA 4.0: yeniden dağıtılabilir. Benzer-paylaşım koşulu var; ondan türetilen tablo da CC BY-SA 4.0 ile taşınır, çevresindeki AGPL-3.0 kod etkilenmez | Eklenebilir; henüz gerekmedi |
| Allen fare bağlantı atlası (Oh ve ark. 2014) | Bölgeler arası **yönlü** bağlantı güçleri | Kullanım koşulları yalnız araştırma ve ticari olmayan kullanıma izin veriyor, yeniden dağıtım için yazılı izin istiyor; Creative Commons lisansı yok | **Eklenmedi.** Difüzyon MR'ının veremediği tek şey yön; bu yüzden eksikliği gerçek bir boşluk |
| Makak kortikal bağlantı verisi (Markov ve ark. 2014) | Korteks alanları arası yönlü güçler | Makale ekleriyle yayımlandı; yeniden dağıtım koşulu okunacak | Okunduktan sonra karar verilecek |
| İnsan Bağlantı Projesi (HCP) | İnsan beyin ağları | Veri kullanım sözleşmesi ister | Onaysız kullanılmaz |
