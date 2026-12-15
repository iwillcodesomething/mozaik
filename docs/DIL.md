# Dil hattı: bebek gibi öğrenme

Hedef, beynin bir bebek gibi duyduklarından dil öğrenmesi. İlk adım (D1), bebeklerin ilk aylarda yaptığı şey: kesintisiz bir ses akışında kelimelerin nerede başlayıp bittiğini, hangi sesin hangisini izlediğinin istatistiğinden bulmak (Saffran, Aslin ve Newport 1996).

## İlke

- Ağın içine hiçbir dile özgü kural, sözlük, hece listesi ya da dil bilgisi konmadı.
- Ağ ham harf akışını duyar. Boşluklar ve noktalama atılır; harfler küçültülür, Türkçe harfler dahil her alfabe aynı şekilde işlenir.
- Türkçe, İngilizce ve rastgele kelimelerden kurulmuş yapay bir dil **aynı ağ ve aynı ayarlarla** ölçülür.
- Ayarlı değerler `mozaik/validation/holdout.py` içinde (BIO_TUNED, D1 satırları); ayar grubunda (tohum 0, 1, 2) seçildi, ayrı grupta (TEST_OFFSET) hiç kullanılmadan sınandı.

## Ağ

`mozaik/bio/dil.py`, biyolojik katmanın aynı motoruyla (Izhikevich nöronları, iletken sinapslar):

| Topluluk | Nöron | Görev |
|---|---|---|
| A1 (birincil işitme korteksi) | 300 | Her harf, 15 nöronluk seyrek bir kodla temsil edilir. Kod harfin kendisinden bir karma işleviyle çıkar; dile göre seçilmez. |
| STG (üst temporal girus, Wernicke çevresi) | 600 | Son iki ve son üç harfi taşır (kısa süreli bağlam). |
| STG ara nöronları (hızlı ateşleyen) | 60 | A1'i baskılar, tahmin edilmeyen harfleri öne çıkarır. |

STG → A1 sinapsları öğrenir (zamanlamaya bağlı plastisite, yumuşak sınırlar). Bir harf duyulduktan sonra STG, sıradaki harfin A1 kodunu önceden hafifçe uyarmayı öğrenir. Bu ön uyarma, ağın "sıradaki ses ne olacak" beklentisidir.

**Sınır nasıl bulunur:** her harften sonra, sıradaki harfin A1 nöronlarındaki zar geriliminin diğer harflere göre ne kadar yüksek olduğu ölçülür. Kelime içinde sıradaki harf tahmin edilebilir, beklenti yüksektir; kelime sonunda düşer. Beklentinin yerel en düşük olduğu yerlere sınır konur. Kural her dilde aynıdır.

## Sonuçlar (13 Aralık, motorun parça başına rastgele dizileriyle)

| Kimlik | Bulgu | Ayar grubu | Ayrı grup |
|---|---|---|---|
| D1-01 | Saffran yapay dili: kelimeler kelime parçalarından tanıdık | ✅ her denekte (fark +1,0 ile +1,3 mV) | ✅ her denekte (+0,9 ile +2,3 mV) |
| D1-02 | Türkçe, duyulmamış cümlelerde sınır | 🟡 F1 0,25, rastgele 0,20 | ✅ F1 0,26, rastgele 0,20 |
| D1-03 | İngilizce, duyulmamış cümlelerde sınır | ✅ F1 0,38, rastgele 0,28 | 🟡 F1 0,32, rastgele 0,28 |
| D1-04 | Yapay dil, duyulmamış cümlelerde sınır | ✅ F1 0,44, rastgele 0,24 | ✅ F1 0,50, rastgele 0,24 |
| D1-05 | Sınırda beklenti kelime içinden düşük | ✅ 9/9 | ✅ 9/9 |

İki grupta da 4/5. Ölçüt: rastgele sınırdan en az 0,05 yüksek ve her denekte rastgeleden yüksek.

## Dürüst değerlendirme

- **Türkçe zayıf.** Türkçede kelimeler uzun ve eklerle büyüyor; ağ ekleri çoğu zaman ayrı kelime sayıyor (ör. "an·nen·gel·di"). Bebekler de ilk aylarda sık ekleri ayrı birim gibi işler; ama bu, ölçütün sınırında bir sonuç.
- **Kesinlik düşük** (0,17–0,37): ağ gerçek sınırların yarısından fazlasını buluyor, ama fazladan sınır da koyuyor.
- İngilizcede sonuç denekler arasında oynuyor (ayar grubunda geçti, ayrı grupta kısmen).
- Bu, bir bebeğin ilk aylarındaki istatistiksel öğrenmenin küçük bir benzeri. Kelimenin anlamı D2'de (kelime ile nesneyi eşleme, aşağıda) başlıyor.

