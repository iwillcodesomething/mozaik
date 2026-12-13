"""Closed-loop tasks for the spiking skeleton. The network is never told
what to do: stimuli go into the sensory thalamus, the choice is read out
from motor cortex, and reward comes in through the lateral hypothalamus."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

import numpy as np

from .skeleton import N_ACT, Skeleton

DECIDE_MS = 300     # time from stimulus onset to choice
ACT_MS = 200        # motor command after the choice
OUTCOME_MS = 100    # reward input duration
AFTER_MS = 700      # time after the outcome (dopamine-gated learning finishes)
ITI_MS = 400        # quiet time before the next trial


@dataclass
class TrialLog:
    choice: int
    rewarded: bool
    m1_counts: np.ndarray
    da_trace: np.ndarray                 # population dopamine rate, Hz, per ms over the trial
    vs_rate: float = 0.0


@dataclass
class BanditResult:
    trials: List[TrialLog] = field(default_factory=list)

    @property
    def choices(self):
        return np.array([t.choice for t in self.trials])

    @property
    def rewards(self):
        return np.array([t.rewarded for t in self.trials])

    def win_stay_lose_shift(self):
        c, r = self.choices, self.rewards
        stay = c[1:] == c[:-1]
        win = r[:-1]
        ws = stay[win].mean() if win.any() else np.nan
        ls = (~stay[~win]).mean() if (~win).any() else np.nan
        return ws, ls


def choose(sk: Skeleton, stim: int, strength=6.0, rng=None, record_da=None):
    """Present a stimulus and read out the choice from motor cortex."""
    counts = np.zeros(N_ACT)
    for _ in range(DECIDE_MS):
        sk.stimulus(stim, strength)
        sk.step()
        counts += [sk.pop(f"M1_{a}").spikes.sum() for a in range(N_ACT)]
        if record_da is not None:
            record_da.append(sk.net.spikes[sk.pop("VTA_DA").sl].mean() * 1000)
    best = np.flatnonzero(counts == counts.max())
    rng = rng if rng is not None else sk.net.rng
    return int(rng.choice(best)), counts


def act(sk: Skeleton, stim: int, choice: int, strength=6.0, record_da=None):
    """Carry out the chosen action: the motor channel stays active (motor
    command and its efference copy to the striatum)."""
    for _ in range(ACT_MS):
        sk.stimulus(stim, strength)
        sk.pop(f"M1_{choice}").ext += 4.0
        sk.pop(f"TH_mot_{choice}").ext += 3.0
        sk.step()
        if record_da is not None:
            record_da.append(sk.net.spikes[sk.pop("VTA_DA").sl].mean() * 1000)


def outcome(sk: Skeleton, reward: float, record_da=None):
    for t in range(OUTCOME_MS + AFTER_MS):
        if reward and t < OUTCOME_MS:
            sk.reward(reward)
        sk.step()
        if record_da is not None:
            record_da.append(sk.net.spikes[sk.pop("VTA_DA").sl].mean() * 1000)


def bandit(sk: Skeleton, probs=(0.8, 0.2), n_trials=100, stim=0, rng=None,
           reversal_at=None) -> BanditResult:
    """Two-armed bandit (two slot machines): the same stimulus every trial,
    reward with the chosen machine's probability. ``reversal_at`` swaps the
    probabilities at that trial."""
    rng = rng if rng is not None else np.random.default_rng(sk.net.rng.integers(1 << 31))
    res = BanditResult()
    p = list(probs)
    for t in range(n_trials):
        if reversal_at is not None and t == reversal_at:
            p = p[::-1]
        for _ in range(ITI_MS):
            sk.step()
        da = []
        sk.start_cue(stim)
        c, counts = choose(sk, stim, rng=rng, record_da=da)
        act(sk, stim, c, record_da=da)
        r = bool(rng.random() < p[c])
        outcome(sk, 1.0 if r else 0.0, record_da=da)
        res.trials.append(TrialLog(c, r, counts, np.array(da)))
    return res
