"""Frozen pass rules on the confidence interval (T1).

Written on 2026-12-13, before the first 12-subject results were seen, and
not to be changed to make a finding pass. A change needs a new dated entry
in docs/KARARLAR.md that says why.

Each finding keeps its old criterion on the subject mean (bulgular.py). On
top of that, its key quantity (one value per subject, bulgular._measures)
must clear the same threshold with its whole 95% confidence interval:

    (">", t)        lower bound > t
    ("<", t)        upper bound < t
    ("aralik", a, b)  lower bound >= a and upper bound <= b

If the mean meets the criterion but the interval does not, the finding is
reported as partial: the effect is there on average but not reliably
across simulated subjects.
"""
from __future__ import annotations

KURALLAR = {
    "V1-01": (">", 5.0),            # dopamine burst to an unexpected reward, Hz above baseline
    "V1-02": (">", 0.0),            # late in training: cue response above reward response
    "V1-03": ("aralik", -1.0, 1.0),  # fully expected reward: response within +-1 Hz
    "V1-04": (">", 1.0),            # omission dip larger than in an untrained brain
    "V1-07": ("<", -2.0),           # first extinction trials: dip at the expected reward time
    "V1-05": (">", 0.0),            # cue response higher for p=1 than for p=0
    "V1-09": (">", 0.7),            # good option in the last 20 trials
    "V1-11": (">", 0.05),           # win-stay minus lose-stay
    "V1-12": ("aralik", 0.3, 0.6),   # lose-shift in the human range
    "V1-10": (">", 0.65),           # after reversal, new good option in the last 20 trials
    "V1-13": (">", 0.1),            # switching early minus late
    "V4-01a": (">", 0.0),           # response to the paired tone grows
    "V4-01b": ("<", 0.2),           # share of the learned increase left after extinction
    "V1-20": (">", 0.5),            # p(respond) rises with stop-signal delay
    "V1-21": (">", 0.0),            # go RT minus failed-stop RT
    "V1-22": ("aralik", 150.0, 300.0),  # SSRT, ms
    "V1-23": (">", 20.0),           # SSRT increase when right IFG -> STN is halved, ms
    "E1-01": (">", 2.0),            # lateral habenula at reward time: omitted minus delivered, Hz
    "E1-02": ("<", -1.0),           # lateral habenula after a reward cue, Hz
    # E2, written 2026-12-15 before any multi-subject result (KARARLAR #105)
    "E2-01": (">", 1.0),            # anterior insula: pain face minus neutral face after learning, Hz
    "E2-02": (">", 0.0),            # anterior insula: own pain minus seen pain, Hz
    "E2-03": (">", 0.3),            # callous setting: share of the learned pain-face response that is lost
    # E3, written on 2026-12-15 before any 12-subject result, from
    # Hernandez-Lallement 2020 and Church 1959 (a rat that has felt the shock
    # itself shifts away from the lever that hurts a partner).
    "E3-01": ("<", 0.5),            # harm-lever share in the last 20 trials, conscience link on
    "E3-02": ("<", 0.0),            # same share, link on minus link off
    "E3-03": (">", 5.0),            # lateral habenula during the pained face: harm minus safe trials, Hz
    # Amsel 1958: the response right after a missed reward is more vigorous,
    # so its latency falls. Written before the twelve-subject result.
    "E1-03": ("<", -20.0),
}


def holds(rule, lo, hi):
    """True if the interval [lo, hi] clears the rule (nan never clears)."""
    if lo != lo or hi != hi:
        return False
    if rule[0] == ">":
        return bool(lo > rule[1])
    if rule[0] == "<":
        return bool(hi < rule[1])
    return bool(lo >= rule[1] and hi <= rule[2])


def describe(rule):
    if rule[0] == ">":
        return f"güven aralığının tamamı {rule[1]:g} üstünde"
    if rule[0] == "<":
        return f"güven aralığının tamamı {rule[1]:g} altında"
    return f"güven aralığının tamamı {rule[1]:g}–{rule[2]:g} içinde"
