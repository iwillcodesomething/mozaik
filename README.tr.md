# Mozaik

*[English](README.md) · Türkçe. Güncel sayılar ve mimari özeti İngilizce README'dedir; ayrıntılı belgeler `docs/` klasöründe Türkçedir.*

**İnsan davranışını üreten açık bir beyin modeli ve onun test tablosu.**

Mozaik, beyni tarama ya da beyin aktarımı olmadan, yalnızca yayımlanmış sinirbilim bulgularından kurmaya çalışır. Her beyin bölgesi ayrı bir modüldür; bölgeler bilinen anatomik yollarla tek bir sisteme bağlanır. Başarı tek bir ölçüyle tutulur: **sistem bilinen insan ve hayvan bulgularından kaçını yeniden üretiyor?** Bu sayı her değişiklikte GitHub Actions'ta yeniden ölçülür ve [docs/DOGRULUK.md](docs/DOGRULUK.md) tablosunda durur.

Araştırma aracıdır; tıbbi ya da psikolojik bir iddia taşımaz.

**Çalışıyor mu?** Henüz değil, ve bunun ölçüsü yazılı: [docs/DOGRULUK.md](docs/DOGRULUK.md) başındaki beş maddelik karne (tek beyin, bulgu başına 12+ denek ve güven aralığı, ayarsız grupta tutma, Python ve telefon motorunun aynı sonucu vermesi, telefonda gerçek zaman). Bugün biri tutuyor, ikisi kısmen.

## Dürüst sınırlar

Ayrıntısı [docs/GERCEKCILIK.md](docs/GERCEKCILIK.md) belgesinde. Kısaca:

- **Bu bir insan beyni kopyası değildir.** İnsan beyninde yaklaşık 86 milyar nöron vardır ve hücre düzeyinde bir bağlantı haritası yoktur. Bugün nöron düzeyinde bütün beyni simüle edilen tek hayvan sirke sineğidir (yaklaşık 140 bin nöron).
- **İki model var.** `main` dalındaki model, her bölgeyi birkaç denklemle anlatan bir formül modelidir; nöron içermez. Ateşleyen nöronlardan oluşan **biyolojik katman** ayrı dallarda geliştiriliyor (37 bölge; 3.650 nöronluk sürüm ve 10.950 nöron, 1,19 milyon sinapslık büyük sürüm) ve henüz `main`'e alınmadı.
- **Ayarlanmış değerler var.** Bazı bulguları tutturmak için seçilen değerler [mozaik/validation/holdout.py](mozaik/validation/holdout.py) içinde listelenir ve ayarda hiç kullanılmamış ayrı bir sanal denek grubunda yeniden sınanır. Ayarlı değer sayısı bulgu sayısına yakın olduğu sürece "geçti" sonucu sınırlı bir kanıttır.
- **Duygu, vicdan ya da bilinç iddiası yoktur.** Modellenen şey bu durumların ölçülebilir karşılıklarıdır (amigdala tepkisi, korkunun sönmesi, ödül beklentisi gibi). Ağın bir şey hissettiği söylenemez.
- **Dil:** dil hattının ilk aşaması, bebeklerin duydukları ses akışından sözcük sınırı bulmasını taklit eder; anlam ve konuşma yoktur.

Tutmayan bulgular gizlenmez; tablolarda ❌ ve 🟡 olarak, nedenleriyle birlikte durur ([docs/KARARLAR.md](docs/KARARLAR.md)).

## Denemek

**Canlı beyin sayfası:** ateşleyen ağın kendisi telefonun ya da bilgisayarın tarayıcısında çalışır. Bir görev seçilir (iki slot makinesi, korku koşullanması, uyaran ver, serbest), nöronlar canlı izlenir, "Uyaran ver" sekmesinde basit bir uyarana beynin hangi bölgelerinin nasıl tepki verdiği düz Türkçe okunur, bir bölgeye hasar verilir ya da dopamin ayarlanır. Sayfa her yapımda Actions çıktısında ve sürüm (Release) dosyalarında yer alır; tek bir HTML dosyasıdır, internetsiz açılır.

**Deney sayfası (formül modeli):** her deney ve her hasar/ilaç seçeneği önceden simüle edilip sayfaya gömülür: [mozaik.html](https://github.com/iwillcodesomething/mozaik/releases/latest/download/mozaik.html).

**Sonuçlar:** Actions → son çalıştırma → iş özetinde bulgu tabloları; grafikler [docs/rapor](docs/rapor) klasöründe.

## Kendi bilgisayarında çalıştırmak

Python 3.10 veya üstü gerekir.

```
pip install -r requirements.txt
python -m pytest -q                                          # birim testleri
python -m mozaik.validation --out out                        # bütün bulgular (formül modeli)
python -m mozaik.validation --update-docs --out docs/rapor   # tabloyu ve grafikleri yenile
python -m mozaik.demo --out out/deneme                       # deney sayfası
```

Çalışma zamanında hiçbir dış servis ya da API kullanılmaz.

## Belgeler

- [Yol haritası](docs/YOL-HARITASI.md)
- [Doğruluk tablosu](docs/DOGRULUK.md)
- [Gerçekçilik değerlendirmesi](docs/GERCEKCILIK.md)
- [Mimari](docs/MIMARI.md)
- [Kararlar](docs/KARARLAR.md)
- [Veri ve lisanslar](docs/VERI.md)

## Katkı

Bir bulgu eklemek için: kaynağı (makale), sayısal ölçütü ve ölçütün ayardan önce yazıldığını gösteren bir değişiklik gerekir. Ayarlanan her yeni değer `holdout.py`'ye yazılır ve ayrı grupta sınanır.

## Lisans

[GNU Affero Genel Kamu Lisansı, sürüm 3](LICENSE) (AGPL-3.0). Kodu değiştirip bir ağ hizmeti olarak sunan herkes, değiştirilmiş kaynak kodunu da kullanıcılarına açmak zorundadır.

Dışarıdan gelen veri kendi lisansıyla taşınır; atıflarıyla birlikte [THIRD_PARTY.md](THIRD_PARTY.md) dosyasında listelenir. Şu an tek kalem, Škoch ve ark., Scientific Data 9, 486 (2022) insan yapısal bağlantı matrislerinden türetilen bir tablo; CC BY 4.0 ile kullanılıyor. Ham veri burada yeniden dağıtılmaz, çalışma zamanında da hiçbir şey indirilmez.
