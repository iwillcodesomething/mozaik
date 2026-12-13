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
    Serotonin (V2) slows the discount rates of these units (Doya 2002;
    Tanaka et al. 2007).
    Control shifts from dorsomedial to dorsolateral with overtraining
    (Yin & Knowlton 2006; Tricomi et al. 2009).

The dorsal striatum also hosts the 'go' accumulator used in response
inhibition tasks; prefrontal 'stop' input can cancel it (Boucher et al.
2007, interactive race).

Noradrenaline (V2) -- read from the shared field
    Higher noradrenaline lowers the gain of action selection, so choice
    becomes more exploratory (adaptive gain theory, Aston-Jones & Cohen
    2005; Jepma & Nieuwenhuis 2011), and raises actor learning rates
    (unexpected uncertainty, Yu & Dayan 2005; Nassar et al. 2012).

Navigation actor (V3)
    For moving through space the dorsal striatum learns heading
    preferences as a linear function of hippocampal place-cell input,
    trained by the same dopamine error as the critic (actor-critic
    navigation; Foster, Morris & Dayan 2000).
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
    weight_floor: float = 0.0      # lowest Go/NoGo weight
    # --- goal-directed vs habitual arbitration ---
    # --- noradrenaline (V2) ---
    ne_beta_gain: float = 2.0      # choice gain falls as exp(-k (NE-1))
    ne_lr_gain: float = 0.0        # actor learning rates x (1 + k (NE-1)); off, see KARARLAR
    wait_beta: float = 20.0        # wait/quit choice gain (V2 waiting task)
    goal_gain: float = 3.0
    # --- navigation actor (V3) ---
    alpha_nav: float = 5.0
    nav_beta: float = 2.0
    habit_max: float = 0.95
    habit_trials: float = 120.0
    # --- go accumulator (response inhibition) ---
    go_delay: float = 0.10
    go_drift_mean: float = 2.4
    go_drift_sd: float = 0.45
    go_noise: float = 0.25
    go_threshold: float = 1.0
    stop_inhibition: float = 40.0
    # --- V4: choice between valued options (gambles, horizon task) ---
    option_beta: float = 0.2       # choice gain per unit of value
    # --- V4: two-choice response competition (flanker task) ---
    fl_drive: float = 6.0
    fl_leak: float = 1.0
    fl_inhibition: float = 2.0
    fl_noise: float = 1.0
    fl_threshold: float = 1.0
    fl_ndt: float = 0.25           # encoding + motor time (s)
    fl_post: float = 0.15          # evidence keeps arriving after the response (s)
    fl_focus_tau: float = 0.15     # spotlight narrowing time constant (s)

    name: str = "striatum"
    full_name: str = "Striatum (ventral, dorsomedial, dorsolateral)"
    references: tuple = ("Montague, Dayan & Sejnowski 1996",
                         "O'Doherty et al. 2004", "Frank 2005",
                         "Collins & Frank 2014", "Yin & Knowlton 2006",
                         "McClure et al. 2004", "Boucher et al. 2007")
    inputs: tuple = (Port("features"), Port("state_id"), Port("options"),
                     Port("goal_values"), Port("patient_values"),
                     Port("offers"), Port("go_cue"), Port("stop"),
                     Port("wait_values", description="[wait, quit] from PFC"),
                     Port("nav_options", description="number of headings (V3)"),
                     Port("option_values", description="value of each option (V4)"),
                     Port("flanker", description="(target, flanker) direction 0/1 (V4)"),
                     Port("attention", description="weight on the target (PFC, V4)"),
                     Port("caution", description="threshold raise (ACC via STN, V4)"))
    outputs: tuple = (Port("value"), Port("choice"), Port("choice_probs"),
                      Port("limbic_values"), Port("response"),
                      Port("go_activation"), Port("rt"),
                      Port("responses", description="two response channels (V4)"),
                      Port("responded"), Port("flanker_choice"))

    def __post_init__(self):
        self.reset_learning()

    # ------------------------------------------------------------------
    def reset_learning(self, rng=None) -> None:
        self.w = np.zeros(self.n_features)
        self.G: Dict = {}
        self.N: Dict = {}
        self.visits: Dict = {}
        self.A = None              # navigation actor weights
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
        self._nav_elig = None
        self._nav_pending = None
        self._value = 0.0
        # go accumulator
        self._go = 0.0
        self._go_t = -1.0
        self._go_drift = None
        self._responded = False
        self._rt = None
        # two-choice competition
        self._u = np.zeros(2)
        self._fl_t = 0.0
        self._fl_choice = None
        self._fl_rt = None

    # ------------------------------------------------------------------
    def _rho(self, field) -> float:
        """Tonic dopamine relative to normal (0 = healthy)."""
        return float(np.clip(field.tonic("dopamine") -
                             field.baseline["dopamine"], -0.9, 0.9))

    @staticmethod
    def _ne(field) -> float:
        """Noradrenaline relative to normal (1 = normal)."""
        return float(np.clip(field.relative("noradrenaline"), 0.1, 4.0))

    def choice_gain(self, field) -> float:
        return self.beta * float(np.exp(-self.ne_beta_gain *
                                        (self._ne(field) - 1.0)))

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
            ht = max(0.1, float(field.relative("serotonin")))
            rates = -self.limbic_rate_mean * np.log(1.0 - q) / ht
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
            p = softmax(drive, self.choice_gain(field))
            a = int(self.rng.choice(n, p=p))
            self.visits[s] = self.visits.get(s, 0) + 1
            self._pending = (s, a)
            out["choice_probs"] = p
            out["choice"] = a

        # wait or quit while a delayed reward may still come (V2)
        if inputs.get("wait_values") is not None:
            wv = np.asarray(inputs["wait_values"], dtype=float)
            p = softmax(wv / max(1e-9, float(np.abs(wv).max())),
                        self.wait_beta)
            out["choice_probs"] = p
            out["choice"] = int(self.rng.choice(len(p), p=p))

        # heading choice from place-cell input (V3 navigation)
        if inputs.get("nav_options") is not None:
            n = int(inputs["nav_options"])
            if self.A is None or self.A.shape != (n, self.n_features):
                self.A = np.zeros((n, self.n_features))
            p = softmax(self.A @ x, self.nav_beta)
            a = int(self.rng.choice(n, p=p))
            self._nav_pending = (a, p, x.copy())
            out["choice_probs"] = p
            out["choice"] = a

        # choice between options whose values are given (V4)
        if inputs.get("option_values") is not None:
            v = np.asarray(inputs["option_values"], dtype=float)
            g = self.option_beta * self.choice_gain(field) / self.beta
            p = softmax(v, g)
            out["choice_probs"] = p
            out["choice"] = int(self.rng.choice(len(p), p=p))

        # two-choice response competition (flanker task, V4): leaky,
        # mutually inhibiting accumulators (Usher & McClelland 2001)
        if inputs.get("flanker") is not None:
            tgt, flk = (int(v) for v in inputs["flanker"])
            # the attentional spotlight starts wide and narrows onto the
            # target over the first few hundred ms (White, Ratcliff & Starns
            # 2011): early evidence is driven by the flankers too
            a_end = float(inputs.get("attention", 0.5))
            a = 0.5 + (a_end - 0.5) * (1.0 - np.exp(-self._fl_t / self.fl_focus_tau))
            I = np.zeros(2)
            I[tgt] += a
            I[flk] += 1.0 - a
            u = self._u
            if self._fl_choice is None or self._fl_t < self._fl_rt + self.fl_post:
                du = (self.fl_drive * I - self.fl_leak * u
                      - self.fl_inhibition * u[::-1]) * dt
                du += self.fl_noise * np.sqrt(dt) * self.rng.normal(size=2)
                self._u = u = np.maximum(0.0, u + du)
            self._fl_t += dt
            theta = self.fl_threshold * (1.0 + max(0.0, float(inputs.get("caution", 0.0))))
            if self._fl_choice is None and u.max() >= theta:
                self._fl_choice = int(np.argmax(u))
                self._fl_rt = self._fl_t
            out["responses"] = u.copy()
            out["responded"] = self._fl_choice is not None
            out["flanker_choice"] = self._fl_choice
            out["rt"] = None if self._fl_rt is None else self._fl_rt + self.fl_ndt
            return out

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
            # tonic noradrenaline (unexpected uncertainty) sets the rate
            ne_t = field.tonic("noradrenaline") / field.baseline["noradrenaline"]
            ne = max(0.0, 1 + self.ne_lr_gain * (ne_t - 1.0))
            ag = self.alpha_g * (1 + self.da_learning_gain * rho) * ne
            an = self.alpha_n * (1 - self.da_learning_gain * rho) * ne
            G, N = self.G[s], self.N[s]
            G[a] = max(self.weight_floor, G[a] + ag * G[a] * delta)
            N[a] = max(self.weight_floor, N[a] + an * N[a] * (-delta))
        self._elig = self._pending
        self._pending = None
        # navigation actor: policy-gradient step for the last heading
        if self._nav_elig is not None and delta != 0.0:
            a, p, xs = self._nav_elig
            g = -p.copy()
            g[a] += 1.0
            self.A += self.alpha_nav * delta * np.outer(g, xs)
        self._nav_elig = self._nav_pending
        self._nav_pending = None

    def state(self):
        return {"value": self._value, "go": self._go}
