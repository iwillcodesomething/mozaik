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
           "V1-10", "V1-13", "V4-01a", "V4-01b", "V1-20", "V1-21", "V1-22", "V1-23"}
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


def _shared_noise_counts(corr, ms=300):
    old = S.NOISE_CORR
    S.NOISE_CORR = corr
    try:
        sk = S.build_skeleton(seed=4)
    finally:
        S.NOISE_CORR = old
    net = sk.net
    tot = np.zeros(net.N)
    for _ in range(ms):
        net.step()
        tot += net.spikes
    return tot, net


def test_shared_noise_off_changes_nothing_and_keeps_variance():
    """KARARLAR #93: shared noise comes from its own stream, so with it off
    the network runs exactly as before; with it on, each neuron's noise keeps
    unit variance and a share ``c`` of it is common to its population."""
    a, _ = _shared_noise_counts(0.0)
    b, _ = _shared_noise_counts(0.0)
    assert (a == b).all()
    _, net = _shared_noise_counts(0.3, ms=1)
    sl = net.pops["PFC"].sl
    x = net._noise_buf[:, sl]
    assert abs(x.var() - 1.0) < 0.05
    r = np.corrcoef(x[:, :50].T)[np.triu_indices(50, 1)].mean()
    assert abs(r - 0.3) < 0.06
