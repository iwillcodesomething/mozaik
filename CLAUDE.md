# Mozaik — çalışma notları

- Belgeler ve kullanıcıya yazılanlar Türkçe; kod ve commit mesajları İngilizce olabilir.
- Her sürüm ayrı dalda, taslak PR. Kullanıcının açık onayı olmadan `main`'e birleştirme yok.
- Çalışma zamanında dış API yok. Veri setleri indirilip repoya konur, lisansı `docs/VERI.md`'ye yazılır.
- Kullanıcının bilgisayarı yok: her şey GitHub Actions'ta derlenir/test edilir, yerel adım önerme.
- Yeni bölge: `mozaik/regions/<ad>/` (model.py + test_*.py), yollar `mozaik/circuits/`. Bulgu testleri `mozaik/validation/findings_vN.py`.
- Bir değişiklikten sonra `python -m mozaik.validation --update-docs --out docs/rapor` ile `docs/DOGRULUK.md`, `docs/rapor/` ve `docs/dogruluk.json` yenilenir. Geçen bir bulgu bozulursa CI kırmızı olur; bunu ayarla gizleme, açıkça yaz.
- Kararlar `docs/KARARLAR.md`'ye eklenir. Bir hedef tutmazsa tabloda ve PR'da açıkça yaz.
- Bir sonucu tutturmak için ayarlanan her parametre `mozaik/validation/holdout.py` (`TUNED`) listesine yazılır ve ayrı grupta (kaydırılmış tohumlar) doğrulanır. Ayarlarken ayrı grubu kullanma.
