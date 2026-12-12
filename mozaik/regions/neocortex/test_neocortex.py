import numpy as np

from mozaik.regions import Neocortex
from mozaik.tasks.memory import make_pairs


def test_learns_slowly_from_replay():
    nc = Neocortex()
    P = make_pairs(np.random.default_rng(1), 5)
    cue = P.copy()
    cue[:, 400:] = 0
    nc.step({"replay": P}, None, 0.1)
    one = nc.step({"cue": cue}, None, 0.1)["recalled"]
    for _ in range(9):
        nc.step({"replay": P}, None, 0.1)
    ten = nc.step({"cue": cue}, None, 0.1)["recalled"]
    ov = lambda r: ((r[:, 400:] * P[:, 400:]).sum(1) / nc.mem_k).mean()
    assert ov(ten) >= ov(one) and ov(ten) > 0.9
