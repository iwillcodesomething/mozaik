"""H3/H4: stage and sex settings change only the listed physiology."""
import numpy as np

from mozaik.bio import skeleton as S


def _w(sk):
    return {p.name: (p.w, p.delay, p.lr, p.n_syn) for p in sk.net.projs}


def test_adult_and_man_equal_tuned_network():
    base = _w(S.build_skeleton(seed=7))
    assert _w(S.build_skeleton(seed=7, evre="yetiskin")) == base
    assert _w(S.build_skeleton(seed=7, evre="yetiskin", cinsiyet="erkek")) == base


def test_adolescent_changes_only_listed_projections():
    base, teen = _w(S.build_skeleton(seed=7)), _w(S.build_skeleton(seed=7, evre="ergen"))
    changed = {k for k in base if base[k] != teen[k]}
    assert "rIFG->STN_0" in changed and "IL->ITC" in changed
    assert teen["rIFG->STN_0"][0] < base["rIFG->STN_0"][0]
    # sensory relay and basal ganglia internals untouched
    for k in ("TH_sens_0->CTX_sens_0", "GPe_0->STN_0", "STN_0->GPi_0"):
        if k in base:
            assert base[k] == teen[k]


def test_girls_mature_earlier_than_boys():
    boy = _w(S.build_skeleton(seed=7, evre="ergen", cinsiyet="erkek"))
    girl = _w(S.build_skeleton(seed=7, evre="ergen", cinsiyet="kadin_yuksek_e2"))
    adult = _w(S.build_skeleton(seed=7))
    k = "rIFG->STN_0"
    assert boy[k][0] < girl[k][0] < adult[k][0]


def test_mean_input_preserved_when_density_changes():
    base, baby = S.build_skeleton(seed=7), S.build_skeleton(seed=7, evre="bebek")
    pb = {p.name: p for p in base.net.projs}["PFC->PFC"]
    pc = {p.name: p for p in baby.net.projs}["PFC->PFC"]
    assert pc.n_syn > pb.n_syn
    ratio = (pc.weights.sum() / pc.post.n) / (pb.weights.sum() / pb.post.n)
    assert abs(ratio - 1.0) < 0.15
