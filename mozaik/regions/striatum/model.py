"""Striatum with three compartments.

Ventral striatum (nucleus accumbens) -- the *critic*
    Learns state value V from cortical features by TD(lambda), using the
    dopamine RPE read from the shared field. Sends V to VTA. Also gives the
    'limbic' (impatient) valuation of delayed offers: rewards lose value
    steeply with delay (McClure et al. 2004), computed by units with a
    gradient of discount rates (Tanaka et al. 2004).

Dorsomedial striatum -- goal-directed selection
    Combines action values sent from prefrontal cortex (action-outcome
    model) with its own learned values.

Dorsolateral striatum -- habits / model-free actor
    D1 'Go' and D2 'NoGo' weights per action, updated by dopamine in
    opposite directions (Frank 2005; Collins & Frank 2014, OpAL).
    Tonic dopamine shifts the balance: high dopamine favours Go learning
    and Go weighting, low dopamine favours NoGo.
    Control shifts from dorsomedial to dorsolateral with overtraining
    (Yin & Knowlton 2006; Tricomi et al. 2009).

The dorsal striatum also hosts the 'go' accumulator used in response
inhibition tasks; prefrontal 'stop' input can cancel it (Boucher et al.
2007, interactive race).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

import numpy as np

from ...core.region import Port, Region


def softmax(x: np.ndarray, beta: float = 1.0) -> np.ndarray:
    z = beta * (x - np.max(x))
    e = np.exp(z)
    return e / e.sum()


@dataclass
class Striatum(Region):
    n_features: int = 80
    # --- ventral critic ---
    alpha_v: float = 0.1
    lam: float = 0.9
    gamma: float = 0.98
    release_gain: float = 0.3
    # --- limbic valuation of delayed offers ---
    # A population of striatal units with a ventral-to-dorsal gradient of
    # discount rates (Tanaka et al. 2004). Rates are spread as quantiles of
    # an exponential distribution with mean ``limbic_rate_mean`` per day.
    limbic_rate_mean: float = 0.05
    limbic_units: int = 20
    limbic_weight: float = 0.4
    offer_beta: float = 10.0
    # --- dorsal actor (OpAL) ---
    alpha_g: float = 0.1
    alpha_n: float = 0.1
    beta: float = 3.0
    da_learning_gain: float = 1.5
    da_choice_gain: float = 1.0
    # --- goal-directed vs habitual arbitration ---
    goal_gain: float = 3.0
    habit_max: float = 0.95
    habit_trials: float = 120.0
    # --- go accumulator (response inhibition) ---
    go_delay: float = 0.10
    go_drift_mean: float = 2.4
    go_drift_sd: float = 0.45
    go_noise: float = 0.25
    go_threshold: float = 1.0
    stop_inhibition: float = 40.0

    name: str = "striatum"
    full_name: str = "Striatum (ventral, dorsomedial, dorsolateral)"
    references: tuple = ("Montague, Dayan & Sejnowski 1996",
                         "O'Doherty et al. 2004", "Frank 2005",
                         "Collins & Frank 2014", "Yin & Knowlton 2006",
                         "McClure et al. 2004", "Boucher et al. 2007")
    inputs: tuple = (Port("features"), Port("state_id"), Port("options"),
                     Port("goal_values"), Port("patient_values"),
                     Port("offers"), Port("go_cue"), Port("stop"))
    outputs: tuple = (Port("value"), Port("choice"), Port("choice_probs"),
                      Port("limbic_values"), Port("response"),
                      Port("go_activation"), Port("rt"))

    def __post_init__(self):
        self.reset_learning()

    # ------------------------------------------------------------------
    def reset_learning(self, rng=None) -> None:
        self.w = np.zeros(self.n_features)
        self.G: Dict = {}
        self.N: Dict = {}
        self.visits: Dict = {}
        self.rng = rng if rng is not None else np.random.default_rng(0)
        self.reset(rng)

    def reset(self, rng=None) -> None:
        if rng is not None:
            self.rng = rng
        self.e = np.zeros(self.n_features)
        self._x = np.zeros(self.n_features)
        self._x_prev = np.zeros(self.n_features)
        self._elig: Optional[tuple] = None
        self._pending: Optional[tuple] = None
        self._value = 0.0
        # go accumulator
        self._go = 0.0
        self._go_t = -1.0
        self._go_drift = None
        self._responded = False
        self._rt = None

    # ------------------------------------------------------------------
    def _rho(self, field) -> float:
        """Tonic dopamine relative to normal (0 = healthy)."""
        return float(np.clip(field.tonic("dopamine") -
                             field.baseline["dopamine"], -0.9, 0.9))

    def _actor(self, s, n: int):
        if s not in self.G:
            self.G[s] = np.ones(n)
            self.N[s] = np.ones(n)
            self.visits[s] = 0
        return self.G[s], self.N[s]

    def habit_weight(self, s) -> float:
        n = self.visits.get(s, 0)
        return self.habit_max * (1.0 - np.exp(-n / self.habit_trials))

    def model_free_values(self, s, n: int, rho: float) -> np.ndarray:
        G, N = self._actor(s, n)
        bg = 1.0 + self.da_choice_gain * rho
        bn = 1.0 - self.da_choice_gain * rho
        return bg * G - bn * N

    # ------------------------------------------------------------------
    def step(self, inputs, field, dt):
        out = {}
        rho = self._rho(field)

        # ventral critic
        x = np.asarray(inputs.get("features", np.zeros(self.n_features)),
                       dtype=float)
        if x.shape[0] != self.n_features:
            raise ValueError("feature size mismatch")
        self._x_prev, self._x = self._x, x
        self._value = float(self.w @ x)
        out["value"] = self._value

        # intertemporal choice between offers (amount, delay_days)
        if inputs.get("offers") is not None:
            offers = np.asarray(inputs["offers"], dtype=float)
            amt, delay = offers[:, 0], offers[:, 1]
            q = (np.arange(self.limbic_units) + 0.5) / self.limbic_units
            rates = -self.limbic_rate_mean * np.log(1.0 - q)
            limbic = self.limbic_weight * amt * np.exp(
                -np.outer(delay, rates)).mean(axis=1)
            total = limbic + np.asarray(inputs.get("patient_values",
                                                   np.zeros(len(amt))))
            scale = max(1e-9, float(amt.max()))
            p = softmax(total / scale, self.offer_beta)
            out["limbic_values"] = limbic
            out["choice_probs"] = p
            out["choice"] = int(self.rng.choice(len(p), p=p))

        # instrumental choice between options
        elif inputs.get("options") is not None:
            n = int(inputs["options"])
            s = inputs.get("state_id")
            mf = self.model_free_values(s, n, rho)
            gv = inputs.get("goal_values")
            if gv is not None:
                w = self.habit_weight(s)
                drive = (1 - w) * self.goal_gain * np.asarray(gv) + w * mf
            else:
                drive = mf
            p = softmax(drive, self.beta)
            a = int(self.rng.choice(n, p=p))
            self.visits[s] = self.visits.get(s, 0) + 1
            self._pending = (s, a)
            out["choice_probs"] = p
            out["choice"] = a

        # go accumulator (response inhibition tasks)
        if inputs.get("go_cue") is not None and inputs["go_cue"] > 0:
            if self._go_drift is None:
                self._go_drift = max(0.2, self.rng.normal(self.go_drift_mean,
                                                          self.go_drift_sd))
                self._go_t = 0.0
            else:
                self._go_t += dt
            if not self._responded and self._go_t >= self.go_delay:
                stop = float(inputs.get("stop", 0.0))
                dx = (self._go_drift - self.stop_inhibition * stop) * dt
                dx += self.go_noise * np.sqrt(dt) * self.rng.normal()
                self._go = max(0.0, self._go + dx)
                if self._go >= self.go_threshold:
                    self._responded = True
                    self._rt = self._go_t
        out["go_activation"] = self._go
        out["response"] = self._responded
        out["rt"] = self._rt
        return out

    # ------------------------------------------------------------------
    def learn(self, field, dt):
        delta = field.phasic("dopamine") / self.release_gain
        # critic: TD(lambda)
        self.e = self.gamma * self.lam * self.e + self._x_prev
        if delta != 0.0:
            self.w += self.alpha_v * delta * self.e
        # actor: apply delta to the previously taken action
        if self._elig is not None and delta != 0.0:
            s, a = self._elig
            rho = self._rho(field)
            ag = self.alpha_g * (1 + self.da_learning_gain * rho)
            an = self.alpha_n * (1 - self.da_learning_gain * rho)
            G, N = self.G[s], self.N[s]
            G[a] = max(0.0, G[a] + ag * G[a] * delta)
            N[a] = max(0.0, N[a] + an * N[a] * (-delta))
        self._elig = self._pending
        self._pending = None

    def state(self):
        return {"value": self._value, "go": self._go}
