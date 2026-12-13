"""Spiking network engine.

Neurons: Izhikevich (2003) two-variable model, integrated with two 0.5 ms
half-steps per 1 ms step for stability (Izhikevich 2003, 2007).

Synapses: conductance-based with exponential decay, reversal potentials
E_exc = 0 mV and E_inh = -80 mV. Fast excitation (AMPA, 5 ms), slow
excitation (NMDA, 100 ms, voltage-dependent magnesium block; Jahr &
Stevens 1990), fast inhibition (GABA-A, 10 ms) and slow inhibition
(GABA-B, 150 ms). Each projection has its own conduction delay in ms.

Plasticity: dopamine-modulated spike-timing-dependent plasticity with a
synaptic eligibility trace (Izhikevich 2007, "Solving the distal reward
problem"; Frémaux & Gerstner 2016): pre-before-post pairings write a
positive trace, post-before-pre a negative one, the trace decays over about
a second, and the weight changes only when dopamine deviates from its tonic
level. D1-receptor synapses learn in the direction of dopamine, D2-receptor
synapses in the opposite direction (Shen et al. 2008).

Units: time in ms, membrane potential in mV, conductances dimensionless
(an excitatory conductance of 0.1 at -65 mV gives the 6.5 input units of
Izhikevich's model).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np
import scipy.sparse as sp

E_EXC, E_INH = 0.0, -80.0
TAU = {"ampa": 5.0, "nmda": 100.0, "gaba_a": 10.0, "gaba_b": 150.0}
REV = {"ampa": E_EXC, "nmda": E_EXC, "gaba_a": E_INH, "gaba_b": E_INH}

# (a, b, c, d) from Izhikevich 2003/2004 and 2007 (book, ch. 8)
CELL_TYPES = {
    "RS": (0.02, 0.2, -65.0, 8.0),     # regular spiking cortical pyramidal
    "IB": (0.02, 0.2, -55.0, 4.0),     # intrinsically bursting (layer 5)
    "FS": (0.10, 0.2, -65.0, 2.0),     # fast-spiking interneuron
    "LTS": (0.02, 0.25, -65.0, 2.0),   # low-threshold spiking interneuron
    "TC": (0.02, 0.25, -65.0, 0.05),   # thalamocortical relay
    "MSN": (0.02, 0.2, -80.0, 8.0),    # striatal medium spiny (deep reset)
    "DA": (0.02, 0.2, -65.0, 8.0),     # midbrain dopamine (slow pacemaker)
    "PACE": (0.10, 0.2, -65.0, 2.0),   # fast tonic pacemakers (GPe, GPi, SNr)
    "PC": (0.10, 0.26, -65.0, 2.0),    # Purkinje-like tonic firing
}


@dataclass
class Population:
    name: str
    n: int
    cell: str = "RS"
    bias: float = 0.0          # constant input (tonic drive)
    noise: float = 2.0         # s.d. of input noise per ms (background synapses)
    region: str = ""
    # state
    v: np.ndarray = field(default=None, repr=False)
    u: np.ndarray = field(default=None, repr=False)
    g: Dict[str, np.ndarray] = field(default_factory=dict, repr=False)
    spikes: np.ndarray = field(default=None, repr=False)
    ext: np.ndarray = field(default=None, repr=False)   # external current this step
    trace: np.ndarray = field(default=None, repr=False)  # STDP trace (20 ms)
    rate: np.ndarray = field(default=None, repr=False)   # smoothed rate, Hz
    lesioned: bool = False

    def __post_init__(self):
        a, b, c, d = CELL_TYPES[self.cell]
        self.a = np.full(self.n, a)
        self.b = np.full(self.n, b)
        self.c = np.full(self.n, c)
        self.d = np.full(self.n, d)
        self.reset()

    def reset(self, rng=None):
        rng = rng if rng is not None else np.random.default_rng(0)
        self.v = self.c + rng.uniform(0, 10, self.n)
        self.u = self.b * self.v
        self.g = {k: np.zeros(self.n) for k in TAU}
        self.spikes = np.zeros(self.n, dtype=bool)
        self.ext = np.zeros(self.n)
        self.trace = np.zeros(self.n)
        self.rate = np.zeros(self.n)

    def step(self, rng, dt=1.0):
        I = self.bias + self.ext
        if self.noise:
            I = I + self.noise * rng.standard_normal(self.n)
        v = self.v
        for name, gk in self.g.items():
            if name == "nmda":
                mg = 1.0 / (1.0 + np.exp(-0.062 * v) * (1.0 / 3.57))
                I = I + gk * mg * (REV[name] - v)
            else:
                I = I + gk * (REV[name] - v)
        if self.lesioned:
            I = np.full(self.n, -50.0)
        h = 0.5 * dt
        for _ in range(2):
            v = v + h * (0.04 * v * v + 5.0 * v + 140.0 - self.u + I)
            np.minimum(v, 35.0, out=v)
        self.u = self.u + dt * self.a * (self.b * v - self.u)
        s = v >= 30.0
        v[s] = self.c[s]
        self.u[s] += self.d[s]
        self.v = v
        self.spikes = s
        for name, gk in self.g.items():
            gk *= np.exp(-dt / TAU[name])
        self.trace *= np.exp(-dt / 20.0)
        self.trace[s] += 1.0
        self.rate += (s * (1000.0 / dt) - self.rate) * (dt / 50.0)
        self.ext[:] = 0.0
        return s


@dataclass
class Projection:
    """Sparse synaptic connections pre -> post."""
    pre: Population
    post: Population
    p: float = 0.1             # connection probability
    w: float = 0.05            # mean conductance increment per spike
    syn: str = "ampa"
    delay: int = 2             # ms
    nmda_ratio: float = 0.0    # extra NMDA conductance (fraction of w)
    plastic: Optional[str] = None  # None, "d1" (learns with dopamine), "d2" (against)
    lr: float = 0.0
    w_max: float = 0.0
    topographic: Optional[np.ndarray] = None  # optional (n_post, n_pre) mask
    reference: str = ""
    name: str = ""

    def build(self, rng):
        npost, npre = self.post.n, self.pre.n
        if self.topographic is not None:
            mask = (rng.random((npost, npre)) < self.p) & self.topographic.astype(bool)
            rows, cols = np.nonzero(mask)
        else:
            nnz = rng.binomial(npost * npre, min(self.p, 1.0))
            flat = rng.choice(npost * npre, nnz, replace=False) if nnz else np.zeros(0, int)
            rows, cols = np.divmod(flat, npre)
        vals = self.w * rng.uniform(0.5, 1.5, len(rows))
        self.W = sp.csr_matrix((vals, (rows, cols)), shape=(npost, npre))
        self.W.sort_indices()
        self.Wt = None
        if self.plastic:
            if not self.w_max:
                self.w_max = 3.0 * self.w
            self.elig = np.zeros(self.W.nnz)
            self._rows = np.repeat(np.arange(npost), np.diff(self.W.indptr))
            self._cols = self.W.indices.copy()
            order = np.argsort(self._cols, kind="stable")
            self._by_pre = order
            self._pre_ptr = np.searchsorted(self._cols[order], np.arange(npre + 1))
        else:
            self.Wt = self.W.T.tocsr()
        self.w0 = self.W.data.copy()

    def transmit(self, pre_spikes):
        idx = np.flatnonzero(pre_spikes)
        if not len(idx):
            return
        if self.Wt is not None:
            inc = np.asarray(self.Wt[idx].sum(axis=0)).ravel()
        else:
            inc = np.asarray(self.W[:, idx].sum(axis=1)).ravel()
        self.post.g[self.syn] += inc
        if self.nmda_ratio:
            self.post.g["nmda"] += self.nmda_ratio * inc

    def stdp(self, pre_spikes, a_plus=1.0, a_minus=1.05):
        """Write eligibility from spike pairings (nearest-trace STDP)."""
        post_idx = np.flatnonzero(self.post.spikes)
        if len(post_idx):
            ptr = self.W.indptr
            for i in post_idx:
                sl = slice(ptr[i], ptr[i + 1])
                self.elig[sl] += a_plus * self.pre.trace[self._cols[sl]]
        pre_idx = np.flatnonzero(pre_spikes)
        if len(pre_idx):
            for j in pre_idx:
                k = self._by_pre[self._pre_ptr[j]:self._pre_ptr[j + 1]]
                self.elig[k] -= a_minus * self.post.trace[self._rows[k]]

    def consolidate(self, da, every, tau_e=1000.0):
        """Turn eligibility into weight change with the dopamine signal
        (da: deviation of dopamine from tonic, in units of tonic level)."""
        sign = 1.0 if self.plastic == "d1" else -1.0
        if self.plastic == "hebb":
            sign, da = 1.0, 1.0
        dw = self.lr * sign * da * self.elig * every
        d = self.W.data + dw
        np.clip(d, 0.0, self.w_max, out=d)
        self.W.data[:] = d
        self.elig *= np.exp(-every / tau_e)


class Network:
    def __init__(self, seed=0, dt=1.0):
        self.rng = np.random.default_rng(seed)
        self.dt = dt
        self.pops: Dict[str, Population] = {}
        self.projs: List[Projection] = []
        self.t = 0
        self.da_pop: Optional[Population] = None
        self.da_tonic = 1.0
        self.da_level = 0.0
        self.da_gain = 1.0        # drug/disease scaling of released dopamine
        self.consolidate_every = 10
        self._hist = {}
        self._max_delay = 1
        self.recorders: Dict[str, list] = {}

    def add(self, pop: Population) -> Population:
        self.pops[pop.name] = pop
        return pop

    def connect(self, pre, post, **kw) -> Projection:
        pr = Projection(self.pops[pre], self.pops[post], name=f"{pre}->{post}", **kw)
        pr.build(self.rng)
        self.projs.append(pr)
        self._max_delay = max(self._max_delay, pr.delay)
        return pr

    def finalize(self):
        D = self._max_delay + 1
        self._hist = {n: np.zeros((D, p.n), dtype=bool) for n, p in self.pops.items()}
        self._D = D
        self._plastic = [p for p in self.projs if p.plastic]

    def reset(self):
        for p in self.pops.values():
            p.reset(self.rng)
        for h in self._hist.values():
            h[:] = False
        for pr in self._plastic:
            pr.elig[:] = 0.0
        self.da_level = 0.0

    def spikes_at(self, name, delay):
        return self._hist[name][(self.t - delay) % self._D]

    def step(self):
        rng = self.rng
        for pr in self.projs:
            pr.transmit(self.spikes_at(pr.pre.name, pr.delay))
        for name, pop in self.pops.items():
            s = pop.step(rng, self.dt)
            self._hist[name][self.t % self._D] = s
        if self.da_pop is not None:
            r = self.da_pop.spikes.mean() * 1000.0 / self.dt  # population rate Hz
            self.da_level += (r - self.da_level) * (self.dt / 20.0)
        for pr in self._plastic:
            pr.stdp(self.spikes_at(pr.pre.name, pr.delay))
        if self._plastic and self.t % self.consolidate_every == 0:
            da = self.dopamine()
            for pr in self._plastic:
                pr.consolidate(da, self.consolidate_every)
        for name, rec in self.recorders.items():
            rec.append(np.flatnonzero(self.pops[name].spikes))
        self.t += 1

    def dopamine(self):
        """Dopamine deviation from tonic, in units of the tonic rate."""
        if self.da_pop is None:
            return 0.0
        return self.da_gain * (self.da_level - self.da_tonic) / max(self.da_tonic, 1e-6)

    def run(self, ms, inputs=None):
        """inputs: dict pop -> current (scalar or array) applied every step."""
        steps = int(round(ms / self.dt))
        for _ in range(steps):
            if inputs:
                for k, v in inputs.items():
                    self.pops[k].ext += v
            self.step()

    def record(self, *names):
        for n in names:
            self.recorders[n] = []

    def n_neurons(self):
        return sum(p.n for p in self.pops.values())

    def n_synapses(self):
        return sum(pr.W.nnz for pr in self.projs)
