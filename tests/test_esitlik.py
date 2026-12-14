"""Parity check helpers (KARARLAR #92)."""
import numpy as np

from mozaik.bio.canli.esitlik import PHASES, _families, compare


def _runs(rates, sizes, k=6, seed=0):
    rng = np.random.default_rng(seed)
    runs = []
    for _ in range(k):
        out = {}
        for name, ms, _w in PHASES:
            out[name] = {p: int(rng.poisson(rates[p] * sizes[p] * ms / 1000)) for p in sizes}
        runs.append(out)
    return runs


def test_action_channels_are_paired_and_sorted():
    sizes = {"M1_0": 50, "M1_1": 50, "PFC": 100}
    fam = dict(_families(sizes))
    assert fam["M1"] == ["M1_0", "M1_1"] and fam["PFC"] == ["PFC"]
    # Python's channel 0 wins, the phone's channel 1 wins: still equal
    py = _runs({"M1_0": 20.0, "M1_1": 2.0, "PFC": 5.0}, sizes)
    js = _runs({"M1_0": 2.0, "M1_1": 20.0, "PFC": 5.0}, sizes, seed=1)
    rows, summary = compare(py, js, sizes)
    assert all(r["tutuyor"] for r in rows)
    assert all(k == n == 3 for k, n in summary.values())


def test_real_difference_fails():
    sizes = {"PFC": 100}
    py = _runs({"PFC": 5.0}, sizes)
    js = _runs({"PFC": 10.0}, sizes, seed=1)
    rows, _ = compare(py, js, sizes)
    assert not any(r["tutuyor"] for r in rows)
