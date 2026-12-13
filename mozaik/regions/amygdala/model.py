"""Amygdala: aversive learning, fear output and emotional modulation.

Lateral / basolateral amygdala (LA/BLA) -- learning what predicts harm
    LA neurons receive the conditioned stimulus (cue features, through
    the hippocampal-entorhinal route and the thalamus) and the shock
    (from the insula). Pairing potentiates the cue input (LeDoux 2000;
    Maren 2001). Mozaik uses an aversive temporal-difference error, as
    found in the amygdala and periaqueductal grey (Johansen et al. 2010;
    McNally, Johansen & Blair 2011): the cue input grows when the shock
    is worse than predicted, which also gives blocking (Kamin 1969).
    When a predicted shock fails to come, two things happen:
      * a short-lived depression of the same synapses that fades over
        hours (Lin et al. 2003; short-term extinction, Quirk & Mueller
        2008), and
      * the error is sent to the infralimbic cortex, which learns a
        separate, lasting extinction memory and inhibits the output
        through the intercalated cells (Milad & Quirk 2002; Quirk &
        Mueller 2008). Fear memory itself is kept (Bouton 2004).
    The BLA also receives the context code from the hippocampus
    (ventral CA1/subiculum -> BLA; Maren & Fanselow 1995), so places
    where shocks came can become frightening too.

Central amygdala (CeA) -- output
    CeA output drives freezing (via periaqueductal grey), noradrenaline
    release (CRF -> locus coeruleus; Valentino & Van Bockstaele 2008)
    and the stress hormone axis (CeA -> BNST -> PVN; Herman et al.
    2005). Unconditioned threats (``threat``) pass straight through.

BLA -> hippocampus (emotional memory)
    Arousing events activate the BLA, which strengthens hippocampal
    encoding and consolidation. The effect needs beta-adrenergic
    receptors in the BLA: propranolol blocks it (McGaugh 2004; Cahill et
    al. 1994).

Loss (V4 mixed gambles)
    A possible loss shown to the person reaches the amygdala through the
    insula and adds an aversive value on top of the plain (linear) loss
    that valuation areas compute. Amygdala damage removes loss aversion
    (De Martino, Camerer & Adolphs 2010) and propranolol reduces it
    (Sokol-Hessner et al. 2015), so this signal is also scaled by beta-
    adrenergic noradrenaline.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ...core.region import Port, Region


@dataclass
class Amygdala(Region):
    lesion: bool = False
    n_features: int = 900
    n_context: int = 16
    alpha_fear: float = 0.2        # LA/BLA potentiation per unit error
    alpha_short: float = 0.15      # short-term depression per unit error
    short_tau: float = 3.0 * 3600  # recovery time constant of that depression (s)
    gamma: float = 0.98
    lam: float = 0.9
    context_gain: float = 0.2      # weight of the (always-on) context code
    threat_gain: float = 1.0       # unconditioned threat -> CeA
    fear_gain: float = 1.0         # conditioned fear -> CeA
    loss_gain: float = 1.0         # extra aversive weight of a loss (x beta)
    beta_block: float = 0.0        # propranolol: share of beta receptors blocked
    name: str = "amygdala"
    full_name: str = "Amigdala (LA/BLA, merkez çekirdek, ara hücreler)"
    references: tuple = ("LeDoux 2000", "Maren 2001", "Johansen et al. 2010",
                         "Milad & Quirk 2002", "Quirk & Mueller 2008",
                         "McGaugh 2004", "De Martino, Camerer & Adolphs 2010")
    inputs: tuple = (Port("features", description="cue features from the hippocampus"),
                     Port("context", description="context x situation code"),
                     Port("us", description="aversive intensity (insula)"),
                     Port("threat", description="unconditioned threat / stressor"),
                     Port("extinction", description="infralimbic drive of ITC cells"),
                     Port("loss", description="expected loss on offer (insula)"),
                     Port("arousal", description="emotional arousal of item(s)"),
                     Port("elapsed", description="extra seconds passed"))
    outputs: tuple = (Port("cea", description="CeA output (stress drive)"),
                      Port("fear", description="conditioned fear (freezing)"),
                      Port("error", description="aversive prediction error"),
                      Port("us", description="shock information onward"),
                      Port("memory_mod", description="BLA drive to hippocampal encoding"),
                      Port("aversive_values", description="[accept, reject] aversive value"))

    def __post_init__(self):
        self.reset_learning()

    @property
    def n_in(self) -> int:
        return self.n_features + self.n_context

    def reset_learning(self, rng=None) -> None:
        self.w_fear = np.zeros(self.n_in)
        self.w_short = np.zeros(self.n_in)
        self.reset(rng)

    def reset(self, rng=None) -> None:
        self.e = np.zeros(self.n_in)
        self._x_prev = np.zeros(self.n_in)
        self._net_prev = 0.0
        self._fear = 0.0

    def beta(self, field) -> float:
        return max(0.0, float(field.relative("noradrenaline"))) * (1.0 - self.beta_block)

    def _x(self, inputs) -> np.ndarray:
        f = np.asarray(inputs.get("features", np.zeros(self.n_features)), dtype=float)
        c = inputs.get("context")
        c = np.zeros(self.n_context) if c is None else np.asarray(c, dtype=float).ravel()
        if c.size != self.n_context:
            c = np.resize(c, self.n_context) * 0.0
        return np.concatenate([f, self.context_gain * c])

    def prediction(self, x: np.ndarray, ext: float = 0.0) -> float:
        return max(0.0, float((self.w_fear - self.w_short) @ x) - ext)

    def step(self, inputs, field, dt):
        threat = float(inputs.get("threat", 0.0) or 0.0)
        if self.lesion:
            return {"cea": 0.0, "fear": 0.0, "error": 0.0, "us": 0.0,
                    "memory_mod": 0.0 * np.asarray(inputs.get("arousal", 0.0), dtype=float),
                    "aversive_values": np.zeros(2)}
        passed = dt + float(inputs.get("elapsed", 0.0) or 0.0)
        self.w_short *= np.exp(-passed / self.short_tau)

        x = self._x(inputs)
        us = float(inputs.get("us", 0.0) or 0.0)
        ext = float(inputs.get("extinction", 0.0) or 0.0)
        net = self.prediction(x, ext)
        delta = us + self.gamma * net - self._net_prev
        # eligibility over the inputs that were active before this step
        self.e = self.gamma * self.lam * self.e + self._x_prev
        if delta > 0:
            self.w_fear += self.alpha_fear * delta * self.e
        elif delta < 0:
            self.w_short += self.alpha_short * (-delta) * self.e
            np.minimum(self.w_short, self.w_fear, out=self.w_short)
        self._x_prev, self._net_prev = x, net
        self._fear = net

        out = {"cea": self.threat_gain * threat + self.fear_gain * net,
               "fear": net, "error": delta, "us": us}
        beta = self.beta(field)
        if inputs.get("arousal") is not None:
            out["memory_mod"] = np.asarray(inputs["arousal"], dtype=float) * beta
        if inputs.get("loss") is not None:
            out["aversive_values"] = np.array(
                [-self.loss_gain * beta * float(inputs["loss"]), 0.0])
        return out

    def state(self):
        return {"fear": self._fear}
