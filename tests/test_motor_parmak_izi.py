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

# scale 3, seed 0, 2 conditioning pairs then 1000 ms of free running
SW_SHA = "780e1fbe29b328c24999c2c537d59d96"
SW_SUM = 28682.467015696297
V_SHA = "809d9abcd77e359c6272380c2684a0c1"
ELIG_SHA = "529a885d797e8a74a373c3ef58b01f83"

# scale 3, seed 1, 8 bandit trials then 500 ms of free running. This one
# covers the striatal links, whose weights are pulled back toward their
# starting value, a path the fear protocol leaves alone.
BANDIT_SW_SHA = "e37a2e6e9260804e825d241e1a70db84"
BANDIT_SW_SUM = 28455.232256471216
BANDIT_V_SHA = "1f650f84d1cd7fb667f6cc0d4a8e3e99"
BANDIT_ELIG_SHA = "4c9a7038079191e89c1021bf7bf8ed11"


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
