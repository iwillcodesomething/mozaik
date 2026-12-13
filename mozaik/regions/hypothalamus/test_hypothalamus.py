import numpy as np

from mozaik.core import NeuromodulatorField
from mozaik.regions import Hypothalamus

F = NeuromodulatorField()


def _day(**kw):
    h = Hypothalamus(start_hour=0.0, **kw)
    return np.array([h.step({"elapsed": 3600.0}, F, 0.0)["cortisol"] for _ in range(24)])


def test_morning_peak():
    day = _day()
    assert 6 <= (np.argmax(day) + 1) % 24 <= 9
    assert day.max() > 3 * day.min()


def test_stress_raises_cortisol_with_delay():
    h = Hypothalamus(start_hour=13.0)
    base = h.cort
    tr = [h.step({"elapsed": 60.0, "stress": 1.0 if m < 15 else 0.0}, F, 0.0)["cortisol"]
          for m in range(120)]
    assert max(tr) > 1.5 * base and 15 < int(np.argmax(tr)) < 45


def test_dexamethasone_suppresses():
    out = []
    for dose in (0.0, 1.0):
        h = Hypothalamus(start_hour=23.0)
        h.step({"dexamethasone": dose}, F, 0.0)
        for _ in range(9):
            c = h.step({"elapsed": 3600.0}, F, 0.0)["cortisol"]
        out.append(c)
    assert out[1] < 0.5 * out[0]


def test_hippocampal_brake_damps_stress_only():
    a, b = Hypothalamus(start_hour=13.0), Hypothalamus(start_hour=13.0)
    for _ in range(30):
        ca = a.step({"elapsed": 60.0, "stress": 1.0}, F, 0.0)["cortisol"]
        cb = b.step({"elapsed": 60.0, "stress": 1.0, "inhibition": 0.5}, F, 0.0)["cortisol"]
    assert cb < ca
    q, r = Hypothalamus(start_hour=13.0), Hypothalamus(start_hour=13.0)
    for _ in range(30):
        cq = q.step({"elapsed": 60.0}, F, 0.0)["cortisol"]
        cr = r.step({"elapsed": 60.0, "inhibition": 0.5}, F, 0.0)["cortisol"]
    assert abs(cq - cr) < 1e-9
