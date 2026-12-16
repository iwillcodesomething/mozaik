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

# Re-taken when the human atlas table was allowed to set the relative
# strengths of the cortical pairs it can speak for (KARARLAR #124). Before
# that it was re-taken for the published resting rates (KARARLAR #121) and the
# tone -> IL tagging fix (KARARLAR #122). The network's size has not changed
# through any of these.
# scale 3, seed 0, 2 conditioning pairs then 1000 ms of free running
SW_SHA = "0c40d633dfae91b8737ff2ed8e53ea4a"
SW_SUM = 29550.000716253977
V_SHA = "f1c9d76c572e252f7bbf664acc6e24f4"
ELIG_SHA = "87d8942e723857c009e7d75962bb097d"

# scale 3, seed 1, 8 bandit trials then 500 ms of free running. This one
# covers the striatal links, whose weights are pulled back toward their
# starting value, a path the fear protocol leaves alone.
BANDIT_SW_SHA = "cea74b600fa4634b34a8dee7b69793f2"
BANDIT_SW_SUM = 29387.667420633145
BANDIT_V_SHA = "0a0e0ee3a9e59b280a650eaee544183a"
BANDIT_ELIG_SHA = "bfb0a47803227a8a91e21c8ba171dfa5"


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
