"""Adding a part to the network must not change the rest (KARARLAR #81)."""
import numpy as np

from mozaik.bio import skeleton as S
from mozaik.bio.engine import Population


def _counts(extra: bool, ms=400):
    orig = S.Network
    class Net(orig):
        def finalize(self):
            if extra:
                self.add(Population("ZZ_extra", 20, "RS", 0.0, 2.0, region="test"))
            super().finalize()
    S.Network = Net
    try:
        sk = S.build_skeleton(seed=3)
    finally:
        S.Network = orig
    net = sk.net
    tot = np.zeros(net.N)
    for t in range(ms):
        sk.stimulus(0, 6.0)
        net.step()
        tot += net.spikes
    return {p.name: tot[p.sl].sum() for p in net.pops.values() if p.name != "ZZ_extra"}, net


def test_extra_population_changes_nothing_else():
    a, na = _counts(False)
    b, nb = _counts(True)
    assert nb.N == na.N + 20
    assert a == b


def test_ci95_matches_t_interval():
    from mozaik.bio.bulgular import ci95
    m, lo, hi = ci95([1.0, 2.0, 3.0, 4.0])
    assert m == 2.5
    # sd = 1.291, t(3) = 3.18 -> half width 2.05
    assert abs((hi - lo) / 2 - 3.18 * 1.2910 / 2) < 1e-3
    m1, lo1, hi1 = ci95([5.0])
    assert m1 == 5.0 and lo1 != lo1    # one subject: no interval (nan)


def test_interval_rules_cover_every_bio_finding():
    from mozaik.bio.olcutler import KURALLAR, holds
    ids = {"V1-01", "V1-02", "V1-03", "V1-04", "V1-07", "V1-05", "V1-09", "V1-11", "V1-12",
           "V1-10", "V1-13", "V4-01a", "V4-01b", "V1-20", "V1-21", "V1-22", "V1-23", "E1-01", "E1-02",
           "E2-01", "E2-02", "E2-03", "E3-01", "E3-02", "E3-03",
           "E1-03"}
    assert set(KURALLAR) == ids
    assert holds((">", 0.0), 0.1, 0.5) and not holds((">", 0.0), -0.1, 0.5)
    assert holds(("aralik", 150, 300), 160, 290) and not holds(("aralik", 150, 300), 140, 290)
    assert not holds(("<", 0.2), float("nan"), 0.1)


def test_big_network_size_and_input():
    """H1: scale 3 has at least 10,000 neurons and about a million synapses,
    and each neuron's summed input weight per projection stays as at scale 1."""
    from mozaik.bio import skeleton as S
    small, big = S.build_skeleton(seed=5), S.build_skeleton(seed=5, scale=3.0)
    assert big.net.N >= 10_000
    assert len(big.net.sw) >= 1_000_000
    for name in ("CTX_sens_0->PFC", "PFC->STR_D1_0", "VS->VP"):
        ps = {p.name: p for p in small.net.projs}.get(name)
        pb = {p.name: p for p in big.net.projs}.get(name)
        if ps is None or pb is None:
            continue
        per_post = lambda p: p.weights.sum() / p.post.n
        assert abs(per_post(pb) / per_post(ps) - 1.0) < 0.1


def test_empathy_circuit_changes_nothing_else():
    """KARARLAR #105: the pain / empathy regions have no output yet, so every
    older population fires exactly as without them."""
    def run(on):
        S.EMP_ON = on
        try:
            sk = S.build_skeleton(seed=3)
        finally:
            S.EMP_ON = True
        names = [n for n in sk.net.pops if not n.startswith(("TH_noc", "S1", "AI", "ACC", "STS_"))]
        tot = dict.fromkeys(names, 0)
        for t in range(400):
            sk.stimulus(0, 6.0)
            if t == 200:
                sk.reward(1.0)
            sk.step()
            for n in names:
                tot[n] += int(sk.pop(n).spikes.sum())
        return tot
    assert run(False) == run(True)


def test_own_pain_reaches_insula_and_s1():
    from mozaik.bio import tasks as T
    sk = S.build_skeleton(seed=3)
    sk.net.plasticity = False
    own = T.empathy_trial(sk, pain=6.0, iti_ms=600, dur_ms=500)
    face = T.empathy_trial(sk, face=0, iti_ms=600, dur_ms=500)
    assert own["S1"] > 5 and own["AI"] > 5 and own["ACC"] > 5
    assert face["S1"] < 1 and face["AI"] < own["AI"] / 2   # before any learning


def test_conscience_link_only_changes_the_habenula_input():
    """With the link off the brain is the one measured before E3; with it on,
    only the lateral habenula's own tonic input moves with it."""
    from mozaik.bio import skeleton as S
    homeo, S.CHAN_HOMEO = S.CHAN_HOMEO, 0      # that balancing moves the action channels
    try:
        a = S.build_skeleton(seed=1, scale=0.3, vicdan=0.0)
        b = S.build_skeleton(seed=1, scale=0.3, vicdan=0.06)
    finally:
        S.CHAN_HOMEO = homeo
    moved = [k for k in a.net.pops
             if abs(float(a.net.bias[a.net.pops[k].sl].mean())
                    - float(b.net.bias[b.net.pops[k].sl].mean())) > 1e-12]
    assert moved == ["LHb"], moved
    links = lambda net: sum(1 for pj in net.projs if pj.pre.name == "ACC" and pj.post.name == "LHb")
    assert links(a.net) == 0 and links(b.net) == 1
