"""Resting firing rates are themselves a finding, not a free parameter.

A nucleus that rests at a tenth of its published rate cannot carry a signal:
a locus coeruleus at 0.3 Hz hears nothing when a reward fails to arrive, so
every finding that needs arousal fails for a reason that has nothing to do
with the circuit under test. The rates are set in mozaik/bio/rates.json and
rates_s3.json; this test holds them to the published values.

The measurement runs with learning ON, because that is the brain the tasks
use. A rate that only holds with learning switched off is not a resting rate
(KARARLAR #122): the tone -> IL synapses used to be tagged by background
cortical firing, and the resting dopamine signal then drove them to their
ceiling until the infralimbic cortex silenced the amygdala, which took the
locus coeruleus and the central amygdala down with it.

Sources: locus coeruleus ~2 Hz (Aston-Jones & Bloom 1981), basolateral
amygdala ~2 Hz and central amygdala ~3 Hz (Gaudreau & Pare 1996), PVN ~3 Hz
(Saphier & Feldman 1985).
"""
import numpy as np
import pytest

from mozaik.bio import skeleton as S

TARGETS = {"LC": 2.0, "BLA": 2.0, "CeA": 3.0, "PVN": 3.0}
MARGIN = 1.5        # a 40-neuron nucleus wanders; this covers the wander
WARM_MS = 500
MEASURE_MS = 6000


def _resting(seed, scale):
    """Mean rate of each watched population in a brain that is doing nothing,
    with learning on, as in every task."""
    sk = S.build_skeleton(seed=seed, scale=scale)
    net = sk.net
    for _ in range(WARM_MS):
        net.step()
    cnt = np.zeros(net.N)
    for _ in range(MEASURE_MS):
        net.step()
        cnt += net.spikes
    return {k: float(cnt[net.pops[k].sl].mean()) * 1000.0 / MEASURE_MS for k in TARGETS}


@pytest.mark.parametrize("seed", [0, 2])
def test_arousal_populations_rest_on_their_published_rate(seed):
    rates = _resting(seed, 1.0)
    for name, target in TARGETS.items():
        assert target / MARGIN <= rates[name] <= target * MARGIN, (
            f"{name} {rates[name]:.2f} Hz, hedef {target} Hz (tohum {seed})")


def test_the_default_brain_keeps_those_rates_while_it_learns():
    """Scale 3 is the brain the findings are measured on, so it is the one
    that has to hold its resting rates once learning runs."""
    rates = _resting(0, 3.0)
    for name, target in TARGETS.items():
        assert target / MARGIN <= rates[name] <= target * MARGIN, (
            f"{name} {rates[name]:.2f} Hz, hedef {target} Hz (3 ölçeği)")
