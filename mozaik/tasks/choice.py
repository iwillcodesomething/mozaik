"""Instrumental choice tasks run as two-step trials:

    step 1: state cue + options  -> basal ganglia select an action
    step 2: outcome + reward     -> VTA computes the error, learning happens
"""
from __future__ import annotations

from typing import Callable, Dict, Optional, Tuple

import numpy as np


def choice_trial(brain, state: int, n_options: int, n_cues: int,
                 outcome_fn: Callable[[int], Tuple[float, str]],
                 outcome_values: Optional[Dict[str, float]] = None,
                 feedback: bool = True, extra: Optional[dict] = None):
    """Returns (action, reward, choice_probs). ``extra`` is added to the
    world input of both steps (e.g. a stress level)."""
    brain.reset()
    cue = np.zeros(n_cues)
    cue[state] = 1.0
    w1 = {"cue": cue, "state": state, "options": n_options}
    if outcome_values is not None:
        w1["outcome_values"] = outcome_values
    if extra:
        w1.update(extra)
    out = brain.step(w1)
    a = out["striatum"]["choice"]
    probs = out["striatum"]["choice_probs"]
    reward, outcome = outcome_fn(a)
    if feedback:
        w2 = {"cue": np.zeros(n_cues), "reward": reward, "outcome": outcome}
        if extra:
            w2.update(extra)
        brain.step(w2)
    return a, reward, probs


def bandit(brain, rng, n_trials=200, p=(0.7, 0.3), reversal_at=100,
           n_cues=4):
    """Two-armed bandit with one reversal of the reward probabilities."""
    choices = np.zeros(n_trials, dtype=int)
    rewards = np.zeros(n_trials)
    for t in range(n_trials):
        probs = p if t < reversal_at else p[::-1]
        a, r, _ = choice_trial(
            brain, 0, 2, n_cues,
            lambda a: (1.0 if rng.random() < probs[a] else 0.0, ""))
        choices[t], rewards[t] = a, r
    return choices, rewards


# Probabilistic selection task (Frank, Seeberger & O'Reilly 2004)
PST_PAIRS = {0: (0.8, 0.2), 1: (0.7, 0.3), 2: (0.6, 0.4)}  # AB, CD, EF


def probabilistic_selection(brain, rng, n_train=360, n_cues=4):
    """Train on AB/CD/EF. Each pair is a state; option 0 is the first
    stimulus. Returns the learned actor so novel pairs can be tested."""
    for t in range(n_train):
        pair = int(rng.integers(3))
        pa = PST_PAIRS[pair]
        choice_trial(brain, pair, 2, n_cues,
                     lambda a: (1.0 if rng.random() < pa[a] else 0.0, ""))


def pst_test(brain, rng, n_reps=20):
    """Novel pairings with no feedback, decided by the learned stimulus
    values (Go - NoGo) of the dorsal striatum."""
    stri = brain.regions["striatum"]
    rho = stri._rho(brain.field)
    # stimulus -> (state, option)
    loc = {"A": (0, 0), "B": (0, 1), "C": (1, 0), "D": (1, 1),
           "E": (2, 0), "F": (2, 1)}

    def val(stim):
        s, o = loc[stim]
        return stri.model_free_values(s, 2, rho)[o]

    def p_choose(x, y):
        v = np.array([val(x), val(y)])
        z = stri.beta * (v - v.max())
        e = np.exp(z)
        return (e / e.sum())[0]

    choose_a = np.mean([rng.random() < p_choose("A", y)
                        for y in "CDEF" for _ in range(n_reps)])
    avoid_b = np.mean([rng.random() > p_choose("B", y)
                       for y in "CDEF" for _ in range(n_reps)])
    return choose_a, avoid_b


def devaluation(brain, rng, n_train: int, n_test=10, n_cues=4,
                p_outcome=0.5, leisure=0.2, stress_test: float = 0.0):
    """Outcome devaluation after brief vs extended training
    (Adams 1982; Tricomi, Balleine & O'Doherty 2009).

    Two cued blocks: in state 2 pressing earns chips, in state 3 pressing
    earns chocolate (each with probability p_outcome). Not pressing gives
    a small 'leisure' outcome. After training, chips are devalued (eaten
    to satiety) and pressing is tested in extinction (no food delivered).

    Returns (press rate devalued, press rate still-valued) in the test.
    ``n_train`` counts trials per state. ``stress_test`` is the stress
    level during the test (stress after training; Schwabe & Wolf 2010).
    """
    states = {2: "cips", 3: "cikolata"}
    values = {"cips": 1.0, "cikolata": 1.0, "dinlenme": leisure}

    def make_outcome(food, deliver):
        def outcome(a):
            if a == 1:
                return values["dinlenme"], "dinlenme"
            if deliver and rng.random() < p_outcome:
                return values[food], food
            return 0.0, ""
        return outcome

    order = [2, 3] * n_train
    rng.shuffle(order)
    for s in order:
        choice_trial(brain, s, 2, n_cues, make_outcome(states[s], True),
                     outcome_values=dict(values))
    values = {"cips": 0.0, "cikolata": 1.0, "dinlenme": leisure}
    if stress_test:
        brain.reset()
        brain.step({"stress": stress_test})  # stress begins before the test
    presses = {2: [], 3: []}
    order = [2, 3] * n_test
    rng.shuffle(order)
    for s in order:
        a, _, _ = choice_trial(brain, s, 2, n_cues,
                               make_outcome(states[s], False),
                               outcome_values=dict(values),
                               extra={"stress": stress_test} if stress_test
                               else None)
        presses[s].append(a == 0)
    return float(np.mean(presses[2])), float(np.mean(presses[3]))
