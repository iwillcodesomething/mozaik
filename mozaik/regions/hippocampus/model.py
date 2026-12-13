"""Hippocampus (dentate gyrus, CA3, CA1).

Three functions are modelled at region level.

1. Place cells (CA1)
   Place cells take their input from entorhinal grid cells. A new place
   field forms in one shot where the animal is when a dendritic plateau
   potential occurs ('behavioural time-scale plasticity'; Bittner et al.
   2017): the cell's input weights take the grid pattern of that spot.
   Plateaus are made likely where no place cell fires yet (novelty). A
   cell then fires wherever the grid input is similar enough to the
   imprinted one. Because grid modules of different spacing line up at
   one spot only, most such cells have a single field even though every
   input is periodic (Solstad, Moser & Einevoll 2006); this is not built
   in and is tested.

2. Episodic memory (CA3 autoassociative store)
   Patterns from the entorhinal cortex are sparse (dentate gyrus pattern
   separation; Marr 1971, Treves & Rolls 1994). CA3 stores each in one
   shot with a Hebbian covariance rule and completes a whole pattern from
   part of it. Every new pattern slightly overwrites old ones (a
   'palimpsest'; Nadal et al. 1986), so traces fade with interference.
   Synaptic change is held in a cascade of components that decay on
   different time scales, hours to days (early and late LTP, Frey &
   Morris 1997; cascade synapses, Fusi, Drew & Abbott 2005; Benna & Fusi
   2016). A mixture of time scales gives the power-law shape of
   forgetting (Wixted 2004). Encoding strength rises with
   acetylcholine (Hasselmo 2006).

   During slow-wave sleep the store replays recent episodes (Wilson &
   McNaughton 1994). A replay starts from part of an indexed episode
   (Teyler & DiScenna 1986), more often for strongly encoded ones, and
   CA3 completes it under noise. Acetylcholine suppresses CA3 recurrent
   transmission (Hasselmo 1999), so replay only completes when
   acetylcholine is low, as in slow-wave sleep. Completed replays are
   sent to the neocortex, which learns them slowly (complementary
   learning systems; McClelland, McNaughton & O'Reilly 1995).

3. Context / latent-state inference
   The hippocampus decides which 'situation' the current trial belongs
   to, from the context (lateral entorhinal input), the last outcome and
   how recently and often each situation was active (a power-law
   recency weight, Anderson & Schooler 1991). When outcomes keep falling
   short of what the current situation predicts, it starts a new
   situation (Redish et al. 2007; Gershman, Blei & Niv 2010). It passes
   the striatum both the plain cue features and cue x situation
   conjunctions, so what is learned in one situation (extinction)
   does not erase what was learned in another (Bouton 2004).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

import numpy as np

from ...core.region import Port, Region


def kwta_halves(h: np.ndarray, k: int) -> np.ndarray:
    """Keep the k largest units in each half of the last axis (item A |
    item B), set them to 1 and the rest to 0."""
    n = h.shape[-1] // 2
    x = np.zeros_like(h)
    for lo in (0, n):
        seg = h[..., lo:lo + n]
        idx = np.argpartition(-seg, k - 1, axis=-1)[..., :k]
        sub = x[..., lo:lo + n]
        np.put_along_axis(sub, idx, 1.0, axis=-1)
        x[..., lo:lo + n] = sub
    return x


def hebb_covariance(W: np.ndarray, P: np.ndarray, etas: np.ndarray,
                    eps: float, a: float) -> np.ndarray:
    """Store patterns P (rows, 0/1) one after another. Each new pattern
    scales old weights by (1 - eps) (palimpsest)."""
    k = len(P)
    c = etas * (1 - eps) ** np.arange(k - 1, -1, -1)
    D = P - a
    return W * (1 - eps) ** k + (D.T * c) @ D / (P.shape[1] * a * (1 - a))


def complete_b(cue: np.ndarray, W: np.ndarray, k: int, iters: int = 4):
    """Cued recall: item A is clamped, item B is completed. Returns the
    recalled patterns and a consistency score (does the recalled B call
    back the cue's A?), used as recall confidence."""
    n = cue.shape[-1] // 2
    x = cue.copy()
    y = x
    for _ in range(iters):
        y = kwta_halves(x @ W, k)
        x = np.concatenate([cue[..., :n], y[..., n:]], axis=-1)
    back = np.concatenate([np.zeros_like(cue[..., :n]), y[..., n:]], axis=-1) @ W
    ya = kwta_halves(back, k)[..., :n]
    conf = (ya * cue[..., :n]).sum(-1) / k
    return x, conf


@dataclass
class Hippocampus(Region):
    lesion: bool = False
    # --- place cells ---
    n_grid: int = 150
    n_place: int = 500
    place_threshold: float = 0.35   # similarity needed to fire
    novelty_threshold: float = 0.5  # plateau when best similarity is below
    plateau_prob: float = 0.25      # chance of a plateau anywhere, per step
    # --- episodic store ---
    mem_size: int = 800             # pattern length (two halves: item A, item B)
    mem_k: int = 16                 # active units per half (sparse, a = 0.04)
    eps_h: float = 0.015            # overwrite per stored pattern
    # decaying parts of each change (share, time constant in s); the rest
    # only fades by interference
    cascade: tuple = ((0.3, 1.0 * 3600), (0.25, 10.0 * 3600), (0.2, 100.0 * 3600))
    tag_min: float = 0.02
    n_replay: float = 340.0         # replays per 8 h of sleep at zero ACh
    replay_salience: float = 1.0    # replay chance ~ tag ** salience
    replay_noise: float = 1.0
    rehearse: float = 0.0           # replay re-strengthening of its own trace (off: rich-get-richer, see KARARLAR)
    ach_suppression: float = 0.6    # CA3 recurrent gain = 1 - k * ACh
    replay_stability: float = 0.9
    # --- latent states ---
    csc_size: int = 80
    max_states: int = 4
    ctx_sigma: float = 0.5
    outcome_sigma: float = 0.4
    recency_decay: float = 0.5
    split_threshold: float = -0.4
    split_rate: float = 0.3
    proto_rate: float = 0.2
    da_gain: float = 0.3
    # --- V4: amygdala and stress axis ---
    n_contexts: int = 4             # length of the context code passed on
    aversive_gain: float = 1.0      # aversive error (amygdala) in DA-error units
    mod_gain: float = 6.0           # BLA drive -> replay priority x (1 + k m)
    capture_late: float = 0.0       # ... and extra lasting (late) weight
    hpa_gain: float = 0.6           # hippocampal brake on the PVN at full GR occupancy

    name: str = "hippocampus"
    full_name: str = "Hipokampus (DG, CA3, CA1)"
    references: tuple = ("O'Keefe & Dostrovsky 1971", "Rolls, Stringer & Elliot 2006",
                         "Marr 1971", "Treves & Rolls 1994", "Frey & Morris 1997",
                         "Wilson & McNaughton 1994", "Hasselmo 1999",
                         "McClelland, McNaughton & O'Reilly 1995",
                         "Redish et al. 2007", "Gershman, Blei & Niv 2010")
    inputs: tuple = (Port("grid"), Port("features", description="cue CSC features"),
                     Port("context"), Port("outcome", description="reward this step"),
                     Port("pattern", description="pattern(s) to store"),
                     Port("encode", description="encoding strength(s)"),
                     Port("cue", description="recall cue(s)"),
                     Port("sleep"), Port("elapsed", description="extra seconds passed"),
                     Port("aversive_error", description="amygdala error (V4)"),
                     Port("modulation", description="BLA drive per pattern (V4)"),
                     Port("cortisol", description="plasma cortisol (V4)"))
    outputs: tuple = (Port("features"), Port("place"), Port("state_probs"),
                      Port("recalled"), Port("recall_conf"), Port("replay"),
                      Port("recall_weights"),
                      Port("context_rep", description="context x situation (V4)"),
                      Port("hpa_inhibition", description="brake on the PVN (V4)"))

    def __post_init__(self):
        self.reset_learning()

    # ------------------------------------------------------------------
    @property
    def n_features(self) -> int:
        return self.csc_size * (1 + self.max_states) + self.n_place

    @property
    def mem_a(self) -> float:
        return self.mem_k / (self.mem_size // 2)

    def reset_learning(self, rng=None) -> None:
        self.rng = rng if rng is not None else np.random.default_rng(0)
        r = np.random.default_rng(int(self.rng.integers(1 << 31)))
        self.Wp = np.zeros((self.n_place, self.n_grid))
        self.n_recruited = 0
        n = self.mem_size
        self.W_late = np.zeros((n, n))
        self.W_fast = [np.zeros((n, n)) for _ in self.cascade]
        self._fast_s = np.ones(len(self.cascade))   # lazy decay factors
        self.index = np.zeros((0, n))
        self.tags = np.zeros(0)
        self.clock = 0.0
        self.n_replayed = 0
        # latent states
        self.protos: List[Optional[np.ndarray]] = [None]
        self.out_avg = [0.0]
        self.history: List[tuple] = []     # (time, probs)
        self.ema = 0.0
        self.last_outcome = 0.0
        self.probs = np.array([1.0])
        self._trial = None
        self.reset(rng)

    def reset(self, rng=None) -> None:
        if rng is not None:
            self.rng = rng
        self._finish_trial()
        self._new_trial = True

    # ------------------------------------------------------------------
    # latent states
    def _recency(self) -> np.ndarray:
        K = len(self.protos)
        B = np.zeros(K)
        if not self.history:
            return np.ones(K)
        t = np.array([h[0] for h in self.history[-3000:]])
        w = (self.clock - t + 1.0) ** (-self.recency_decay)
        for (_, p), wi in zip(self.history[-3000:], w):
            B[: len(p)] += p * wi
        return B

    def _infer(self, ctx: np.ndarray) -> np.ndarray:
        K = len(self.protos)
        logp = np.log(self._recency() + 1e-12)
        for k in range(K):
            if self.protos[k] is not None and ctx.size and self.protos[k].size == ctx.size:
                logp[k] -= np.sum((ctx - self.protos[k]) ** 2) / (2 * self.ctx_sigma ** 2)
            logp[k] -= (self.last_outcome - self.out_avg[k]) ** 2 / (2 * self.outcome_sigma ** 2)
        p = np.exp(logp - logp.max())
        return p / p.sum()

    def _finish_trial(self):
        tr = self._trial
        self._trial = None
        if tr is None or not tr["cue_seen"] or self.lesion:
            return
        p, ctx, rew = tr["probs"], tr["ctx"], tr["reward"]
        delta = tr["delta_reward"] if tr["rewarded"] else min(0.0, tr["min_delta"])
        # after the outcome is known, the trial is credited to the situation
        # that best explains it (posterior), as in latent-cause inference
        lik = np.exp(-(rew - np.asarray(self.out_avg[: len(p)])) ** 2
                     / (2 * self.outcome_sigma ** 2))
        p = p * lik
        p = p / p.sum() if p.sum() > 0 else tr["probs"]
        self.history.append((tr["t"], p.copy()))
        for k in range(len(self.protos)):
            if self.protos[k] is None or self.protos[k].size != ctx.size:
                self.protos[k] = ctx.copy()
            else:
                self.protos[k] += self.proto_rate * p[k] * (ctx - self.protos[k])
            self.out_avg[k] += self.proto_rate * p[k] * (rew - self.out_avg[k])
        self.ema += self.split_rate * (delta - self.ema)
        if self.ema < self.split_threshold and len(self.protos) < self.max_states:
            self.protos.append(ctx.copy())
            self.out_avg.append(rew)
            self.history.append((tr["t"], np.eye(len(self.protos))[-1]))
            self.ema = 0.0
        self.last_outcome = rew

    # ------------------------------------------------------------------
    # episodic memory
    def _store(self, P, etas):
        ach = self._ach
        etas = np.asarray(etas, dtype=float) * ach
        a = self.mem_a
        rest = 1.0 - sum(f for f, _ in self.cascade)
        self.W_late = hebb_covariance(self.W_late, P, etas * rest, self.eps_h, a)
        for i, (frac, _) in enumerate(self.cascade):
            self.W_fast[i] = hebb_covariance(self.W_fast[i], P,
                                             etas * frac / self._fast_s[i], 0.0, a)
        k = len(P)
        self.tags = self.tags * (1 - self.eps_h) ** k
        c = etas * (1 - self.eps_h) ** np.arange(k - 1, -1, -1)
        self.index = np.vstack([self.index, P])
        self.tags = np.concatenate([self.tags, c])
        keep = self.tags > self.tag_min
        self.index, self.tags = self.index[keep], self.tags[keep]

    def _capture(self, P, extra):
        """Synaptic tagging and capture: noradrenergic BLA input turns the
        early, fast-decaying trace of the episodes just stored into a late,
        lasting one and raises their priority for sleep replay (Frey &
        Morris 1997; McGaugh 2000). It does not store new copies, so it adds
        no interference with other memories."""
        extra = np.asarray(extra, dtype=float) * self._ach
        sel = extra > 0
        if not np.any(sel):
            return
        P, extra = P[sel], extra[sel]
        if self.capture_late > 0:
            self.W_late = hebb_covariance(self.W_late, P, extra * self.capture_late,
                                          0.0, self.mem_a)
        for p, x in zip(P, extra):
            m = np.all(self.index == p, axis=1)
            self.tags[m] *= 1.0 + x

    @property
    def W(self):
        W = self.W_late.copy()
        for s, Wf in zip(self._fast_s, self.W_fast):
            W += s * Wf
        return W

    def _replay(self, n_events: int, gain: float) -> np.ndarray:
        if n_events <= 0 or len(self.index) == 0:
            return np.zeros((0, self.mem_size))
        pr = self.tags ** self.replay_salience
        pr = pr / pr.sum()
        idx = self.rng.choice(len(pr), size=n_events, p=pr)
        X = self.index[idx].copy()
        half = self.mem_size // 2
        X[:, half:] = 0.0                       # partial reactivation
        W = self.W
        sd = np.sqrt((W ** 2).mean() * self.mem_size * self.mem_a) + 1e-12
        for _ in range(6):
            X = kwta_halves(gain * X @ W + self.replay_noise * sd *
                            self.rng.normal(size=X.shape), self.mem_k)
        stable = (kwta_halves(X @ W, self.mem_k) * X).sum(1) / (2 * self.mem_k)
        ok = stable >= self.replay_stability
        X = X[ok]
        self.n_replayed += len(X)
        if self.rehearse > 0 and len(X):
            # reactivation strengthens the replayed trace itself (Rasch &
            # Born 2013); no palimpsest decay for these re-entries
            self.W_late = hebb_covariance(self.W_late, X,
                                          np.full(len(X), self.rehearse), 0.0,
                                          self.mem_a)
            match = (self.index[idx[ok]] * X).sum(1) / (2 * self.mem_k)
            np.add.at(self.tags, idx[ok], self.rehearse * match)
        return X

    # ------------------------------------------------------------------
    def _grid_in(self, grid: np.ndarray) -> np.ndarray:
        # feed-forward inhibition removes the shared part of the grid input
        g = grid - grid.mean(axis=-1, keepdims=True)
        return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-12)

    def place_code(self, grid: np.ndarray) -> np.ndarray:
        g = self._grid_in(grid)
        h = self.Wp @ g if g.ndim == 1 else g @ self.Wp.T
        act = np.maximum(0.0, h - self.place_threshold)
        # divisive normalisation by local inhibition: population vector of
        # unit length, so learning steps do not grow with cell density
        return act / (np.linalg.norm(act, axis=-1, keepdims=True) + 1e-12)

    def step(self, inputs, field, dt):
        out = {}
        self._ach = max(0.0, float(field.relative("acetylcholine")))
        self.clock += dt + float(inputs.get("elapsed", 0.0) or 0.0)
        passed = dt + float(inputs.get("elapsed", 0.0) or 0.0)
        for i, (_, tau) in enumerate(self.cascade):
            self._fast_s[i] *= np.exp(-passed / tau)
            if self._fast_s[i] < 1e-6:          # fold the factor back in
                self.W_fast[i] *= self._fast_s[i]
                self._fast_s[i] = 1.0

        csc = np.asarray(inputs.get("features", np.zeros(self.csc_size)), dtype=float)
        a = b = 1.0 / np.sqrt(2.0)
        conj = np.zeros(self.csc_size * self.max_states)
        place = np.zeros(self.n_place)

        if self.lesion:
            feats = np.concatenate([csc, conj, place])
            out.update(features=feats, place=place, state_probs=np.array([1.0]),
                       recall_conf=None)
            if inputs.get("cue") is not None:
                c = np.atleast_2d(inputs["cue"])
                out["recalled"] = np.zeros_like(c)
                out["recall_conf"] = np.zeros(len(c))
            return out

        # --- latent state of this trial ---
        if self._new_trial:
            ctx = np.asarray(inputs.get("context", np.zeros(0)), dtype=float).ravel()
            self.probs = self._infer(ctx)
            c = np.zeros(self.n_contexts)
            c[: min(ctx.size, self.n_contexts)] = ctx[: self.n_contexts]
            self._ctx = c
            self._trial = dict(t=self.clock, probs=self.probs, ctx=ctx, reward=0.0,
                               rewarded=False, delta_reward=0.0, min_delta=0.0,
                               cue_seen=False)
            self._new_trial = False
        if csc.any():
            self._trial["cue_seen"] = True
        rew = float(inputs.get("outcome", 0.0) or 0.0)
        self._reward_now = rew
        self._av_err = float(inputs.get("aversive_error", 0.0) or 0.0)
        if rew > 0:
            self._trial["reward"] = max(self._trial["reward"], rew)
        p = np.zeros(self.max_states)
        p[: len(self.probs)] = self.probs
        conj = np.outer(p, csc).ravel()

        # --- place cells ---
        if inputs.get("grid") is not None:
            g = np.asarray(inputs["grid"], dtype=float)
            gn = self._grid_in(g)
            if (self.n_recruited < self.n_place and
                    (self.n_recruited == 0 or self.rng.random() < self.plateau_prob
                     or (self.Wp @ gn).max() < self.novelty_threshold)):
                self.Wp[self.n_recruited] = gn          # plateau: one-shot field
                self.n_recruited += 1
            place = self.place_code(g)
        out["features"] = np.concatenate([a * csc, b * conj, place])
        out["place"] = place
        out["state_probs"] = self.probs
        out["context_rep"] = np.outer(p, self._ctx).ravel()
        if inputs.get("cortisol") is not None:
            cort = max(0.0, float(inputs["cortisol"]))
            out["hpa_inhibition"] = self.hpa_gain * cort / (1.0 + cort)

        # --- episodic store ---
        if inputs.get("pattern") is not None:
            P = np.atleast_2d(np.asarray(inputs["pattern"], dtype=float))
            enc = inputs.get("encode", 1.0)
            etas = np.broadcast_to(np.asarray(enc, dtype=float), (len(P),))
            if np.any(etas > 0):
                self._store(P, etas)
            self._last_batch = (P, np.array(etas, dtype=float))
        # BLA activity right after an episode strengthens its trace and its
        # chance of being replayed (post-encoding modulation, McGaugh 2000):
        # it arrives one step after the episode was stored
        mod = inputs.get("modulation")
        lb = getattr(self, "_last_batch", None)
        if mod is not None and lb is not None:
            m = np.maximum(0.0, np.asarray(mod, dtype=float).ravel())
            if m.size == len(lb[0]) and np.any(m > 0):
                self._capture(lb[0], lb[1] * self.mod_gain * m)
                self._last_batch = None
        if inputs.get("cue") is not None:
            c = np.atleast_2d(np.asarray(inputs["cue"], dtype=float))
            W = self.W
            out["recalled"], out["recall_conf"] = complete_b(c, W, self.mem_k)
            out["recall_weights"] = W       # drive sent back through EC
        if float(inputs.get("sleep", 0.0) or 0.0) > 0:
            hours = float(inputs.get("elapsed", 0.0) or 0.0) / 3600.0
            gain = max(0.0, 1.0 - self.ach_suppression * self._ach)
            # acetylcholine suppresses sharp-wave ripples (Vandecasteele ve
            # ark. 2014) as well as CA3 recurrent gain (Hasselmo 1999)
            n = int(self.rng.poisson(self.n_replay * gain * hours / 8.0))
            out["replay"] = self._replay(n, gain)
        return out

    def learn(self, field, dt):
        if self.lesion or self._trial is None:
            return
        delta = field.phasic("dopamine") / self.da_gain
        if getattr(self, "_reward_now", 0.0) > 0:
            self._trial["rewarded"] = True
            self._trial["delta_reward"] = delta
        self._trial["min_delta"] = min(self._trial["min_delta"], delta)
        # a predicted shock that does not come is an outcome falling short
        # of what the situation predicts, just like a missing reward
        av = getattr(self, "_av_err", 0.0)
        if av < 0:
            self._trial["min_delta"] = min(self._trial["min_delta"],
                                           av / self.aversive_gain)

    def state(self):
        return {"n_states": len(self.protos), "probs": self.probs}
