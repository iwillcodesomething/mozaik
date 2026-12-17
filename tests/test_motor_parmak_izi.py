"""The engine's fingerprint: the same seed must give the same bits.

Making the engine faster is only allowed if it changes no result (KARARLAR
#117). This test pins the state of the brain after a fixed protocol, so any
change that moves a weight, a membrane voltage or an eligibility trace by even
one bit turns the job red. The numbers were taken with the CPU features that
the workflow pins (KARARLAR #90), so the test runs only in that environment.
"""
import hashlib
import os

import numpy as np
import pytest

from mozaik.bio import bulgular as B, tasks as T

PINNED = "X86_V4,AVX512_ICL,AVX512_SPR"

# The protocols are short on purpose: two minutes of the test suite is worth
# more than a longer run, and a single changed bit shows up just as surely
# after two conditioning pairs as after twenty.

# Re-taken when the four arousal populations were put on their published
# resting rates (KARARLAR #121) and the tone -> IL synapses stopped being
# tagged by background cortical firing (KARARLAR #122); the network's size
# did not change. Re-taken again when the conscience signal's serotonin route
# was turned on by default (KARARLAR #128): that adds 89,640 synapses
# (1,363,931 -> 1,453,571), so every hash here moves by design.
# scale 3, seed 0, 2 conditioning pairs then 1000 ms of free running
SW_SHA = "08e0a3dff6922509503a1549e07b48d4"
SW_SUM = 30060.395171981894
V_SHA = "cf2887c0d8766da02d88eb239c85f9d7"
ELIG_SHA = "a537444053036e04563bd68a1986649a"

# scale 3, seed 1, 8 bandit trials then 500 ms of free running. This one
# covers the striatal links, whose weights are pulled back toward their
# starting value, a path the fear protocol leaves alone.
BANDIT_SW_SHA = "64768a1ba8fbb65e79fd3ee1aca22e73"
BANDIT_SW_SUM = 29870.695448438637
BANDIT_V_SHA = "cc04427d632697810b554df9919ce429"
BANDIT_ELIG_SHA = "0147d753e10445b6f8220f6910c87cec"


@pytest.mark.skipif(os.environ.get("NPY_DISABLE_CPU_FEATURES") != PINNED,
                    reason=f"needs NPY_DISABLE_CPU_FEATURES={PINNED} (KARARLAR #90)")
def test_motor_parmak_izi():
    olcek = B.OLCEK
    B.OLCEK = 3.0
    try:
        sk = B._warm(B._build(seed=0))
        net = sk.net
        for _ in range(2):
            T.fear_trial(sk, stim=2, shock=10.0)
            T.fear_trial(sk, stim=3)
        net.run(1000)
        sw = np.ascontiguousarray(net.sw, dtype=np.float64)
        v = np.ascontiguousarray(np.concatenate([p.v for p in net.pops.values()]),
                                 dtype=np.float64)
        elig = np.ascontiguousarray(net.elig, dtype=np.float64)
    finally:
        B.OLCEK = olcek
    assert hashlib.sha256(sw.tobytes()).hexdigest()[:32] == SW_SHA
    assert float(sw.sum()) == SW_SUM
    assert hashlib.sha256(v.tobytes()).hexdigest()[:32] == V_SHA
    assert hashlib.sha256(elig.tobytes()).hexdigest()[:32] == ELIG_SHA


@pytest.mark.skipif(os.environ.get("NPY_DISABLE_CPU_FEATURES") != PINNED,
                    reason=f"needs NPY_DISABLE_CPU_FEATURES={PINNED} (KARARLAR #90)")
def test_motor_parmak_izi_bandit():
    olcek = B.OLCEK
    B.OLCEK = 3.0
    try:
        sk = B._warm(B._build(seed=1))
        net = sk.net
        T.bandit(sk, n_trials=8)
        net.run(500)
        sw = np.ascontiguousarray(net.sw, dtype=np.float64)
        v = np.ascontiguousarray(np.concatenate([p.v for p in net.pops.values()]),
                                 dtype=np.float64)
        elig = np.ascontiguousarray(net.elig, dtype=np.float64)
    finally:
        B.OLCEK = olcek
    assert hashlib.sha256(sw.tobytes()).hexdigest()[:32] == BANDIT_SW_SHA
    assert float(sw.sum()) == BANDIT_SW_SUM
    assert hashlib.sha256(v.tobytes()).hexdigest()[:32] == BANDIT_V_SHA
    assert hashlib.sha256(elig.tobytes()).hexdigest()[:32] == BANDIT_ELIG_SHA
