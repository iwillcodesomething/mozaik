"""Resting firing rates of the arousal populations.

A resting rate is itself a known finding, and every other finding is read
against it: a brain whose locus coeruleus rests at a seventh of the measured
rate answers nothing it should answer. These four populations were brought
onto their published rates (decision 121); this test keeps them there, so a
later change to the wiring cannot move them back without saying so.

Targets and sources are the ones in tools/tune_bio_rates.py: locus coeruleus
~2 Hz (Aston-Jones & Bloom 1981), basolateral amygdala ~2 Hz, central
amygdala ~3 Hz, paraventricular hypothalamus ~3 Hz.
"""
import numpy as np
import pytest

from mozaik.bio import skeleton as S

TARGETS = {"LC": 2.0, "BLA": 2.0, "CeA": 3.0, "PVN": 3.0}
MARGIN = 1.5          # how far from the target a rate may sit, as a factor
WARM_MS = 300
MEASURE_MS = 2000


def _resting(seed):
    """Resting rate (Hz) of every population, learning off."""
    sk = S.build_skeleton(seed=seed, scale=1.0)
    net = sk.net
    net.plasticity = False
    for _ in range(WARM_MS):
        net.step()
    cnt = np.zeros(net.N)
    for _ in range(MEASURE_MS):
        net.step()
        cnt += net.spikes
    return {n: float(cnt[p.sl].mean()) * 1000.0 / MEASURE_MS for n, p in net.pops.items()}


@pytest.mark.parametrize("seed", [0, 2])
def test_arousal_populations_rest_on_their_published_rate(seed):
    r = _resting(seed)
    off = []
    for name, target in TARGETS.items():
        measured = r[name]
        ratio = max(measured / target, target / max(measured, 1e-3))
        if ratio > MARGIN:
            off.append(f"{name}: {measured:.2f} Hz, target {target:.0f} Hz ({ratio:.1f}x)")
    assert not off, "resting rate off target -> " + "; ".join(off)
