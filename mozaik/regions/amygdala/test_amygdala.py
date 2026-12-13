import numpy as np

from mozaik.core import NeuromodulatorField
from mozaik.regions import Amygdala


def _trial(a, f, us, cue_steps=(2, 3, 4), us_step=5, n=8):
    a.reset()
    fear = []
    for t in range(n):
        x = np.zeros(a.n_features)
        if t in cue_steps:
            x[t] = 1.0
        out = a.step({"features": x, "us": us if t == us_step else 0.0}, f, 0.1)
        fear.append(out["fear"])
    return max(fear)


def test_pairing_builds_fear_and_omission_reduces_it():
    a, f = Amygdala(n_features=10, n_context=0), NeuromodulatorField()
    for _ in range(40):
        _trial(a, f, 1.0)
    acquired = _trial(a, f, 1.0)
    assert acquired > 0.5
    for _ in range(40):
        _trial(a, f, 0.0)
    assert _trial(a, f, 0.0) < 0.5 * acquired
    # fear weights are kept; the drop is the short-term part, which fades
    a.step({"elapsed": 48 * 3600.0}, f, 0.1)
    assert _trial(a, f, 0.0) > 0.8 * acquired


def test_lesion_and_propranolol():
    f = NeuromodulatorField()
    les = Amygdala(lesion=True, n_features=4, n_context=0)
    assert les.step({"threat": 1.0}, f, 0.1)["cea"] == 0.0
    a = Amygdala(n_features=4, n_context=0)
    full = a.step({"arousal": np.array([1.0, 0.0]), "loss": 5.0}, f, 0.1)
    assert full["memory_mod"][0] == 1.0 and full["aversive_values"][0] == -5.0
    p = Amygdala(n_features=4, n_context=0, beta_block=1.0)
    blocked = p.step({"arousal": np.array([1.0]), "loss": 5.0}, f, 0.1)
    assert blocked["memory_mod"][0] == 0.0 and blocked["aversive_values"][0] == 0.0
