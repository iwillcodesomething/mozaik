# Depoyu herkese açmaya hazırlık

*13 Aralık 2026. Görünürlük değiştirilmedi; bu belge açmadan önceki kontrolün kaydı.*

## Sonuç

Açmaya engel bir şey bulunmadı. Aşağıdaki iki konu bir karar ister, ikisi de engel değildir.

## Ne tarandı

Bütün dallardaki 29 commit'in tamamı (`git log --all -p`), 178 dosya yolu, PR açıklamaları ve yorumları, sürüm (Release) notları, iş akışı dosyası.

| Kontrol | Sonuç |
|---|---|
| Anahtar, token, parola (GitHub, AWS, Google, Slack, özel anahtar ve `api_key = "..."` biçimleri) | Yok |
| İş akışında gizli değer | Yok; yalnızca GitHub'ın her çalıştırmada verdiği geçici `github.token` |
| Commit yazarlarının e-posta adresleri | Yalnızca `noreply` adresleri (GitHub ve Anthropic); kişisel adres yok |
| Telefon, adres, cihaz bilgisi | Yok |
| Büyük ya da ikili dosya | Yalnızca projenin kendi ürettiği grafikler (`docs/rapor/*.png`); 300 KB üstünde dosya yok |
| Dış veri seti | Yok (bkz. [VERI.md](VERI.md)) |

## Karar isteyen iki konu

1. **Proje sahibinin adı.** Belgelerde ve kod yorumlarında proje sahibinin yalnızca ilk adı geçiyor (KARARLAR.md'de verdiği kararlar, holdout.py'de "kural" notu; geçmişte 44 satır). Soyadı ya da iletişim bilgisi yok. İstenirse güncel dosyalarda "proje sahibi" olarak değiştirilebilir; geçmişteki eski sürümlerde yine görünür. Geçmişi yeniden yazmak (force-push) önerilmez: açık PR'ları ve sürüm bağlantılarını bozar, kazancı küçüktür.
2. **Açılınca görünür olacaklar.** Kodun yanında bütün dallar (V1–V5, deneme sayfası, biyolojik katman), PR açıklamaları, Actions çalıştırma kayıtları ve sürüm dosyaları da herkese açık olur. Bunlarda gizli bilgi bulunmadı; KARARLAR.md proje sahibinin talimatlarını özetler (ör. "birleştir" onayları).

## Lisans

[AGPL-3.0](../LICENSE). Bağımlılıklar (NumPy, SciPy, Matplotlib: BSD türü; pytest: MIT) AGPL ile uyumlu. Canlı sayfanın JavaScript motoru projenin kendi kodu. Makalelere yapılan atıflar (bulgu ölçütleri, bölge bağlantıları) telif sorunu yaratmaz; makalelerden metin ya da şekil kopyalanmadı.

## Açılış

Ekrem repoyu 13 Aralık 2026'da herkese açtı. Canlı sayfa ve sürüm dosyaları artık giriş yapmadan iniyor.

## Açılınca kazanılanlar

- Actions dakikası sınırı kalkar (açık depolarda standart makineler ücretsizdir).
- Canlı sayfa GitHub Pages ile normal bir web adresinden açılabilir; giriş ve indirme gerekmez. Pages ayrıca açılmalıdır.
- Sürüm dosyaları giriş yapmadan indirilebilir.
