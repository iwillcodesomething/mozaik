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
    entorhinal/  entorinal korteks (grid hücreleri; nesne/bağlam girdisi)
    hippocampus/ hipokampus (yer hücreleri, hızlı olay belleği, uykuda yeniden oynatma, gizli durumlar)
    neocortex/   neokorteks (yavaş öğrenen uzun süreli depo)
    insula/      insula (acı ve beklenen kayıp)
    amygdala/    amigdala (BLA: korku öğrenmesi, duygusal bellek; CeA: korku çıktısı)
    vmpfc/       ventromedial PFC / infralimbik korteks (kalıcı sönme izi)
    acc/         anterior singulat korteks (çatışma, kontrol, bilgi primi)
    hypothalamus/ hipotalamus PVN ve stres ekseni (CRH → ACTH → kortizol)
  circuits/    bölgeleri ve yolları birleştiren devreler (v1.py … v4.py; build_latest en yenisi)
  tasks/       deney düzenekleri: Pavlov koşullanması, seçim görevleri, gecikmeli seçim, dur sinyali,
               sürekli dikkat, gecikmeli ödülü bekleme, sönme ve geri dönüş, kelime çifti
               belleği (günlerce süren sanal yaşam), su labirenti, korku koşullanması,
               karışık kumar, flanker, ufuk görevi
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

## V3 eklemeleri: hafıza

| Kaynak | Hedef | İleti | Anatomik dayanak |
|---|---|---|---|
| konum (görev) | entorinal korteks (MEC) | yol entegrasyonu | medial entorinal grid sistemi (Hafting ve ark. 2005) |
| bağlam, nesne, hatırlatma ipucu | entorinal korteks (LEC) | glutamat | lateral entorinal korteks (Witter ve ark. 2017) |
| entorinal korteks | hipokampus | perforan yol | EC II → dentat girus/CA3, EC III → CA1 |
| duyusal.özellikler | hipokampus | glutamat | duyusal ilişkilendirme korteksi → EC → hipokampus (kısaltılmış) |
| hipokampus.özellikler (yer + durum) | striatum | glutamat | ventral subikulum → nükleus akumbens (Groenewegen ve ark. 1987) |
| hipokampus.yeniden oynatma | neokorteks | glutamat | CA1/subikulum → EC V → neokorteks (uykuda keskin dalgalar) |
| hipokampus.hatırlanan | neokorteks | glutamat | aynı geri izdüşüm, uyanık hatırlamada |
| uyku (görev) | bazal önbeyin, hipokampus | durum | uykuda kolinerjik sessizlik (Hasselmo 1999) |

Yeni mekanizmalar:

- **Grid hücreleri:** her hücre, 60° aralı üç düzlem dalganın toplamı. 6 modül, aralıklar 0,35 m'den 1,42 katla büyür (Stensola ve ark. 2012).
- **Yer hücreleri:** BTSP ile tek seferde oluşur (Bittner ve ark. 2017). Hayvan yeni bir yerdeyken (ya da rastgele bir "plato" anında) bir hücre o anki grid girdisini ağırlık olarak alır. Farklı aralıklı modüller yalnızca bir noktada üst üste bindiği için çoğu hücrenin tek alanı olur.
- **Olay belleği (CA3):** seyrek örüntüler (yarısı ipucu, yarısı hatırlanacak öge), tek sunumda Hebb öğrenmesiyle kaydedilir. Her yeni kayıt eski izleri biraz siler (palimpsest). Erken LTP bileşeni birkaç saatte söner. Kayıt gücü asetilkolinle ölçeklenir.
- **Uykuda yeniden oynatma:** kayıtlı bir örüntünün yarısından başlayıp CA3'ün tamamladığı örüntü neokortekse gönderilir. Asetilkolin hem oynatma olaylarının sayısını (keskin dalga) hem CA3 geri beslemesini bastırır.
- **Neokorteks:** yalnızca oynatmadan, yavaş öğrenir, izleri çok yavaş söner (tamamlayıcı öğrenme sistemleri; McClelland ve ark. 1995). Hatırlamada kendi cevabını hipokampusunkiyle karşılaştırır; tutarlı olanı verir.
- **Gizli durumlar (bağlam ve sönme):** hipokampus, ödül beklentisi art arda boşa çıkınca "yeni bir durum" açar (Gershman, Blei & Niv 2010; Redish ve ark. 2007). Hangi durumda olunduğu bağlama, yakınlığa (kuvvet yasası) ve son sonuca göre çıkarılır. Striatum, ipucunu durumla birleşik olarak görür; bu yüzden sönme eski öğrenmeyi silmez.
- **Su labirentinde yön seçimi:** yer hücreleri striatumdaki eleştirmene ve yön seçen aktöre girdi verir; dopamin hatası ikisini de eğitir (Foster, Morris & Dayan 2000).

