"""The atlas table bends the wiring only when it is asked to.

The table of human connection strengths is a prior, not a measurement of this
model, so with the flag at 0 the brain must come out exactly as before. These
tests also pin what the atlas is not allowed to do: speak about a pair it does
not cover, and read an empty cell as an absent pathway.
"""
import numpy as np

from mozaik.bio import skeleton as S
from mozaik.veri import atlas as A


def _sahte_tablo(monkeypatch, hucreler):
    """Put a table in place of the fetched one, without touching the repo."""
    dolu = [v for v in hucreler.values() if v > 0]
    monkeypatch.setattr(A, "_TABLO", dict(hucreler))
    monkeypatch.setattr(A, "_ORT", sum(dolu) / len(dolu))
    A.sifirla()


def test_kapali_bayrak_hicbir_sey_degistirmez(monkeypatch):
    _sahte_tablo(monkeypatch, {("BLA", "PFC"): 1.0, ("PFC", "BLA"): 1.0})
    kw = {"w": 0.05, "w_max": 0.2}
    assert A.uygula("BLA", "PFC", dict(kw), 0.0) == kw
    assert A.rapor()["uygulandi"] == 0


def test_tablo_yokken_motor_ayni_kalir():
    """With no table fetched the atlas can say nothing at all."""
    A._TABLO, A._ORT = None, 0.0
    if not A.var():
        assert A.oran("AI", "PFC") is None
    A._TABLO, A._ORT = None, 0.0


def test_guclu_cift_buyur_zayif_cift_kucululur(monkeypatch):
    # the average mapped cell is 0,5: one pair sits at 1,6 times it, one at 0,4
    _sahte_tablo(monkeypatch, {("AI", "PFC"): 0.8, ("PFC", "AI"): 0.2,
                               ("ACC", "AI"): 0.5, ("AI", "ACC"): 0.5})
    guclu = A.uygula("AI", "PFC", {"w": 0.05}, 1.0)
    zayif = A.uygula("PFC", "AI", {"w": 0.05}, 1.0)
    assert guclu["w"] > 0.05 > zayif["w"]
    assert np.isclose(guclu["w"], 0.05 * 1.6)
    assert np.isclose(zayif["w"], 0.05 * 0.4)
    # the ceiling moves with the weight, so the room to learn is unchanged
    assert np.isclose(guclu["w_max"] / guclu["w"], 3.0)


def test_yarim_kazanc_yolu_yariya_kadar_ceker(monkeypatch):
    _sahte_tablo(monkeypatch, {("AI", "PFC"): 0.8, ("PFC", "AI"): 0.2,
                               ("ACC", "AI"): 0.5, ("AI", "ACC"): 0.5})
    yarim = A.uygula("AI", "PFC", {"w": 0.05}, 0.5)
    tam = A.uygula("AI", "PFC", {"w": 0.05}, 1.0)
    assert 0.05 < yarim["w"] < tam["w"]
    # halfway between the literature weight and the atlas's own
    assert np.isclose(yarim["w"], 0.5 * (0.05 + tam["w"]))


def test_atlasin_kapsamadigi_baglanti_elden_gecmez(monkeypatch):
    _sahte_tablo(monkeypatch, {("AI", "PFC"): 1.0, ("PFC", "AI"): 1.0})
    # the ventral tegmental area is not in the parcellation at all
    assert A.uygula("VTA_DA", "VS", {"w": 0.05}, 1.0)["w"] == 0.05
    assert A.rapor()["paylasilan_bolge"] == 1
    # a pair that is in the parcellation but has no cell of its own
    assert A.uygula("M1", "S1", {"w": 0.05}, 1.0)["w"] == 0.05
    assert A.rapor()["atlasta_yok"] == 1


def test_bos_hucre_yol_yok_demek_degil(monkeypatch):
    """Tractography misses fibres, so a zero leaves the literature alone."""
    _sahte_tablo(monkeypatch, {("AI", "PFC"): 1.0, ("PFC", "AI"): 0.0})
    assert A.uygula("PFC", "AI", {"w": 0.05}, 1.0)["w"] == 0.05
    assert A.rapor()["bos_hucre"] == 1


