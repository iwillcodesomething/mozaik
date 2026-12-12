import numpy as np

from mozaik.core import NeuromodulatorField
from mozaik.regions import SensoryInput


def test_csc_steps_through_bins_while_cue_on():
    s = SensoryInput(n_cues=2, n_bins=3)
    f = NeuromodulatorField()
    seen = []
    for t in range(4):
        out = s.step({"cue": [1, 0]}, f, 0.1)
        seen.append(int(np.argmax(out["features"])) if out["features"].any()
                    else -1)
    assert seen == [0, 1, 2, -1]  # beyond n_bins: no feature


def test_cue_offset_resets_timer():
    s = SensoryInput(n_cues=1, n_bins=5)
    f = NeuromodulatorField()
    s.step({"cue": [1]}, f, 0.1)
    s.step({"cue": [1]}, f, 0.1)
    assert not s.step({"cue": [0]}, f, 0.1)["features"].any()
    assert s.step({"cue": [1]}, f, 0.1)["features"][0] == 1.0


def test_acetylcholine_raises_signal_gain():
    import numpy as np
    from mozaik.core import NeuromodulatorField
    s = SensoryInput()
    lo, hi = NeuromodulatorField(), NeuromodulatorField()
    lo.tonic_offset["acetylcholine"] = -0.5
    lo.reset()
    hi.tonic_offset["acetylcholine"] = 0.5
    hi.reset()
    s.reset(np.random.default_rng(0))
    e_lo = np.mean([s.step({"signal": 1.0}, lo, 0.025)["evidence"]
                    for _ in range(400)])
    e_hi = np.mean([s.step({"signal": 1.0}, hi, 0.025)["evidence"]
                    for _ in range(400)])
    assert e_hi > e_lo + 1.0
