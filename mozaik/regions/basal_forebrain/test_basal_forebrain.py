from mozaik.core import NeuromodulatorField
from mozaik.regions import BasalForebrain


def test_attentional_demand_raises_acetylcholine():
    bf, f = BasalForebrain(), NeuromodulatorField()
    bf.step({"demand": 0.0}, f, 0.1)
    rest = f.tonic("acetylcholine")
    bf.step({"demand": 1.0}, f, 0.1)
    assert f.tonic("acetylcholine") > rest


def test_lesion_weakens_cholinergic_response():
    a, b = BasalForebrain(), BasalForebrain(demand_gain=0.15)
    fa, fb = NeuromodulatorField(), NeuromodulatorField()
    a.step({"demand": 1.0}, fa, 0.1)
    b.step({"demand": 1.0}, fb, 0.1)
    assert fb.tonic("acetylcholine") < fa.tonic("acetylcholine")
