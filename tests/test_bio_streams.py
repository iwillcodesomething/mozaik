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
