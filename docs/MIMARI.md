# Mimari

## Klasörler

```
mozaik/
  core/        ortak katman: bölge arayüzü, nörokimyasal ortam, bağlantı haritası, beyin
  regions/     her bölge kendi klasöründe: model.py + kendi testleri (test_*.py)
    sensory/   yer tutucu duyusal/bağlamsal girdi (V3 ve V5'te gerçek bölgelerle değişecek)
    vta/       ventral tegmental alan
    striatum/  ventral, dorsomedial, dorsolateral striatum
    pfc/       prefrontal korteks (OFC/mPFC, lateral PFC, rIFG; V2'de dikkat, fark etme, bekleme)
    locus_coeruleus/  locus coeruleus (noradrenalin)
    basal_forebrain/  bazal önbeyin (asetilkolin)
    raphe/     dorsal raphe çekirdeği (serotonin)
  circuits/    bölgeleri ve yolları birleştiren devreler (v1.py, v2.py; build_latest en yenisi)
  tasks/       deney düzenekleri: Pavlov koşullanması, seçim görevleri, gecikmeli seçim, dur sinyali,
               sürekli dikkat, gecikmeli ödülü bekleme
  validation/  bilinen bulgular kaydı ve doğruluk raporu
tests/         sistem düzeyi testler
docs/          belgeler, doğruluk tablosu ve grafikler (docs/rapor/)
```

## Ortak bölge arayüzü

Her bölge `mozaik.core.Region` sınıfından türer ve şunları tanımlar:

- `inputs` / `outputs`: adlandırılmış portlar
- `step(inputs, field, dt)`: hızlı dinamik, çıktıları döndürür
- `learn(field, dt)`: plastisite; aynı adımda güncellenmiş nörokimyasal ortamı okur
- `reset()`: deneme başı (öğrenilenler kalır), `reset_learning()`: yeni sanal kişi
- `state()`: grafik ve kayıt için iç durum

Yeni bölge eklemek: `mozaik/regions/<ad>/model.py` içinde bir `Region` yaz, kendi testlerini aynı klasöre koy, `circuits/` içinde yollarını `Pathway` ile tanımla. Beyin, var olmayan bir porta bağlanan yolu açılışta reddeder.

## Bir zaman adımı

1. Bölgeler anatomik ileri besleme sırasıyla çalışır (V2: duyusal → PFC → striatum → VTA → LC → bazal önbeyin → raphe). Sırada daha sonra gelen bir bölgeden gelen girdi bir önceki adımdan okunur (bir adımlık iletim gecikmesi).
2. Nörokimyasal ortam güncellenir: bu adımda salınan dopamin vb. düzeye eklenir, tonik düzeye doğru temizlenir.
3. Bölgeler öğrenir. Böylece striatum, VTA'nın aynı adımda saldığı dopamini (ödül tahmin hatasını) kullanır.

## Nörokimyasal ortam

Dopamin, noradrenalin, serotonin ve asetilkolin noktadan noktaya değil, geniş alanlara yayılır. Mozaik bunları paylaşılan bir ortam olarak tutar: tonik taban düzey, fazik salınım, birinci dereceden temizlenme. `tonic_offset` ilaç, hastalık ve bireysel fark modelleri için kullanılır (ör. V1-14'te dopamin yüksek/düşük).

## V1 bağlantı haritası

| Kaynak | Hedef | İleti | Anatomik dayanak |
|---|---|---|---|
| duyusal.özellikler | striatum | glutamat | korteks/talamus/hipokampus → ventral striatum |
| striatum.değer | VTA | GABA | nükleus akumbens → VTA (Watabe-Uchida ve ark. 2012) |
| VTA | ortam (dopamin) | dopamin | mezolimbik ve mezostriatal yollar |
| PFC.amaç değerleri | striatum | glutamat | OFC/mPFC → dorsomedial striatum (Haber 2003) |
| PFC.sabırlı değer | striatum | glutamat | lateral PFC → kaudat (Haber 2003; McClure ve ark. 2004) |
| PFC.dur | striatum go süreci | glutamat | rIFG → STN hiperdirekt yol (Aron ve ark. 2007); V1'de kısaltıldı, STN V6'da |
| striatum.seçim | PFC | GABA → glutamat | bazal ganglion → talamus → korteks döngüsü (Alexander ve ark. 1986) |

Tam liste koddadır: `mozaik/circuits/v1.py`. Ödül, sonuç değerleri ve duyusal ipuçları şimdilik görevden doğrudan gelir; bunlar V4 (hipotalamus, insula) ve V5 (talamus, duyusal korteks) ile gerçek bölgelere bağlanacak.


## V2 eklemeleri: uyarılma ve dikkat

Bütün bulgular, eskileri de dahil, en yeni devrede (`build_latest`) test edilir. Böylece yeni bir bölge eski bir bulguyu bozarsa hemen görünür.

| Kaynak | Hedef | İleti | Anatomik dayanak |
|---|---|---|---|
| VTA.hata (işaretsiz) | LC | glutamat | ACC/OFC → LC (Aston-Jones & Cohen 2005); V2'de VTA'dan kısayol, V4'te anterior singulattan |
| stres (görev) | LC | CRF | amigdala merkez çekirdeği → LC (Valentino & Van Bockstaele 2008); yer tutucu, V4'te amigdala |
| LC | ortam (noradrenalin) | noradrenalin | LC'nin yaygın kortikal ve striatal izdüşümleri |
| PFC.talep | bazal önbeyin | glutamat | prefrontal → bazal önbeyin (Zaborszky ve ark. 1997; Sarter ve ark. 2006) |
| bazal önbeyin | ortam (asetilkolin) | asetilkolin | nükleus basalis → korteks |
| raphe | ortam (serotonin) | serotonin | dorsal raphe → striatum ve PFC |
| duyusal.kanıt | PFC | glutamat | duyusal korteks → prefrontal |
| PFC.bekleme değerleri | striatum | glutamat | mPFC/OFC → striatum |

Nörokimyasalların hedeflerdeki etkileri:

| Nörokimyasal | Hedef | Etki | Dayanak |
|---|---|---|---|
| noradrenalin | striatum | yükseldikçe seçim kazancı düşer, keşif artar | Aston-Jones & Cohen 2005; Jepma & Nieuwenhuis 2011 |
| noradrenalin | PFC | kontrol gücü ters U: hafif artışta biraz iyi, stres düzeyinde çok kötü | Arnsten 2009 |
| asetilkolin | duyusal girdi | sinyal kazancını artırır, dikkat dağıtıcının etkisini azaltır | Hasselmo & Giocomo 2006; Sarter ve ark. 2001 |
| serotonin | striatum, PFC | gecikmeleri kısa hissettirir; "ödül gelecek" inancını artırır | Doya 2002; Miyazaki ve ark. 2018 |

LC'nin tonik düzeyi, son ödüllerin hızlı ortalaması uzun süreli ortalamanın altına düştükçe yükselir (uyarlanır kazanç kuramındaki "fayda düşüşü"). Fazik patlaması ise işaretsiz sürprizle orantılıdır.

Tam liste koddadır: `mozaik/circuits/v2.py`.
