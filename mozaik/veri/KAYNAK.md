# aal_baglanti.csv nereden geldi

| | |
|---|---|
| Veri | AAL90 yapisal baglanti (88 saglikli yetiskin) |
| DOI | 10.17605/OSF.IO/YW5VF |
| Lisans | CC BY 4.0 |
| Atif | Skoch, A., Rehak Buckova, B., Mares, J., Tintera, J., Sanda, P., Jajcay, L., Horacek, J., Spaniel, F. & Hlinka, J. Human brain structural connectivity matrices - ready for modelling. Scientific Data 9, 486 (2022). doi:10.1038/s41597-022-01596-9 |
| Uretim | `scripts/veri/aal_baglanti.py`, `.github/workflows/veri-cek.yml` |
| Denek | 88 saglikli yetiskin, AAL ROI_MNI_v4, 90 bolge |

Ham veri bu depoda degil. Buradaki tablo, 88 deneyin ortalamasinin iki yonde
ortalanmasiyla ve 90 atlas bolgesinin Mozaik toplulklarina katlanmasiyla
uretildi; degerler en buyuk hucreye gore 0-1 araliginda. Hangi atlas
bolgesinin hangi toplulugu temsil ettigi `scripts/veri/aal_eslesme.py`
icinde; atlasin karsilamadigi topluluklar orada `YOK` listesinde.

Tabloyu yeniden uretmek icin Actions'ta `veri-cek` is akisini elle calistir.
