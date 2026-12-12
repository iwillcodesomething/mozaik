from mozaik.core import NeuromodulatorField
from mozaik.regions import LocusCoeruleus


def _feed(lc, f, rewards):
    for r in rewards:
        lc.step({"surprise": 0.0, "feedback": r}, f, 0.1)
        f.update(0.1)


def test_tonic_noradrenaline_rises_when_reward_rate_falls():
    lc, f = LocusCoeruleus(), NeuromodulatorField()
    _feed(lc, f, [1.0] * 100)
    calm = f.tonic("noradrenaline")
    _feed(lc, f, [0.0] * 5)
    assert f.tonic("noradrenaline") > calm + 0.3


def test_clamped_lc_ignores_outcomes():
    lc, f = LocusCoeruleus(adaptive=False), NeuromodulatorField()
    _feed(lc, f, [1.0] * 100 + [0.0] * 5)
    assert f.tonic("noradrenaline") == 1.0


def test_stress_raises_tonic_noradrenaline():
    lc, f = LocusCoeruleus(), NeuromodulatorField()
    lc.step({"stress": 1.0}, f, 0.1)
    assert f.tonic("noradrenaline") == 2.0


def test_phasic_burst_follows_unsigned_surprise():
    lc, f = LocusCoeruleus(), NeuromodulatorField()
    small = lc.step({"surprise": 0.1, "feedback": 1.0}, f, 0.1)["rate"]
    big = lc.step({"surprise": -0.9, "feedback": 1.0}, f, 0.1)["rate"]
    assert big > small