def test_kanal_numarasi_tabandan_okunur(monkeypatch):
    _sahte_tablo(monkeypatch, {("M1", "PFC"): 0.8, ("PFC", "M1"): 0.2,
                               ("ACC", "AI"): 0.5, ("AI", "ACC"): 0.5})
    assert A.uygula("M1_0", "PFC_1", {"w": 0.05}, 1.0)["w"] != 0.05
    assert A.taban("HPC_time_2") == "HPC_time"
    assert A.taban("M1_FS") == "M1_FS"


def test_asiri_degerler_sinirda_durur(monkeypatch):
    kucuk = {(a, b): 0.001 for a, b in
             (("ACC", "AI"), ("AI", "ACC"), ("M1", "S1"), ("S1", "M1"),
              ("S1", "PFC"), ("PFC", "S1"), ("PFC", "AI"))}
    _sahte_tablo(monkeypatch, {("AI", "PFC"): 1.0, **kucuk})
    # the strong cell is about eight times the average; the clamp holds it
    assert A.oran("AI", "PFC") == A.UST
    assert A.oran("PFC", "AI") == A.ALT


def test_bayrak_kapaliyken_beyin_ayni_kurulur(monkeypatch):
    """The hook in build_skeleton is inert at 0."""
    _sahte_tablo(monkeypatch, {("AI", "PFC"): 1.0, ("PFC", "AI"): 0.1,
                               ("PFC", "M1"): 0.4, ("M1", "PFC"): 0.4})
    monkeypatch.setattr(S, "ATLAS_W", 0.0)
    a = S.build_skeleton(seed=0, scale=1.0)
    monkeypatch.setattr(S, "ATLAS_W", 1.0)
    b = S.build_skeleton(seed=0, scale=1.0)
    assert len(a.net.sw) == len(b.net.sw)
    assert not np.allclose(a.net.sw, b.net.sw), "atlas hiçbir ağırlığı değiştirmedi"


def test_paylasilan_bolgede_atlas_susar(monkeypatch):
    """One atlas region, two populations: the atlas has nothing to say.

    The putamen and the caudate are the direct and the indirect pathway alike
    to this parcellation, and the pallidum is both of its segments, so one
    number read for such a pair would be multiplied into projections that
    oppose each other inside a loop.
    """
    _sahte_tablo(monkeypatch, {("STR_D1", "GPi"): 1.0, ("GPi", "STR_D1"): 1.0,
                               ("ACC", "AI"): 0.5, ("AI", "ACC"): 0.5})
    assert A.uygula("STR_D1", "GPi", {"w": 0.05}, 1.0)["w"] == 0.05
    assert A.uygula("TH_mot", "STR_D2", {"w": 0.05}, 1.0)["w"] == 0.05
    assert A.rapor()["uygulandi"] == 0
    assert A.rapor()["paylasilan_bolge"] == 2


def test_guvenilir_liste_eslesmeyle_tutarli():
    """Every population the atlas speaks for owns its atlas regions alone.

    The list in ``atlas.py`` is written by hand so that the runtime package
    does not have to import the fetching script; this test is what keeps the
    two from drifting apart.
    """
    import os
    import sys
    yol = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "scripts", "veri")
    sys.path.insert(0, yol)
    try:
        import aal_eslesme as E
    finally:
        sys.path.remove(yol)
    tekil = {ad for ad, desen in E.ESLESME.items()
             if not any(set(desen) & set(baska)
                        for b, baska in E.ESLESME.items() if b != ad)}
    assert A.GUVENILIR == tekil, f"beklenen {sorted(tekil)}"


def test_ortalama_yalniz_guvenilir_ciftlerden(monkeypatch):
    """A pair the atlas may not speak for does not move the average either.

    The pairs left out are the ones fibre tracking over-measures, so counting
    them would push every pair that is used down to the clamp's floor.
    """
    hucreler = {("ACC", "AI"): 0.5, ("AI", "ACC"): 0.5,
                ("STR_D1", "GPi"): 100.0, ("GPi", "STR_D1"): 100.0}
    monkeypatch.setattr(A, "_TABLO", None)
    monkeypatch.setattr(A, "_ORT", 0.0)
    monkeypatch.setattr(A, "CSV", "/yok/olmayan.csv")
    monkeypatch.setattr(A, "_oku", lambda: hucreler)
    # with the loud pairs counted the average would be about 50 and this pair
    # would sit at the floor; counted properly it sits exactly at the average
    monkeypatch.setattr(A, "_ORT", 0.5)
    assert A.oran("ACC", "AI") == 1.0