Tam liste koddadır: `mozaik/circuits/v3.py`.

## V4 eklemeleri: duygu

| Kaynak | Hedef | İleti | Anatomik dayanak |
|---|---|---|---|
| şok (görev) | insula → amigdala | acı | spinotalamik yol → posterior insula → BLA (Shi & Davis 1999) |
| kumar (görev) | insula, PFC | beklenen kazanç/kayıp | anterior insula ve vmPFC/OFC (Tom ve ark. 2007) |
| insula.kayıp | amigdala | glutamat | insula → amigdala |
| hipokampus.özellikler, bağlam × durum | amigdala, vmPFC | glutamat | ventral hipokampus → BLA ve IL (Maren & Fanselow 1995) |
| vmPFC.sönme | amigdala | glutamat → ITC (GABA) | IL → interkalat hücreler → CeA baskısı (Quirk & Mueller 2008) |
| amigdala.hata | vmPFC, hipokampus | glutamat | BLA → IL; BLA → ventral hipokampus |
| amigdala.CeA | locus coeruleus, hipotalamus | CRF/glutamat | CeA → LC (Van Bockstaele 1998); CeA → BNST → PVN |
| amigdala.bellek etkisi | hipokampus | glutamat (β-adrenerjik) | BLA → hipokampus (McGaugh 2004) |
| amigdala.kayıp değeri, PFC.seçenek değeri, ACC.bilgi primi | striatum | glutamat | BLA, OFC ve ACC → ventral striatum |
| hipotalamus.kortizol | hipokampus | kortizol (kan) | hipokampal glukokortikoid reseptörleri |
| hipokampus.fren | hipotalamus | glutamat → GABA | ventral subikulum → BNST → PVN (Herman ve ark. 2005) |
| striatum.tepkiler | ACC | durum | iki tepkinin aynı anda etkinliği (çatışma; Botvinick ve ark. 2001) |
| ACC.kontrol | PFC | glutamat | ACC → lateral PFC |
| ACC.temkin | striatum | glutamat | ACC/pre-SMA → STN eşiği |
| VTA.hata | ACC → LC | dopamin | V2'de doğrudan VTA → LC idi; V4'te ACC üzerinden (Aston-Jones & Cohen 2005) |

Yeni mekanizmalar:

- **Korku öğrenmesi (BLA):** ses, bağlam ve hipokampusun bağlam × durum kodu şokla zamansal fark (TD) öğrenmesiyle eşleşir. Şok gelmeyince oluşan negatif hata iki şey öğretir: amigdalada saatler içinde silinen kısa süreli bir baskı ve IL'de (vmPFC) bağlama bağlı kalıcı bir sönme izi. CeA çıktısı = anlık tehdit + koşullanmış korku.
- **Duygusal bellek:** duygusal bir olay BLA'yı etkinleştirir; BLA'nın etkisi noradrenalinle ölçeklenir (β-adrenerjik; propranolol keser). Olaydan hemen sonra hipokampustaki izleri uykuda yeniden oynatılmak için öne alır (sinaptik etiketleme ve yakalama).
- **Kayıptan kaçınma:** insula beklenen kaybı amigdalaya taşır; amigdala bunu noradrenalin düzeyiyle ölçekleyip seçime ek ceza olarak verir. PFC beklenen değeri verir. İkisi striatumda toplanır.
- **ACC:** (1) iki tepki biriktiricisinin çarpımını çatışma olarak ölçer; denemedeki çatışma sonraki denemede PFC'nin hedefe dikkatini artırır (Gratton). (2) Tepkiden sonraki çatışma (hatanın işareti) sonraki denemede tepki eşiğini yükseltir. (3) Belirsizlik ve kalan seçim sayısıyla büyüyen bir bilgi primi verir (yönlü keşif). (4) Dopamin hatasının büyüklüğünü LC'ye "şaşırma" olarak iletir.
- **Flanker:** iki tepki birbirini baskılayan sızıntılı biriktiricilerle yarışır (Usher & McClelland 2001); dikkat başta geniş, birkaç yüz ms içinde hedefe daralır (White ve ark. 2011). Beyin bu görevde 10 ms adımla çalışır.
- **Stres ekseni:** CRH → ACTH → kortizol, zaman sabitleri 5/10/95 dakika; günlük sürüş sabah 7 civarı tepe yapar; kortizol ve deksametazon glukokortikoid reseptörü üzerinden PVN ve hipofizi baskılar; hipokampus stres sürüşünü frenler.

Tam liste koddadır: `mozaik/circuits/v4.py`.
