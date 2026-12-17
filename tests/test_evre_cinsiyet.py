"""H3/H4: stage and sex settings change only the listed physiology."""
import numpy as np

from mozaik.bio import skeleton as S


def _w(sk):
    return {p.name: (p.w, p.delay, p.lr, p.n_syn) for p in sk.net.projs}


def test_adult_and_man_equal_tuned_network():
    base = _w(S.build_skeleton(seed=7))
    assert _w(S.build_skeleton(seed=7, evre="yetiskin")) == base
    assert _w(S.build_skeleton(seed=7, evre="yetiskin", cinsiyet="erkek", tipik=True)) == base
    # a measured man is one person: only infralimbic output and striatal
    # dopamine learning differ from the typical brain (KARARLAR #87)
    man = _w(S.build_skeleton(seed=7, evre="yetiskin", cinsiyet="erkek"))
    changed = {k for k in base if base[k] != man[k]}
    assert changed and all(k.startswith("IL->") or "->STR" in k or "->VS" in k for k in changed)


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


def test_schedule_snapshots_match_named_stages():
    from mozaik.bio.evreler import takvim, EVRELER, EVRE_YASI
    for k, y in EVRE_YASI.items():
        t, e = takvim(y), EVRELER[k]
        for f in ("kontrol", "gecikme", "yogunluk", "da_ogrenme", "plastisite"):
            assert abs(getattr(t, f) - getattr(e, f)) < 1e-9


def test_growing_keeps_learned_differences():
    import numpy as np
    from mozaik.bio.skeleton import build_skeleton
    from mozaik.bio.evreler import yasa_gec
    sk = build_skeleton(seed=0, evre="ergen")
    net = sk.net
    pr = [p for p in net.projs if p.pre.name == "PFC" and p.post.name.startswith("STR")][0]
    rng = np.random.default_rng(0)
    net.sw[pr.idx] *= rng.uniform(0.5, 1.5, len(pr.idx))     # pretend it learned
    before = net.sw[pr.idx].copy()
    yasa_gec(sk, 30.0)
    after = net.sw[pr.idx]
    r = after / before
    assert np.allclose(r, r[0]) and abs(r[0] - 1 / 0.8) < 1e-6   # one factor: control matures
    assert sk.yas == 30.0


def test_people_overlap_and_differ_only_on_average():
    import numpy as np
    from mozaik.bio.cinsiyet import birey
    k = [birey("kadin_dusuk_e2", s).il for s in range(400)]
    e = [birey("erkek", s).il for s in range(400)]
    assert abs(np.mean(e) - 1.0) < 0.03 and abs(np.mean(k) - 0.85) < 0.03
    # same woman, two phases: same person
    assert abs(birey("kadin_yuksek_e2", 7).da / 1.10 - birey("kadin_dusuk_e2", 7).da) < 1e-12
    # heavy overlap: most women fall inside the men's range
    assert np.mean([(min(e) <= x <= max(e)) for x in k]) > 0.9


def test_adolescent_extinction_pathway_learns_slower():
    """The only two synapses that learn an extinction keep a fraction of their
    learning rate in adolescence, and nothing else in the brain does."""
    from mozaik.bio import evreler as E

    base, teen = _w(S.build_skeleton(seed=7)), _w(S.build_skeleton(seed=7, evre="ergen"))
    slower = {k for k in base if base[k][2] and teen[k][2] / base[k][2] < 0.5}
    assert slower, "no projection learns slower in adolescence"
    for k in slower:
        post = k.split("->")[1]
        assert E._base(post) in E.SONME_HEDEF, k
        assert abs(teen[k][2] / base[k][2] - E.ERGEN_SONME) < 1e-9
    # both of them are there, for every cue channel
    assert any(k.endswith("->IL") for k in slower)
    assert any("->BLA_ext" in k for k in slower)


def test_extinction_dip_is_off_outside_adolescence():
    from mozaik.bio import evreler as E

    for evre in ("yetiskin", "bebek"):
        assert E.EVRELER[evre].sonme == 1.0
        base, other = _w(S.build_skeleton(seed=7)), _w(S.build_skeleton(seed=7, evre=evre))
        for k in base:
            if E._base(k.split("->")[1]) in E.SONME_HEDEF and base[k][2]:
                # whatever else the stage scales, it is not the extinction rate
                assert other[k][2] / base[k][2] == E.EVRELER[evre].plastisite
