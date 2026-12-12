import numpy as np
import pytest

from mozaik.core import NeuromodulatorField
from mozaik.regions import PrefrontalCortex


def test_action_outcome_model_tracks_contingency_and_devaluation():
    p, f = PrefrontalCortex(alpha_model=0.5), NeuromodulatorField()
    for _ in range(20):
        p.step({"state_id": 0, "options": 2,
                "outcome_values": {"food": 1.0}}, f, 0.1)
        p.step({"action": 0, "outcome": "food"}, f, 0.1)
    gv = p.step({"state_id": 0, "options": 2,
                 "outcome_values": {"food": 1.0}}, f, 0.1)["goal_values"]
    assert gv[0] == pytest.approx(1.0, abs=1e-3) and gv[1] == 0.0
    gv = p.step({"state_id": 0, "options": 2,
                 "outcome_values": {"food": 0.0}}, f, 0.1)["goal_values"]
    assert gv[0] == 0.0  # devaluation acts immediately


def test_patient_value_scales_with_control():
    f = NeuromodulatorField()
    offers = np.array([[100.0, 30.0]])
    strong = PrefrontalCortex(control=1.0).step({"offers": offers}, f, 1)
    weak = PrefrontalCortex(control=0.5).step({"offers": offers}, f, 1)
    assert weak["patient_values"][0] == pytest.approx(
        0.5 * strong["patient_values"][0])


def test_stop_unit_fires_after_delay_and_ramp():
    p, f = PrefrontalCortex(stop_delay=0.05, stop_ramp=10.0), NeuromodulatorField()
    t_fire = None
    for i in range(400):
        if p.step({"stop_cue": 1.0}, f, 0.001)["stop"] and t_fire is None:
            t_fire = i * 0.001
    assert t_fire == pytest.approx(0.15, abs=0.005)


def test_noradrenaline_inverted_u_on_control():
    from mozaik.core import NeuromodulatorField
    p = PrefrontalCortex()
    levels = {}
    for off in (-0.6, 0.0, 0.4, 1.5):
        f = NeuromodulatorField()
        f.tonic_offset["noradrenaline"] = off
        f.reset()
        levels[off] = p.ne_factor(f)
    assert levels[0.0] == pytest.approx(1.0)
    assert levels[0.4] > 1.0
    assert levels[-0.6] < 1.0 and levels[1.5] < 1.0


def test_serotonin_raises_belief_that_reward_will_come():
    from mozaik.core import NeuromodulatorField
    p = PrefrontalCortex()
    f0, f1 = NeuromodulatorField(), NeuromodulatorField()
    f1.tonic_offset["serotonin"] = 1.0
    f1.reset()
    assert p.wait_belief(8.0, 6.0, f1) > p.wait_belief(8.0, 6.0, f0)
    assert p.wait_belief(2.0, 6.0, f0) == pytest.approx(p.wait_prior, abs=1e-3)
