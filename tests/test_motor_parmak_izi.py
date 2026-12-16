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

# Re-taken when the extinction circuit became part of the brain and the
# fear ceiling rose (KARARLAR #118): 12.690 neurons, 1.363.931 synapses.
# scale 3, seed 0, 2 conditioning pairs then 1000 ms of free running
SW_SHA = "1f6a39661a95e240c41dd0bcd906fea4"
SW_SUM = 29914.89367134918
V_SHA = "3883b3dd814e2d9f3e65366a1a6b2373"
ELIG_SHA = "59e2394bdb49349916ce77242b7fbdac"

# scale 3, seed 1, 8 bandit trials then 500 ms of free running. This one
# covers the striatal links, whose weights are pulled back toward their
# starting value, a path the fear protocol leaves alone.
BANDIT_SW_SHA = "9fd6f3bd051e568051e25b3583198ae8"
BANDIT_SW_SUM = 29539.735753785644
BANDIT_V_SHA = "59fff207c3359e711634c0a74928e87d"
BANDIT_ELIG_SHA = "8f2cf6420658c8e179c9ae1dc002b21f"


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