## Ana beyne bağlı dil ağı (yol haritası 7. adım)

Dil ağı büyük beynin parçası (KARARLAR #96): `DIL_A1`, `DIL_STG`, `DIL_STG_FS`; STG hipokampus CA3 ve PFC'ye zayıf bağlarla, işitsel talamus dil A1'ine bağlı. Aynı D1 deneyleri `python -m mozaik.bio.dil_bulgular --beyin` ile bütün beyinde çalışıyor; CI iki yeri de, iki tohum grubunda ölçüyor (önizleme sürümünde `dil-tek-*.md` ve `dil-beyin-*.md`).

## D2: kelime ile nesneyi eşleme (KARARLAR #102)

Bebek kelimeleri duyarken önünde birkaç nesne görür; hangi kelimenin hangi nesne olduğunu kimse söylemez. Kelime ile nesnesi sahneden sahneye hep birlikte çıkar, öteki eşleşmeler gelip gider. Bu birlikte görülmeden öğrenme 12–14 aylık bebeklerde ölçüldü (Smith ve Yu 2008).

`mozaik/bio/dil_anlam.py`: D1 ağına bir nesne katmanı (inferotemporal korteks, 300 nöron) eklendi. Her nesne kimliğinden hesaplanan seyrek bir kodla temsil edilir; üst temporal girus → nesne bağlantısı, bir nesne görünürken duyulan seslerle güçlenir. Sınamada kelime nesne görünmezken duyulur; kodu en çok uyarılan nesne seçilmiş sayılır. Türkçe, İngilizce ve uydurma kelimeler aynı ağ ve aynı ayarlarla ölçülür.

| Kimlik | Bulgu | Ayar grubu | Ayrı grup |
|---|---|---|---|
| D2-01 | Türkçe: 6 kelime, ikişerli 30 sahne, hedef nesne | ✅ %100 | ✅ %92 |
| D2-02 | İngilizce | ✅ %100 | ✅ %97 |
| D2-03 | Uydurma kelimeler | ✅ %100 | ✅ %100 |
| D2-04 | Kontrol: tutarsız eşlemede şans düzeyi | ✅ %40 | ✅ %60 |
| D2-05 | Belirsizlik arttıkça zorlaşır, şanstan yüksek kalır (Yu ve Smith 2007; yetişkin %89/%76/%53) | ✅ %76/%66/%56 | ✅ %75/%69/%56 |

İki grupta 5/5. Şans düzeyi D2-01–04'te %50, D2-05'te %25.

**Dürüst değerlendirme:** ağ bebeklerden iyi; bebek deneyinde ölçü bakma süresiydi (hedefe yaklaşık %55–60) ve bebek dikkatini kaybeder, unutur, ağda ikisi de yok. Bu yüzden ölçüt "şanstan yüksek", sayılar bebekle birebir karşılaştırılmamalı. İkili sahnede yetişkinlerden düşük, dörtlüde yakın. Nesneler gerçek görüntü değil, soyut kodlar.

Nesne katmanı ana beynin dil ağına da bağlı (`DIL_OBJ`); yalnız dil ağından giriş aldığı için beynin öteki bölgelerini değiştirmiyor. CI aynı beş bulguyu bütün beyinde de ölçüyor (`dil2-beyin-*.md`): iki grupta 5/5 (ayar grubu: üç dilde %97, kontrol %50, 2/3/4 nesne %82/%66/%51; ayrı grup: üç dilde %100, kontrol %59, %74/%66/%59).

## Canlı sayfada: Konuş sekmesi

Sekme büyük beynin kendi dil ağını çalıştırır (KARARLAR #100); ödül ve korku görevlerini yapan beyin aynıdır.

- Yazdığınız cümleyi beyin harf harf duyar ve öğrenir (Öğrenme düğmesi yalnız dil sinapslarının öğrenmesini kapatır). Altında kelimeleri nerede böldüğü gösterilir.
- Duyarken üst temporal girusun, hipokampusun (CA3) ve PFC'nin ateşlemesi, sessizlikteki değerleriyle birlikte yazılır.
- "Örnek dinlet" seçilen dilden çocuğa söylenen cümleler okutur.
- "Mırıldansın" ağın en çok beklediği harfleri art arda söyletir; öğrendikçe mırıldanma dile benzemeye başlar.
- Sayfa açıldığında dil ağı üç dilde kısa bir eğitim almış hâldedir; "Hiç duymamış bebek" yalnız dil sinapslarını sıfırlar.

## Veri

`mozaik/bio/veri/dil/tr.txt` ve `en.txt`: bu proje için yazılmış, çocuğa yönelik kısa cümleler (yaklaşık 140'ar). Deponun lisansıyla dağıtılır; dış veri değildir.
