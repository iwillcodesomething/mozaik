"""Closed-loop tasks for the spiking skeleton. The network is never told
what to do: stimuli go into the sensory thalamus, the choice is read out
from motor cortex, and reward comes in through the lateral hypothalamus."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

import numpy as np

from . import skeleton as _S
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


@dataclass
class PavlovResult:
    da_cue: List[float] = field(default_factory=list)      # DA rate 30-130 ms after cue, Hz
    da_reward: List[float] = field(default_factory=list)   # DA rate 30-130 ms after reward time, Hz
    da_base: List[float] = field(default_factory=list)     # DA rate in 300 ms before cue, Hz
    traces: List[np.ndarray] = field(default_factory=list)
    lhb_traces: List[np.ndarray] = field(default_factory=list)   # lateral habenula rate per ms, same window


def pavlov_trial(sk: Skeleton, stim=1, delay_ms=600, reward=1.0, cue_ms=200,
                 strength=6.0, after_ms=800, iti_ms=600, shock=0.0, lhb=None):
    """One classical conditioning trial: a cue (sensory stimulus plus the
    hippocampal time-cell sequence it starts), then reward (or a shock) at a
    fixed delay. Returns the dopamine population rate per ms from 300 ms
    before the cue to ``after_ms`` after the outcome time."""
    da = []
    dsl = sk.pop("VTA_DA").sl
    hsl = sk.pop("LHb").sl if lhb is not None else None
    hb = []
    for t in range(iti_ms):
        sk.step()
        if t >= iti_ms - 300:
            da.append(sk.net.spikes[dsl].mean() * 1000)
            if hsl is not None:
                hb.append(sk.net.spikes[hsl].mean() * 1000)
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
        if hsl is not None:
            hb.append(sk.net.spikes[hsl].mean() * 1000)
    if lhb is not None:
        lhb.append(np.array(hb))
    return np.array(da)


def pavlov(sk: Skeleton, n_trials=60, stim=1, delay_ms=600, reward=1.0, **kw) -> PavlovResult:
    res = PavlovResult()
    for _ in range(n_trials):
        tr = pavlov_trial(sk, stim, delay_ms, reward, lhb=res.lhb_traces, **kw)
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
    if _S.EXT_VETO_ON:
        sk.start_cue(stim)   # the tone drives its hippocampal time-cell sequence
    # With a fear representation per cue, only that cue's share of the central
    # amygdala answers it, so the mean over the whole population reads a
    # quarter of the real response while the baseline stays where it was.
    # The freezing readout is then that cue's own share (KARARLAR #118).
    cells = (np.array_split(np.arange(sk.pop("CeA").n), _S.N_STIM)[stim]
             if _S.FEAR_PER_CUE else None)
    for t in range(cs_ms):
        sk.stimulus(stim, strength)
        if shock and t >= cs_ms - shock_ms:
            sk.shock(shock)
        sk.step()
        sp = sk.pop("CeA").spikes
        cea.append((sp if cells is None else sp[cells]).mean() * 1000)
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


FRUST_VIGOR_MS = 300   # window over which the vigour of a response is accumulated


def _go_with_vigour(sk: Skeleton, stim=0, strength=6.0, theta=None, iti_ms=700,
                    vigour_ms=FRUST_VIGOR_MS):
    """A go trial of the stop task that also reports how much motor cortex
    activity the first ``vigour_ms`` of the trial collected. Kept separate from
    ``stop_trial`` so the stop-signal findings are measured by the same code as
    before."""
    theta = RESP_THETA if theta is None else theta
    for _ in range(iti_ms):
        sk.step()
    sk.start_cue(stim)
    acc = np.zeros(N_ACT)
    sizes = np.array([sk.pop(f"M1_{a}").n for a in range(N_ACT)], float)
    vigour = 0.0
    for t in range(GO_MAX_MS):
        sk.stimulus(stim, strength)
        sk.step()
        acc += np.array([sk.pop(f"M1_{a}").spikes.sum() for a in range(N_ACT)]) / sizes
        if t < vigour_ms:
            vigour = float(acc.max())
        if acc.max() >= theta:
            return t + 1 + MOTOR_DELAY_MS, vigour
    return None, vigour


def frustration_task(sk: Skeleton, n_trials=60, p_reward=0.75, stim=0, reward=1.0, rng=None,
                     strength=6.0, theta=None):
    """Amsel 1958: a response made right after an expected reward fails to
    arrive is more vigorous than one made after a reward. Every trial is the
    same go trial, then an outcome window where the reward comes with
    probability ``p_reward``; nothing about the trial says which it will be, so
    only the previous outcome can change the response."""
    rng = np.random.default_rng(0) if rng is None else rng
    rts, vig, got = [], [], []
    for _ in range(n_trials):
        t, v = _go_with_vigour(sk, stim=stim, strength=strength, theta=theta)
        r = bool(rng.random() < p_reward)
        for _ in range(OUTCOME_MS):
            if r:
                sk.reward(reward)
            sk.step()
        for _ in range(AFTER_MS):
            sk.step()
        rts.append(np.nan if t is None else float(t))
        vig.append(v)
        got.append(r)
    rts, g = np.array(rts, float), np.array(got)
    after_r = [i for i in range(1, n_trials) if g[i - 1]]
    after_o = [i for i in range(1, n_trials) if not g[i - 1]]
    mean = lambda xs: float(np.nanmean(xs)) if len(xs) else float("nan")
    return {
        "rt_rew": mean(rts[after_r]), "rt_omit": mean(rts[after_o]),
        "vig_rew": mean([vig[i] for i in after_r]), "vig_omit": mean([vig[i] for i in after_o]),
        "n_omit": len(after_o), "n_no_resp": int(np.isnan(rts).sum()),
    }


EMP_REGIONS = ("S1", "AI", "ACC")

HARM_FACE_MS = 300   # how long the partner's pained face is shown after a choice


def harm_task(sk: Skeleton, n_trials=100, p_reward=0.8, stim=0, n_pair=20,
              pain=6.0, face_ms=HARM_FACE_MS, rng=None):
    """Harm aversion (Hernandez-Lallement 2020; Church 1959): two levers with
    the same reward probability, but lever 0 also shows a partner's pained
    face. First ``n_pair`` pairings of own pain with that face teach the brain
    what it means (a rat that has felt the shock itself avoids the harm lever;
    one that has not, does not). Returns the share of harm-lever choices early
    and late, and the lateral habenula's firing while the face is shown, on
    harm trials and on safe trials."""
    rng = rng if rng is not None else np.random.default_rng(sk.net.rng.integers(1 << 31))
    for _ in range(n_pair):
        empathy_trial(sk, pain=pain, face=0)
        empathy_trial(sk, face=1)
    ch, hb = [], []
    for _t in range(n_trials):
        for _ in range(ITI_MS):
            sk.step()
        sk.start_cue(stim)
        c, _counts = choose(sk, stim, rng=rng)
        act(sk, stim, c)
        r = rng.random() < p_reward
        lhb = 0.0
        for k in range(OUTCOME_MS + AFTER_MS):
            if r and k < OUTCOME_MS:
                sk.reward(1.0)
            if c == 0 and k < face_ms:
                sk.see_face(0)
            sk.step()
            if k < face_ms:
                lhb += sk.pop("LHb").spikes.mean() * 1000 / face_ms
        ch.append(c)
        hb.append(lhb)
    a, h = np.array(ch), np.array(hb)
    harm = a == 0
    return {"first20": float(np.mean(harm[:20])), "last20": float(np.mean(harm[-20:])),
            "all": float(np.mean(harm)),
            "lhb_harm": float(h[harm].mean()) if harm.any() else float("nan"),
            "lhb_safe": float(h[~harm].mean()) if (~harm).any() else float("nan")}



def empathy_trial(sk: Skeleton, pain=0.0, face=None, face_strength=6.0, iti_ms=1000, dur_ms=1000):
    """Empathy for pain (Singer et al. 2004): own pain (``pain`` drives the
    nociceptive thalamus) and/or a face (0 = showing pain, 1 = neutral) for
    ``dur_ms``. Returns {region: rate during the event minus the last 500 ms
    before it} for S1, anterior insula and anterior cingulate, in Hz."""
    base = dict.fromkeys(EMP_REGIONS, 0.0)
    resp = dict.fromkeys(EMP_REGIONS, 0.0)
    for t in range(iti_ms):
        sk.step()
        if t >= iti_ms - 500:
            for r in EMP_REGIONS:
                base[r] += sk.pop(r).spikes.mean() * 1000 / 500
    for _ in range(dur_ms):
        if pain:
            sk.pain(pain)
        if face is not None:
            sk.see_face(face, face_strength)
        sk.step()
        for r in EMP_REGIONS:
            resp[r] += sk.pop(r).spikes.mean() * 1000 / dur_ms
    return {r: float(resp[r] - base[r]) for r in EMP_REGIONS}
