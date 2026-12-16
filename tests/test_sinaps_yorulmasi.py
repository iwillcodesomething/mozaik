"""Short-term synaptic depression: a synapse that passes a change in the
presynaptic rate but not its level (Abbott, Varela, Sen & Nelson 1997;
Tsodyks & Markram 1997).

The steady state of the resource variable follows 1 / (1 + u * f * tau), so
these numbers are the mechanism's own arithmetic, not a fitted constant.
"""
import numpy as np
import pytest

from mozaik.bio.engine import Network, Population


def _run(u, hz, ms=1500, tau=200.0):
    net = Network(seed=0)
    net.add(Population("pre", 1, "RS", bias=0.0, noise=0.0))
    net.add(Population("post", 1, "RS", bias=0.0, noise=0.0))
    net.connect("pre", "post", p=1.0, w=1.0, delay=1, dep_u=u, dep_tau=tau)
    net.finalize()
    sl = net.pops["pre"].sl
    step = int(round(1000.0 / hz))
    for t in range(ms):
        if t % step == 0:
            net.ext[sl] = 60.0
        net.step()
    return float(net.sres.min())


def test_a_synapse_without_depression_never_tires():
    assert _run(0.0, 20) == 1.0


@pytest.mark.parametrize("hz", [20, 50])
def test_the_steady_state_is_the_one_the_mechanism_predicts(hz):
    u, tau = 0.5, 0.2          # tau in seconds for the arithmetic below
    beklenen = 1.0 / (1.0 + u * hz * tau)
    assert _run(u, hz) == pytest.approx(beklenen, abs=0.03)


def test_a_faster_train_leaves_less_behind():
    assert _run(0.5, 50) < _run(0.5, 20) < 1.0


def test_the_default_brain_has_no_depressing_synapse():
    """Nothing in the brain uses this yet, so every delivery is untouched and
    the engine's own fast path stays as it was."""
    import mozaik.bio.bulgular as B
    sk = B._build(seed=0)
    assert not sk.net._has_dep
