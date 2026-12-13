"""Spiking network engine.

Neurons: Izhikevich (2003) two-variable model, integrated with two 0.5 ms
half-steps per 1 ms step for stability (Izhikevich 2003, 2007).

Synapses: conductance-based with exponential decay, reversal potentials
E_exc = 0 mV and E_inh = -80 mV. Fast excitation (AMPA, 5 ms), slow
excitation (NMDA, 100 ms, voltage-dependent magnesium block; Jahr &
Stevens 1990), fast inhibition (GABA-A, 10 ms) and slow inhibition
(GABA-B, 150 ms). Each projection has its own conduction delay in ms.

Implementation: all neurons of all populations live in one set of global
arrays, and spikes are delivered event by event: when a neuron fires, the
conductance increments of its outgoing synapses are written into a ring
buffer at their arrival time (one vectorised scatter per step).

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


from typing import Dict, List, Optional

import numpy as np

E_EXC, E_INH = 0.0, -80.0
TAU = {"ampa": 5.0, "nmda": 100.0, "gaba_a": 10.0, "gaba_b": 150.0}
REV = {"ampa": E_EXC, "nmda": E_EXC, "gaba_a": E_INH, "gaba_b": E_INH}
SYN_TYPES = ["ampa", "nmda", "gaba_a", "gaba_b"]
SYN_ID = {k: i for i, k in enumerate(SYN_TYPES)}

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


class Population:
    """A group of neurons of one cell type in one region. Before the network
    is finalised it only holds parameters; afterwards its state attributes
    are views into the network's global arrays."""

    def __init__(self, name, n, cell="RS", bias=0.0, noise=2.0, region=""):
        self.name, self.n, self.cell = name, int(n), cell
        self.bias, self.noise, self.region = float(bias), float(noise), region
        self.net = None
        self.sl = None

    def _view(attr):
        def get(self):
            return getattr(self.net, attr)[self.sl]

        def set_(self, val):
            getattr(self.net, attr)[self.sl] = val
        return property(get, set_)

    v = _view("v")
    u = _view("u")
    ext = _view("ext")
    spikes = _view("spikes")
    trace = _view("trace")
    rate = _view("rate")
    bias_v = _view("bias")

    @property
    def lesioned(self):
        return bool(self.net.lesion[self.sl].all()) if self.net is not None else False

    @lesioned.setter
    def lesioned(self, val):
        self.net.lesion[self.sl] = bool(val)

    def g(self, syn):
        return self.net.g[SYN_ID[syn], self.sl]

    def __repr__(self):
        return f"Population({self.name!r}, n={self.n}, cell={self.cell!r})"


class Projection:
    """Synapses from one population to another. Weights live in the network's
    global synapse arrays; ``idx`` gives this projection's synapses there."""

    def __init__(self, pre, post, p=0.1, w=0.05, syn="ampa", delay=2, nmda_ratio=0.0,
                 plastic=None, lr=0.0, w_max=0.0, topographic=None, reference="", name=""):
        self.pre, self.post = pre, post
        self.p, self.w, self.syn, self.delay = p, w, syn, int(delay)
        self.nmda_ratio, self.plastic, self.lr = nmda_ratio, plastic, lr
        self.w_max = w_max or 3.0 * w
        self.topographic, self.reference, self.name = topographic, reference, name
        self.idx = None

    def sample(self, rng):
        npost, npre = self.post.n, self.pre.n
        if self.topographic is not None:
            mask = (rng.random((npost, npre)) < self.p) & np.asarray(self.topographic, bool)
            rows, cols = np.nonzero(mask)
        else:
            nnz = rng.binomial(npost * npre, min(self.p, 1.0))
            flat = rng.choice(npost * npre, nnz, replace=False) if nnz else np.zeros(0, int)
            rows, cols = np.divmod(flat, npre)
        vals = self.w * rng.uniform(0.5, 1.5, len(rows))
        return rows, cols, vals

    @property
    def weights(self):
        return self.net.sw[self.idx]

    def scale(self, factor):
        """Multiply this projection's weights (drugs, lesions of a pathway)."""
        self.net.sw[self.idx] *= factor

    @property
    def n_syn(self):
        return 0 if self.idx is None else len(self.idx)


