"""Prefrontal cortex with three V1 compartments.

Orbitofrontal / medial PFC -- action-outcome model
    Learns P(outcome | state, action) and multiplies it by the *current*
    value of each outcome. Because outcome values are read fresh, this
    system adapts at once when an outcome is devalued (Balleine & O'Doherty
    2010; Valentin et al. 2007).

Lateral PFC -- patient valuation ('brake' on impulsive choice)
    Values delayed rewards with a shallow discount (McClure et al. 2004,
    delta system). ``control`` scales its influence; weakening lateral PFC
    makes choice more impulsive (Figner et al. 2010).

Right inferior frontal gyrus -- stop process
    On a stop signal, a stop unit ramps up and, once it reaches threshold,
    inhibits the striatal go process (Aron et al. 2003; Boucher et al.
    2007). ``control`` scales its ramp speed.

V2 additions
    * Noradrenaline acts on prefrontal function along an inverted U
      (Arnsten 2009; alpha-2A at moderate, alpha-1 / beta at high levels):
      the effective control of all three compartments is scaled by
      ``ne_factor``, which is 1 at normal noradrenaline, a little higher
      at moderately raised levels and much lower under stress.
    * Attention: the PFC asks the basal forebrain for acetylcholine in
      proportion to task demand, more when a distractor is present
      (Sarter, Gehring & Kozak 2006, 'attentional effort').
    * Detection: a leaky accumulator over sensory evidence reports a
      signal when it crosses a threshold (sustained attention task).
    * Waiting: belief that a delayed reward is still coming, given the
      time already waited (Bayesian survival). Serotonin raises the prior
      belief that the reward will come (Miyazaki et al. 2018).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np

from ...core.region import Port, Region


@dataclass
class PrefrontalCortex(Region):
    control: float = 1.0
    # action-outcome model
    alpha_model: float = 0.2
    # patient valuation
    patient_daily_discount: float = 0.998
    patient_weight: float = 0.6
    # stop process
    stop_delay: float = 0.05
    stop_ramp: float = 5.5
    # noradrenaline inverted U
    ne_opt: float = 1.4
    ne_width: float = 0.8
    # attention / detection
    demand_distractor_gain: float = 0.6
    detect_tau: float = 0.15
    detect_threshold: float = 5.0
    # waiting
    wait_prior: float = 0.75          # belief that reward will come
    wait_timing_cv: float = 0.25      # scalar timing noise (Gibbon 1977)
    wait_5ht_gain: float = 1.5        # logit shift per unit serotonin
    wait_quit_value: float = 0.35     # value of giving up, fraction of R
    # V4: attention to the task-relevant stimulus, raised by ACC control
    att_bias: float = 0.5
    att_gain: float = 2.0
    name: str = "pfc"
    full_name: str = "Prefrontal korteks (OFC/mPFC, lateral PFC, rIFG)"
    references: tuple = ("McClure et al. 2004", "Figner et al. 2010",
                         "Balleine & O'Doherty 2010", "Aron et al. 2003",
                         "Boucher et al. 2007")
    inputs: tuple = (Port("state_id"), Port("options"), Port("offers"),
                     Port("outcome"), Port("outcome_values"),
                     Port("stop_cue"),
                     Port("task_demand"), Port("distractor"),
                     Port("evidence", description="sensory evidence"),
                     Port("waiting", description="(seconds waited, expected "
                          "delay) while waiting for a reward"),
                     Port("prospect", description="(gain, loss[, p win]) (V4)"),
                     Port("samples", description="outcomes seen per option (V4)"),
                     Port("flanker", description="flanker display present (V4)"),
                     Port("control", description="control signal from ACC (V4)"),
                     Port("action", description="efference copy of the "
                          "action selected by the basal ganglia, via thalamus"))
    outputs: tuple = (Port("goal_values"), Port("patient_values"),
                      Port("stop"), Port("demand"), Port("detect"),
                      Port("wait_values"), Port("wait_belief"),
                      Port("option_values"), Port("counts"), Port("attention"))

    def __post_init__(self):
        self.reset_learning()

    def reset_learning(self, rng=None) -> None:
        self.model: Dict = {}  # (state, action) -> {outcome: prob}
        self.reset(rng)

    def reset(self, rng=None) -> None:
        self._last_state = None
        self._stop = 0.0
        self._stop_t = -1.0
        self._acc = 0.0
        self._detect = 0.0

    def contingency(self, s, a) -> Dict[str, float]:
        return self.model.setdefault((s, a), {})

    @staticmethod
    def _ht(field) -> float:
        """Serotonin relative to normal. Delays are felt as shorter when
        serotonin is high (Doya 2002; Schweighofer et al. 2008)."""
        return max(0.1, float(field.relative("serotonin")))

    def ne_factor(self, field) -> float:
        ne = float(field.relative("noradrenaline"))
        w2 = 2 * self.ne_width ** 2
        return float(np.exp(-(ne - self.ne_opt) ** 2 / w2) /
                     np.exp(-(1.0 - self.ne_opt) ** 2 / w2))

    def wait_belief(self, waited: float, delay: float, field) -> float:
        from math import erf, log, sqrt
        ht = float(field.relative("serotonin"))
        p0 = self.wait_prior
        logit = log(p0 / (1 - p0)) + self.wait_5ht_gain * (ht - 1.0)
        p0 = 1 / (1 + np.exp(-logit))
        sd = self.wait_timing_cv * delay
        surv = 0.5 * (1 - erf((waited - delay) / (sd * sqrt(2))))
        return float(p0 * surv / (p0 * surv + 1 - p0))

    def step(self, inputs, field, dt):
        out = {}
        control = self.control * self.ne_factor(field)
        # learn action-outcome contingencies from the observed outcome
        if inputs.get("outcome") is not None and \
                inputs.get("action") is not None:
            observed = inputs["outcome"]  # outcome name or "" for nothing
            table = self.contingency(self._last_state, int(inputs["action"]))
            names = set(table) | ({observed} if observed else set())
            for o in names:
                target = 1.0 if o == observed else 0.0
                p = table.get(o, 0.0)
                table[o] = p + self.alpha_model * (target - p)

        if inputs.get("options") is not None and \
                inputs.get("outcome_values") is not None:
            s = inputs.get("state_id")
            n = int(inputs["options"])
            vals = inputs["outcome_values"]
            gv = np.zeros(n)
            for a in range(n):
                for o, p in self.contingency(s, a).items():
                    gv[a] += p * vals.get(o, 0.0)
            out["goal_values"] = gv * self.ne_factor(field)
            self._last_state = s

        if inputs.get("offers") is not None:
            offers = np.asarray(inputs["offers"], dtype=float)
            out["patient_values"] = (control * self.patient_weight *
                                     offers[:, 0] *
                                     self.patient_daily_discount **
                                     (offers[:, 1] / self._ht(field)))

        if inputs.get("stop_cue") is not None and inputs["stop_cue"] > 0:
            self._stop_t = 0.0 if self._stop_t < 0 else self._stop_t + dt
            if self._stop_t >= self.stop_delay:
                self._stop = min(1.0, self._stop + control *
                                 self.stop_ramp * dt)
        out["stop"] = 1.0 if self._stop >= 1.0 else 0.0

        if inputs.get("task_demand") is not None:
            out["demand"] = float(inputs["task_demand"]) * (
                1 + self.demand_distractor_gain *
                float(inputs.get("distractor", 0.0)))

        if inputs.get("evidence") is not None:
            lam = np.exp(-dt / self.detect_tau)
            self._acc = lam * self._acc + float(inputs["evidence"])
            if self._acc >= self.detect_threshold:
                self._detect = 1.0
            out["detect"] = self._detect

        if inputs.get("waiting") is not None:
            waited, delay = inputs["waiting"]
            b = self.wait_belief(float(waited), float(delay), field)
            out["wait_belief"] = b
            out["wait_values"] = np.array([b, self.wait_quit_value])

        # V4: value of a described mixed gamble, accept vs reject
        # (expected value; the extra weight of losses comes from the amygdala)
        if inputs.get("prospect") is not None:
            pr = np.asarray(inputs["prospect"], dtype=float)
            pw = pr[2] if pr.size > 2 else 0.5
            out["option_values"] = np.array([pw * pr[0] - (1 - pw) * pr[1], 0.0])

        # V4: options whose past outcomes are on display (horizon task):
        # working-memory average of what each gave
        if inputs.get("samples") is not None:
            smp = inputs["samples"]
            out["option_values"] = np.array([float(np.mean(x)) if len(x) else 0.0
                                             for x in smp])
            out["counts"] = np.array([len(x) for x in smp], dtype=float)

        # V4: attentional weight on the target, raised by ACC control
        if inputs.get("flanker") is not None:
            c = float(inputs.get("control", 0.0) or 0.0)
            out["attention"] = float(1 / (1 + np.exp(-(self.att_bias + self.att_gain * c))))
        return out
