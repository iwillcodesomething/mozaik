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
