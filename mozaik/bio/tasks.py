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
ACT_EFF = 6.0       # efference-copy drive to the chosen channel's striatum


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
        # efference copy: pyramidal-tract neurons that fire during the
        # movement send collaterals to the striatum of the same channel
        # (Fee 2012; Reiner 2010), so the chosen channel's MSNs are active
        # when the outcome arrives
        sk.pop(f"STR_D1_{choice}").ext += ACT_EFF
        sk.pop(f"STR_D2_{choice}").ext += ACT_EFF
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


def secim(sk: Skeleton, secenekler, n_trials=100, stim=0, rng=None, zorunlu_her=10) -> BanditResult:
    """Choice between two options that differ in what they give: each option
    is a dict with ``miktar`` (reward size, 1 = the usual reward), ``p``
    (probability) and ``gecikme_ms`` (time between the action and the reward,
    with nothing on screen). Option a is action channel a, as in the bandit;
    the network learns the options only from what happens after its choices
    (decisions from experience). As in animal choice experiments (Cardinal
    2001; Mazur 1987), each block of ``zorunlu_her`` trials starts with one
    forced trial per option (only that option available, here: the action is
    carried out without a choice), so both options keep being sampled.
    Forced trials are marked with m1_counts = None. Synthetic consumer,
    KARARLAR #95."""
    rng = rng if rng is not None else np.random.default_rng(sk.net.rng.integers(1 << 31))
    res = BanditResult()
    for t in range(n_trials):
        for _ in range(ITI_MS):
            sk.step()
        da = []
        sk.start_cue(stim)
        k = t % zorunlu_her if zorunlu_her else N_ACT
        if k == 0:
            sira = rng.permutation(N_ACT)
        if k < N_ACT:
            c, counts = int(sira[k]), None
            for _ in range(DECIDE_MS):
                sk.stimulus(stim, 6.0)
                sk.step()
                da.append(sk.net.spikes[sk.pop("VTA_DA").sl].mean() * 1000)
        else:
            c, counts = choose(sk, stim, rng=rng, record_da=da)
        act(sk, stim, c, record_da=da)
        o = secenekler[c]
        for _ in range(int(o.get("gecikme_ms", 0))):
            sk.step()
            da.append(sk.net.spikes[sk.pop("VTA_DA").sl].mean() * 1000)
        r = bool(rng.random() < o.get("p", 1.0))
        outcome(sk, float(o.get("miktar", 1.0)) if r else 0.0, record_da=da)
        res.trials.append(TrialLog(c, r, counts, np.array(da)))
    return res


@dataclass
class PavlovResult:
    da_cue: List[float] = field(default_factory=list)      # DA rate 30-130 ms after cue, Hz
    da_reward: List[float] = field(default_factory=list)   # DA rate 30-130 ms after reward time, Hz
    da_base: List[float] = field(default_factory=list)     # DA rate in 300 ms before cue, Hz
    traces: List[np.ndarray] = field(default_factory=list)


def pavlov_trial(sk: Skeleton, stim=1, delay_ms=600, reward=1.0, cue_ms=200,
                 strength=6.0, after_ms=800, iti_ms=600, shock=0.0):
    """One classical conditioning trial: a cue (sensory stimulus plus the
    hippocampal time-cell sequence it starts), then reward (or a shock) at a
    fixed delay. Returns the dopamine population rate per ms from 300 ms
    before the cue to ``after_ms`` after the outcome time."""
    da = []
    dsl = sk.pop("VTA_DA").sl
    for t in range(iti_ms):
        sk.step()
        if t >= iti_ms - 300:
            da.append(sk.net.spikes[dsl].mean() * 1000)
    sk.start_cue(stim)
    for t in range(delay_ms + after_ms):
        if t < cue_ms:
            sk.stimulus(stim, strength)
        if delay_ms <= t < delay_ms + OUTCOME_MS:
            if reward:
                sk.reward(reward)
            if shock:
                sk.shock(shock)
        sk.step()
        da.append(sk.net.spikes[dsl].mean() * 1000)
    return np.array(da)


def pavlov(sk: Skeleton, n_trials=60, stim=1, delay_ms=600, reward=1.0, **kw) -> PavlovResult:
    res = PavlovResult()
    for _ in range(n_trials):
        tr = pavlov_trial(sk, stim, delay_ms, reward, **kw)
        res.traces.append(tr)
        res.da_base.append(tr[:300].mean())
        # phasic responses last ~100 ms (Schultz 1998); a wider window averages
        # the burst together with the pause that follows it
        res.da_cue.append(tr[300 + 30:300 + 130].mean())
        res.da_reward.append(tr[300 + delay_ms + 30:300 + delay_ms + 130].mean())
    return res


def fear_trial(sk: Skeleton, stim=2, cs_ms=1000, shock=0.0, shock_ms=100, iti_ms=1500,
               strength=6.0):
    """Tone (stimulus) for ``cs_ms``; if ``shock``, a foot shock in its last
    ``shock_ms``. Returns mean central amygdala rate (freezing readout) during
    the tone before any shock, and the full CeA trace."""
    for _ in range(iti_ms):
        sk.step()
    cea = []
    for t in range(cs_ms):
        sk.stimulus(stim, strength)
        if shock and t >= cs_ms - shock_ms:
            sk.shock(shock)
        sk.step()
        cea.append(sk.pop("CeA").spikes.mean() * 1000)
    cea = np.array(cea)
    return float(cea[: cs_ms - shock_ms].mean()), cea


GO_MAX_MS = 1000     # response window of a stop-task trial
RESP_THETA = 10.0    # response = this many spikes per M1 neuron accumulated in one channel (tuned)
MOTOR_DELAY_MS = 100  # motor cortex commitment -> button press: corticospinal conduction (~20 ms)
                      # plus EMG-to-keypress delay (~80 ms); fixed from physiology, not tuned
                      # (Raud & Huster 2017; Coxon 2006). It cannot be stopped.


def stop_trial(sk: Skeleton, ssd=None, stim=0, strength=6.0, theta=None, iti_ms=700):
    """One trial of the stop-signal task (Logan & Cowan 1984). A go stimulus
    starts the trial; on stop trials the stop signal (right IFG) comes on
    ``ssd`` ms later and stays on until the end of the window. The response
    is the first time the accumulated spikes per neuron of one motor channel
    reach ``theta``, plus the fixed motor delay to the button press. Returns the response time in ms, or None (stopped)."""
    theta = RESP_THETA if theta is None else theta
    for _ in range(iti_ms):
        sk.step()
    sk.start_cue(stim)
    acc = np.zeros(N_ACT)
    sizes = np.array([sk.pop(f"M1_{a}").n for a in range(N_ACT)], float)
    for t in range(GO_MAX_MS):
        sk.stimulus(stim, strength)
        if ssd is not None and t >= ssd:
            sk.stop_signal()
        sk.step()
        acc += np.array([sk.pop(f"M1_{a}").spikes.sum() for a in range(N_ACT)]) / sizes
        if acc.max() >= theta:
            return t + 1 + MOTOR_DELAY_MS
    return None