class Network:
    def __init__(self, seed=0, dt=1.0):
        self.rng = np.random.default_rng(seed)
        self.dt = dt
        self.pops: Dict[str, Population] = {}
        self.projs: List[Projection] = []
        self._pending = []
        self.N = 0
        self.t = 0
        self.da_pop: Optional[Population] = None
        self.da_tonic = 1.0
        self.da_level = 0.0
        self.da_gain = 1.0        # drug/disease scaling of released dopamine
        self.da_offset = 0.0      # lasting receptor stimulation (+) or block (-) by a drug
        self.da_deadzone = 0.3
        self.tau_tonic = 10000.0  # ms; tonic level adapts slowly (Grace 1991)
        self.da_baseline = 1.0
        self.consolidate_every = 10
        self.tau_elig = 1000.0
        self.a_plus, self.a_minus = 1.0, 1.05
        self.recorders: Dict[str, list] = {}
        self.finalized = False
        self.refractory = 2.0      # ms
        self.plasticity = True     # switch learning off (e.g. while setting baseline rates)

    # ------------------------------------------------------------------ build
    def add(self, pop: Population) -> Population:
        assert not self.finalized
        pop.net = self
        pop.sl = slice(self.N, self.N + pop.n)
        pop.offset = self.N
        self.N += pop.n
        self.pops[pop.name] = pop
        return pop

    def connect(self, pre, post, **kw) -> Projection:
        assert not self.finalized
        pr = Projection(self.pops[pre], self.pops[post], name=kw.pop("name", f"{pre}->{post}"), **kw)
        pr.net = self
        rows, cols, vals = pr.sample(self.rng)
        pr.topographic = None
        self._pending.append((pr, rows + pr.post.offset, cols + pr.pre.offset, vals))
        self.projs.append(pr)
        return pr

    def finalize(self):
        N = self.N
        pops = list(self.pops.values())
        cell = lambda k: np.concatenate([np.full(p.n, CELL_TYPES[p.cell][k]) for p in pops])
        self.a, self.b, self.c, self.d = cell(0), cell(1), cell(2), cell(3)
        self.bias = np.concatenate([np.full(p.n, p.bias) for p in pops])
        self.noise = np.concatenate([np.full(p.n, p.noise) for p in pops])
        self.lesion = np.zeros(N, bool)
        # synapses (sorted by presynaptic neuron for event-driven delivery)
        posts, pres, ws, dels, typ, nm, pid = [], [], [], [], [], [], []
        for k, (pr, r, c, v) in enumerate(self._pending):
            posts.append(r); pres.append(c); ws.append(v)
            dels.append(np.full(len(r), pr.delay)); typ.append(np.full(len(r), SYN_ID[pr.syn]))
            nm.append(np.full(len(r), pr.nmda_ratio)); pid.append(np.full(len(r), k))
        cat = lambda x, dt: np.concatenate(x).astype(dt) if x else np.zeros(0, dt)
        post, pre, w = cat(posts, np.int64), cat(pres, np.int64), cat(ws, float)
        dl, ty, nr, pj = cat(dels, np.int64), cat(typ, np.int64), cat(nm, float), cat(pid, np.int64)
        order = np.lexsort((post, pre))
        self.spost, self.spre, self.sw = post[order], pre[order], w[order]
        self.sdel, self.styp, self.snmda, self.sproj = dl[order], ty[order], nr[order], pj[order]
        self.pre_ptr = np.searchsorted(self.spre, np.arange(N + 1))
        for k, pr in enumerate(self.projs):
            pr.idx = np.flatnonzero(self.sproj == k)
        self._pending = []
        self.D = int(self.sdel.max()) + 1 if len(self.sdel) else 2
        self.buf = np.zeros((self.D, len(SYN_TYPES), N))
        # plasticity
        lr = np.array([pr.lr for pr in self.projs] + [0.0])
        sign = np.array([{"d1": 1.0, "d2": -1.0, "hebb": 1.0}.get(pr.plastic, 0.0) for pr in self.projs] + [0.0])
        hebb = np.array([pr.plastic == "hebb" for pr in self.projs] + [False])
        wmax = np.array([pr.w_max for pr in self.projs] + [0.0])
        plast = np.flatnonzero(sign[self.sproj] != 0.0)
        self.pl = plast                                   # indices into synapse arrays
        self.pl_lr = lr[self.sproj[plast]] * sign[self.sproj[plast]]
        self.pl_hebb = hebb[self.sproj[plast]]
        self.pl_wmax = wmax[self.sproj[plast]]
        self.pl_pre, self.pl_post = self.spre[plast], self.spost[plast]
        self.elig = np.zeros(len(plast))
        o = np.argsort(self.pl_post, kind="stable")
        self.pl_by_post, self.pl_post_ptr = o, np.searchsorted(self.pl_post[o], np.arange(N + 1))
        self.pl_pre_ptr = np.searchsorted(self.pl_pre, np.arange(N + 1))   # pl sorted by pre already
        self.finalized = True
        self.reset()

    def reset(self):
        N = self.N
        self.v = self.c + self.rng.uniform(0, 10, N)
        self.u = self.b * self.v
        self.g = np.zeros((len(SYN_TYPES), N))
        self.buf[:] = 0.0
        self.spikes = np.zeros(N, bool)
        self.ext = np.zeros(N)
        self.trace = np.zeros(N)
        self.rate = np.zeros(N)
        self.refr = np.zeros(N)
        self.elig[:] = 0.0
        self.da_level = self.da_tonic
        self.da_baseline = self.da_tonic

    # ---------------------------------------------------------------- dynamics
    def step(self):
        dt = self.dt
        slot = self.t % self.D
        g = self.g
        g += self.buf[slot]
        self.buf[slot] = 0.0
        v = self.v
        I = self.bias + self.ext + self.noise * self.rng.standard_normal(self.N)
        mg = 1.0 / (1.0 + np.exp(-0.062 * v) * (1.0 / 3.57))
        gE = g[0] + g[1] * mg
        gI = g[2] + g[3]
        # synaptic conductances are integrated semi-implicitly, which stays
        # stable however large they get (explicit Euler overshoots the
        # reversal potential and fires spurious spikes)
        Isyn = gE * E_EXC + gI * E_INH
        G = gE + gI
        off = self.lesion | (self.refr > 0)   # lesioned, or absolute refractory period
        I[off] = -50.0
        Isyn[off] = 0.0
        G[off] = 0.0
        h = 0.5 * dt
        for _ in range(2):
            v = (v + h * (0.04 * v * v + 5.0 * v + 140.0 - self.u + I + Isyn)) / (1.0 + h * G)
            np.minimum(v, 35.0, out=v)
        self.u += dt * self.a * (self.b * v - self.u)
        s = v >= 30.0
        v[s] = self.c[s]
        self.u[s] += self.d[s]
        self.v = v
        self.spikes = s
        self.refr -= dt
        self.refr[s] = self.refractory
        g *= self._decay
        self.trace *= self._tr_decay
        self.trace[s] += 1.0
        self.rate += (s * (1000.0 / dt) - self.rate) * (dt / 50.0)
        self.ext[:] = 0.0
        fired = np.flatnonzero(s)
        if len(fired):
            self._deliver(fired)
            if len(self.pl) and self.plasticity:
                self._stdp(fired)
        if self.da_pop is not None:
            r = s[self.da_pop.sl].mean() * 1000.0 / dt
            self.da_level += (r - self.da_level) * (dt / 20.0)
            self.da_baseline += (r - self.da_baseline) * (dt / self.tau_tonic)
        if len(self.pl) and self.plasticity and self.t % self.consolidate_every == 0:
            self._consolidate()
        for name, rec in self.recorders.items():
            rec.append(np.flatnonzero(s[self.pops[name].sl]))
        self.t += 1

    @property
    def _decay(self):
        if not hasattr(self, "_dec"):
            self._dec = np.exp(-self.dt / np.array([TAU[k] for k in SYN_TYPES]))[:, None]
            self._trd = np.exp(-self.dt / 20.0)
        return self._dec

    @property
    def _tr_decay(self):
        return self._trd

    def _syn_of(self, ptr, neurons):
        starts, ends = ptr[neurons], ptr[neurons + 1]
        lens = ends - starts
        tot = int(lens.sum())
        if not tot:
            return np.zeros(0, np.int64)
        rep = np.repeat(starts - np.concatenate(([0], np.cumsum(lens)[:-1])), lens)
        return np.arange(tot) + rep

    def _deliver(self, fired):
        k = self._syn_of(self.pre_ptr, fired)
        if not len(k):
            return
        slot = (self.t + self.sdel[k]) % self.D
        flat = (slot * len(SYN_TYPES) + self.styp[k]) * self.N + self.spost[k]
        np.add.at(self.buf.reshape(-1), flat, self.sw[k])
        nk = k[self.snmda[k] > 0]
        if len(nk):
            slot = (self.t + self.sdel[nk]) % self.D
            flat = (slot * len(SYN_TYPES) + SYN_ID["nmda"]) * self.N + self.spost[nk]
            np.add.at(self.buf.reshape(-1), flat, self.sw[nk] * self.snmda[nk])

    def _stdp(self, fired):
        # post spike: potentiation from presynaptic traces
        kk = self.pl_by_post[self._syn_of(self.pl_post_ptr, fired)]
        if len(kk):
            self.elig[kk] += self.a_plus * self.trace[self.pl_pre[kk]]
        # pre spike: depression from postsynaptic traces
        kk = self._syn_of(self.pl_pre_ptr, fired)
        if len(kk):
            self.elig[kk] -= self.a_minus * self.trace[self.pl_post[kk]]

    def _consolidate(self):
        every = self.consolidate_every
        da = self.dopamine()
        mod = np.where(self.pl_hebb, 1.0, da)
        w = self.sw[self.pl] + self.pl_lr * mod * self.elig * every
        np.clip(w, 0.0, self.pl_wmax, out=w)
        self.sw[self.pl] = w
        self.elig *= np.exp(-every / self.tau_elig)

    def dopamine(self):
        """Phasic dopamine signal seen by striatal receptors: deviation of
        the dopamine population rate from its slowly adapting tonic level,
        in units of that level, with a small dead zone for chance
        fluctuations. ``da_gain`` scales phasic release (drugs, disease) and
        ``da_offset`` adds a drug's lasting receptor stimulation (positive,
        e.g. L-DOPA or an agonist) or block (negative, an antagonist)."""
        if self.da_pop is None:
            return 0.0
        x = (self.da_level - self.da_baseline) / max(self.da_baseline, 0.5)
        x = np.sign(x) * max(abs(x) - self.da_deadzone, 0.0)
        return self.da_gain * x + self.da_offset

    def run(self, ms, inputs=None):
        """inputs: dict pop -> current (scalar or array) applied every step."""
        for _ in range(int(round(ms / self.dt))):
            if inputs:
                for k, val in inputs.items():
                    self.pops[k].ext += val
            self.step()

    def record(self, *names):
        for n in names:
            self.recorders[n] = []

    def n_neurons(self):
        return self.N

    def n_synapses(self):
        return int(len(self.sw)) if self.finalized else sum(len(r) for _, r, _, _ in self._pending)

    def proj(self, name) -> Projection:
        for pr in self.projs:
            if pr.name == name:
                return pr
        raise KeyError(name)
