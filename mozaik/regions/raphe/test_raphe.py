from mozaik.core import NeuromodulatorField
from mozaik.regions import Raphe


def test_stimulation_raises_serotonin_and_stops_when_off():
    r, f = Raphe(), NeuromodulatorField()
    r.step({"stim": 1.0}, f, 0.1)
    assert f.tonic("serotonin") == 2.0
    r.step({}, f, 0.1)
    assert f.tonic("serotonin") == 1.0
