"""Quick checks of the biological (spiking) layer.

These are sanity checks of the machinery, not findings: the findings are
measured by mozaik.bio.bulgular and reported in docs/BIYOLOJIK.md.
"""
import numpy as np

from mozaik.bio.engine import Network
from mozaik.bio.skeleton import build_skeleton


def _rates(sk, ms):
    cnt = {k: 0 for k in sk.net.pops}
    for _ in range(ms):
        sk.step()
        for k, p in sk.net.pops.items():
            cnt[k] += int(p.spikes.sum())
    return {k: cnt[k] / sk.net.pops[k].n / (ms / 1000) for k in cnt}


def test_single_neuron_fires_with_drive():
    net = Network(seed=0)
    from mozaik.bio.engine import Population
    p = net.add(Population("x", 10, "RS", bias=10.0, noise=0.0))
    net.finalize()
    n = 0
    for _ in range(1000):
        net.step()
        n += int(p.spikes.sum())
    assert 10 < n / 10 < 60           # regular spiking at 10 pA drive (~20 Hz)


def test_skeleton_resting_rates_are_biological():
    sk = build_skeleton(seed=3)
    sk.net.plasticity = False
    _rates(sk, 300)
    r = _rates(sk, 1000)
    assert 2 < r["VTA_DA"] < 8          # tonic dopamine 2–8 Hz
    assert 30 < r["GPi_0"] < 120        # pallidum fires fast
    assert r["STR_D1_0"] < 5            # striatum is quiet
    assert max(r.values()) < 150        # nothing runs away


def test_reward_gives_dopamine_burst():
    sk = build_skeleton(seed=4)
    sk.net.plasticity = False
    base = _rates(sk, 500)["VTA_DA"]
    n = 0
    for _ in range(100):
        sk.reward(1.0)
        sk.step()
        n += int(sk.pop("VTA_DA").spikes.sum())
    burst = n / sk.pop("VTA_DA").n / 0.1
    assert burst > base + 8
