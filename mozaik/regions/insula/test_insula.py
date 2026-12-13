from mozaik.core import NeuromodulatorField
from mozaik.regions import Insula


def test_forwards_shock_and_loss():
    ins, f = Insula(), NeuromodulatorField()
    out = ins.step({"nociception": 0.7, "prospect": [20.0, 10.0]}, f, 0.1)
    assert out["aversive"] == 0.7 and out["loss"] == 5.0
    assert Insula(lesion=True).step({"nociception": 1.0}, f, 0.1)["aversive"] == 0.0
