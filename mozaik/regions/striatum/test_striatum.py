import numpy as np

from mozaik.core import NeuromodulatorField
from mozaik.regions import Striatum


def _delta(field, s, delta):
    field.release("dopamine", s.release_gain * delta)
    field.update(0.1)


def test_critic_learns_from_dopamine():
    s, f = Striatum(n_features=3), NeuromodulatorField()
    x = np.array([1.0, 0, 0])
    for _ in range(50):
        s.reset()
        s.step({"features": x}, f, 0.1)
        f.update(0.1)
        s.learn(f, 0.1)
        s.step({"features": np.zeros(3)}, f, 0.1)
        _delta(f, s, 1.0 - s.w @ x)  # reward 1 after x
        s.learn(f, 0.1)
    assert s.w[0] > 0.9


def test_positive_dopamine_strengthens_go_negative_strengthens_nogo():
    s, f = Striatum(n_features=1), NeuromodulatorField()
    s.step({"features": np.zeros(1), "options": 2, "state_id": 0}, f, 0.1)
    f.update(0.1)
    s.learn(f, 0.1)
    a = s._elig[1]
    _delta(f, s, 1.0)
    s.learn(f, 0.1)
    assert s.G[0][a] > 1.0 and s.N[0][a] < 1.0


def test_high_tonic_dopamine_biases_toward_go_learning():
    def run(offset):
        s, f = Striatum(n_features=1), NeuromodulatorField()
        f.tonic_offset["dopamine"] = offset
        f.reset()
        s.step({"features": np.zeros(1), "options": 1, "state_id": 0}, f, 0.1)
        f.update(0.1)
        s.learn(f, 0.1)
        _delta(f, s, 1.0)
        s.learn(f, 0.1)
        return s.G[0][0]
    assert run(0.5) > run(0.0) > run(-0.5)


def test_limbic_value_falls_with_delay():
    s, f = Striatum(n_features=1), NeuromodulatorField()
    out = s.step({"features": np.zeros(1),
                  "offers": [[100, 0], [100, 30], [100, 365]]}, f, 0.1)
    v = out["limbic_values"]
    assert v[0] > v[1] > v[2]


def test_habit_weight_grows_with_training():
    s = Striatum(n_features=1)
    s.visits[0] = 10
    w_brief = s.habit_weight(0)
    s.visits[0] = 500
    assert s.habit_weight(0) > w_brief


def test_go_process_responds_and_stop_cancels_it():
    def trial(stop):
        s, f = Striatum(n_features=1), NeuromodulatorField()
        for _ in range(1500):
            out = s.step({"features": np.zeros(1), "go_cue": 1.0,
                          "stop": stop}, f, 0.001)
            if out["response"]:
                return True
        return False
    assert trial(0.0) and not trial(1.0)


def test_noradrenaline_lowers_choice_gain():
    from mozaik.core import NeuromodulatorField
    s = Striatum(n_features=4)
    f0, f1 = NeuromodulatorField(), NeuromodulatorField()
    f1.tonic_offset["noradrenaline"] = 0.5
    f1.reset()
    assert s.choice_gain(f1) < s.choice_gain(f0) == s.beta
