import numpy as np

from mozaik.core import NeuromodulatorField
from mozaik.regions import VentromedialPFC


def test_learns_from_negative_error_only_where_cue_was():
    v, f = VentromedialPFC(n_in=3), NeuromodulatorField()
    x = np.array([1.0, 0.0, 0.0])
    v.step({"features": x}, f, 0.1)
    v.step({"features": x}, f, 0.1)
    v.step({"features": x, "error": -1.0}, f, 0.1)
    assert v.w[0] > 0 and v.w[1] == 0
    out = v.step({"features": x}, f, 0.1)
    assert out["extinction"] > 0
    assert VentromedialPFC(lesion=True).step({"features": x}, f, 0.1)["extinction"] == 0.0
