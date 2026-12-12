import pytest

from mozaik.core import NeuromodulatorField
from mozaik.regions import VTA


def test_rpe_is_temporal_difference():
    v, f = VTA(gamma=0.9), NeuromodulatorField()
    v.step({"value": 1.0}, f, 0.1)                      # delta = 0.9
    out = v.step({"value": 0.0, "reward": 1.0}, f, 0.1)  # 1 + 0 - 1
    assert out["rpe"] == pytest.approx(0.0)


def test_unexpected_reward_bursts_and_releases_dopamine():
    v, f = VTA(), NeuromodulatorField()
    out = v.step({"reward": 1.0}, f, 0.1)
    f.update(0.1)
    assert out["rate"] > v.baseline_hz
    assert VTA.decode(f, v.release_gain) == pytest.approx(1.0)


def test_negative_error_floors_firing_but_not_learning_signal():
    v, f = VTA(), NeuromodulatorField()
    v.step({"value": 2.0}, f, 0.1)
    f.update(0.1)
    out = v.step({"value": 0.0}, f, 0.1)  # delta = -2
    f.update(0.1)
    assert out["rate"] == 0.0
    assert VTA.decode(f, v.release_gain) == pytest.approx(-2.0)
