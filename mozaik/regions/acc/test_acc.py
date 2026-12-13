import numpy as np

from mozaik.core import NeuromodulatorField
from mozaik.regions import AnteriorCingulate


def test_surprise_is_unsigned_and_conflict_raises_control():
    a, f = AnteriorCingulate(), NeuromodulatorField()
    assert a.step({"rpe": -0.4}, f, 0.1)["surprise"] == 0.4
    a.step({"responses": [0.8, 0.8]}, f, 0.1)
    a.reset()
    high = a.control
    b = AnteriorCingulate()
    b.step({"responses": [0.8, 0.0]}, f, 0.1)
    b.reset()
    assert high > b.control


def test_bonus_only_with_future_choices():
    a, f = AnteriorCingulate(), NeuromodulatorField()
    one = a.step({"counts": [1, 3], "horizon": 1}, f, 0.1)["bonus"]
    six = a.step({"counts": [1, 3], "horizon": 6}, f, 0.1)["bonus"]
    assert np.all(one == 0) and six[0] > six[1] > 0
