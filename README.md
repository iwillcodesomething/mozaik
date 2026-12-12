# Mozaik

İnsan beynini, tarama ya da beyin aktarımı olmadan, bilinen sinirbilim bulgularını bir araya getirerek simüle etmeyi hedefleyen modüler bir proje. Her beyin bölgesi ayrı bir modül; modüller anatomik bağlantılarla tek sisteme bağlanıyor ve bütün sistem her değişiklikte bilinen insan davranışlarına ve sinir bulgularına karşı test ediliyor.

Araştırma aracıdır; tıbbi iddia taşımaz.

- [Yol haritası](docs/YOL-HARITASI.md) (V1–V14)
- [Doğruluk tablosu](docs/DOGRULUK.md): kaç bilinen bulgu tekrar üretiliyor
- [Mimari](docs/MIMARI.md)
- [Kararlar](docs/KARARLAR.md)
- [Veri ve lisanslar](docs/VERI.md)

## Sonuçları görmek

Her şey GitHub Actions'ta çalışır. **Actions → mozaik → son çalıştırma**: iş özetinde doğruluk tablosu, altta **mozaik-rapor** dosyasında grafikler ve telefonda açılan `rapor.html`. Grafikler ayrıca [docs/DOGRULUK.md](docs/DOGRULUK.md) tablosundan tek dokunuşla açılır.

## Geliştirici notu

```
pip install -r requirements.txt
python -m pytest -q                                          # birim testleri
python -m mozaik.validation --out out                        # bütün bulgular
python -m mozaik.validation --update-docs --out docs/rapor   # tabloyu ve grafikleri yenile
```
