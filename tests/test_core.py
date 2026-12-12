import numpy as np
import pytest

from mozaik.circuits import build_v1, v1_connectome
from mozaik.core import (Brain, Connectome, NeuromodulatorField, Pathway,
                         Region, Port)


def test_field_phasic_release_clears_to_tonic():
    f = NeuromodulatorField()
    f.release("dopamine", 0.5)
    f.update(0.1)
    assert f.phasic("dopamine") == pytest.approx(0.5)
    for _ in range(50):
        f.update(0.1)
    assert abs(f.phasic("dopamine")) < 1e-6


def test_tonic_offset_changes_baseline():
    f = NeuromodulatorField()
    f.tonic_offset["dopamine"] = -0.4
    f.reset()
    assert f.level["dopamine"] == pytest.approx(0.6)


def test_brain_rejects_unknown_port():
    class Dummy(Region):
        pass
    d = Dummy(name="d", inputs=(Port("a"),), outputs=(Port("b"),))
    bad = Connectome().add(Pathway("d.b", "d.nope", "glutamate"))
    with pytest.raises(ValueError):
        Brain([d], bad)


def test_v1_wiring_is_valid_and_documented():
    b = build_v1()
    assert set(b.regions) == {"sensory", "pfc", "striatum", "vta"}
    for p in v1_connectome().pathways:
        assert p.reference, p
    assert "nükleus akumbens" in v1_connectome().as_markdown()


def test_adding_a_region_needs_only_the_common_interface():
    class Echo(Region):
        def step(self, inputs, field, dt):
            return {"out": inputs.get("inp", 0.0) * 2}
    e = Echo(name="echo", inputs=(Port("inp"),), outputs=(Port("out"),))
    c = Connectome().add(Pathway("world.x", "echo.inp", "glutamate"))
    b = Brain([e], c)
    assert b.step({"x": 3.0})["echo"]["out"] == 6.0


def test_v2_wiring_adds_arousal_nuclei_on_top_of_v1():
    from mozaik.circuits import build_latest, v2_connectome
    b = build_latest()
    assert {"lc", "bf", "raphe"} <= set(b.regions)
    v1 = {(p.source, p.target) for p in v1_connectome().pathways}
    v2 = {(p.source, p.target) for p in v2_connectome().pathways}
    assert v1 <= v2
    for p in v2_connectome().pathways:
        assert p.reference, p


def test_neuromodulator_drive_is_cleared_by_full_reset():
    from mozaik.circuits import build_latest
    b = build_latest()
    b.step({"stress": 1.0})
    assert b.field.drive["noradrenaline"] == 1.0
    b.reset_learning()
    assert b.field.drive["noradrenaline"] == 0.0
