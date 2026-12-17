"""The conscience signal's second route: habenula -> dorsal raphe -> serotonin
-> the cortico-striatal "go" synapses (KARARLAR #128). These tests check the
wiring and the switch, not the behaviour; the behaviour is in the full table."""
import mozaik.bio.skeleton as S


def _5ht_projs(net):
    return [p for p in net.projs if p.name.endswith(":5ht")]


def test_kapaliyken_ne_modulator_ne_sinaps_var():
    net = S.build_skeleton(seed=0, scale=1.0, vicdan=0.06, vicdan_5ht=0.0).net
    assert "serotonin" not in net.modulators
    assert _5ht_projs(net) == []
    assert not any(p.pre.name == "LHb" and p.post.name == "DRN" for p in net.projs)


def test_acikken_yol_tam():
    net = S.build_skeleton(seed=0, scale=1.0, vicdan=0.06, vicdan_5ht=2e-5).net
    assert net.modulators["serotonin"].pop.name == "DRN"
    assert any(p.pre.name == "LHb" and p.post.name == "DRN" for p in net.projs)
    projs = _5ht_projs(net)
    assert len(projs) == S.N_STIM * S.N_ACT
    for p in projs:
        assert p.pre.name.startswith("CTX_sens_")
        assert p.post.name.startswith("STR_D1_")
        # "d2" inverts the modulator's sign: serotonin weakens the "go" synapse
        assert p.plastic == "d2"
        assert p.modulator == "serotonin"
        assert p.lr > 0


def test_kendi_sinapslari_var():
    """The serotonin set is a second, parallel set on the same pools, so it
    must not share a single synapse with the dopamine set."""
    net = S.build_skeleton(seed=0, scale=1.0, vicdan=0.06, vicdan_5ht=2e-5).net
    yeni = set()
    for p in _5ht_projs(net):
        yeni |= set(p.idx.tolist())
    eski = set()
    for p in net.projs:
        if not p.name.endswith(":5ht") and p.post.name.startswith("STR_D1_"):
            eski |= set(p.idx.tolist())
    assert yeni and eski
    assert not (yeni & eski)


def test_acmak_dopamin_kumesine_dokunmuyor():
    kapali = S.build_skeleton(seed=0, scale=1.0, vicdan=0.06, vicdan_5ht=0.0).net
    acik = S.build_skeleton(seed=0, scale=1.0, vicdan=0.06, vicdan_5ht=2e-5).net

    def dopaminli(net):
        # "da" is the default modulator on every projection, so only the
        # learning ones are compared.
        return {p.name: (len(p.idx), p.plastic, p.lr) for p in net.projs
                if p.plastic and not p.name.endswith(":5ht")}

    assert dopaminli(kapali) == dopaminli(acik)
