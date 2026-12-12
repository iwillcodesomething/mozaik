# Mimari

## Klasörler

```
mozaik/
  core/        ortak katman: bölge arayüzü, nörokimyasal ortam, bağlantı haritası, beyin
  regions/     her bölge kendi klasöründe: model.py + kendi testleri (test_*.py)
    sensory/   yer tutucu duyusal/bağlamsal girdi (V3 ve V5'te gerçek bölgelerle değişecek)
    vta/       ventral tegmental alan
    striatum/  ventral, dorsomedial, dorsolateral striatum
    pfc/       prefrontal korteks (OFC/mPFC, lateral PFC, rIFG)
  circuits/    bölgeleri ve yolları birleştiren devreler (v1.py)
  tasks/       deney düzenekleri: Pavlov koşullanması, seçim görevleri, gecikmeli seçim, dur sinyali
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

1. Bölgeler anatomik ileri besleme sırasıyla çalışır (V1: duyusal → PFC → striatum → VTA). Sırada daha sonra gelen bir bölgeden gelen girdi bir önceki adımdan okunur (bir adımlık iletim gecikmesi).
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
