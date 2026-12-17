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

import zlib

import numpy as np

from . import hizli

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
                 plastic=None, lr=0.0, w_max=0.0, ca_thresh=0.0, pre_thresh=0.0, topographic=None, reference="", name="",
                 elig_rule="stdp", tau_elig=1000.0, modulator="da", relax_tau=0.0, soft_bounds=False,
                 dep_u=0.0, dep_tau=200.0):
        self.pre, self.post = pre, post
        self.p, self.w, self.syn, self.delay = p, w, syn, int(delay)
        self.nmda_ratio, self.plastic, self.lr = nmda_ratio, plastic, lr
        self.ca_thresh = ca_thresh   # "coinc": postsynaptic activity needed before LTP (BCM-like)
        # "pre": how busy the presynaptic cell has to be for its spike to tag
        # the synapse. Without it a cortical cell's background firing tags a
        # synapse just as a cue does, and a modulator that arrives later then
        # strengthens every cue's synapses alike (KARARLAR #118).
        self.pre_thresh = pre_thresh
        self.w_max = w_max or 3.0 * w
        self.topographic, self.reference, self.name = topographic, reference, name
        # "stdp": eligibility from spike timing (pre before post +, post before pre -)
        # "pre": eligibility from presynaptic activity alone (simplified three-factor rule)
        self.elig_rule, self.tau_elig = elig_rule, tau_elig
        self.modulator = modulator
        # slow return of plastic weights toward their starting value (synaptic
        # homeostasis); 0 = off
        self.relax_tau = relax_tau
        # soft bounds: potentiation shrinks near w_max, depression near 0
        # (van Rossum et al. 2000); stops a strong synapse running away
        self.soft_bounds = soft_bounds
        # Short-term depression: each spike uses up a fraction ``dep_u`` of the
        # synapse's resources, which come back with ``dep_tau``. A synapse like
        # this passes on a change in the presynaptic rate but not its level,
        # because a steady train settles at a reduced strength while a sudden
        # rise arrives before the resources fall (Abbott, Varela, Sen & Nelson
        # 1997; Tsodyks & Markram 1997). dep_u = 0 leaves delivery untouched.
        self.dep_u, self.dep_tau = dep_u, dep_tau
        self.idx = None

    def sample(self, rng):
        npost, npre = self.post.n, self.pre.n
        if self.topographic is not None:
            mask = (rng.random((npost, npre)) < self.p) & np.asarray(self.topographic, bool)
            rows, cols = np.nonzero(mask)
        else:
            # fixed in-degree: every target neuron gets the same number of
            # inputs from this source, so that channels built alike are alike
            # (random in-degree made one action channel win almost always)
            k = int(round(min(self.p, 1.0) * npre))
            if k == 0:
                k = 1 if rng.random() < self.p * npre else 0
            if k:
                cols = np.argsort(rng.random((npost, npre)), axis=1)[:, :k].ravel()
                rows = np.repeat(np.arange(npost), k)
            else:
                rows = cols = np.zeros(0, int)
        vals = self.w * rng.uniform(0.75, 1.25, len(rows))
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


class Modulator:
    """A neuromodulator read from its source nucleus: dopamine (VTA/SNc),
    noradrenaline (locus coeruleus), serotonin (raphe), acetylcholine (basal
    forebrain). Its phasic signal gates synaptic learning (third factor)."""

    def __init__(self, name, pop, tonic, deadzone=0.3, tau_tonic=10000.0, cap=5.0,
                 dip_gain=1.0, tau_level=20.0, deadzone_dip=None, tau_dip=None):
        self.name, self.pop, self.tonic = name, pop, float(tonic)
        self.deadzone, self.tau_tonic, self.cap = deadzone, tau_tonic, cap
        # Low-affinity D1 receptors are reached only by bursts, high-affinity
        # D2 receptors also sense small pauses (Dreyer et al. 2010): the dead
        # zone for dips can be smaller than for bursts.
        self.deadzone_dip = deadzone if deadzone_dip is None else deadzone_dip
        # A pause in firing can only fall to zero, so a dip is small in Hz but
        # large for high-affinity D2 receptors (Dreyer et al. 2010): dips are
        # weighted by dip_gain.
        self.dip_gain = dip_gain
        # released dopamine is cleared by reuptake over ~100-200 ms in the
        # striatum (Garris et al. 1994), so the signal read by synapses is a
        # filtered version of the firing rate
        self.tau_level = tau_level
        # high-affinity D2 receptors unbind slowly, so a dip is read through a
        # slower filter: the short pause after a burst (after-hyperpolarisation)
        # does not register, a longer pause (an omitted reward) does
        self.tau_dip = tau_level if tau_dip is None else tau_dip
        self.gain, self.offset = 1.0, 0.0
        self.reset()

    def reset(self):
        self.level = self.tonic
        self.level_dip = self.tonic
        self.baseline = self.tonic

    def update(self, spikes, dt):
        r = spikes[self.pop.sl].mean() * 1000.0 / dt
        self.level += (r - self.level) * (dt / self.tau_level)
        self.level_dip += (r - self.level_dip) * (dt / self.tau_dip)
        self.baseline += (r - self.baseline) * (dt / self.tau_tonic)

    def signal(self):
        """Phasic deviation from the slowly adapting tonic level, in units of
        that level, with a dead zone for chance fluctuations. ``gain`` scales
        phasic release (drugs, disease); ``offset`` adds a drug's lasting
        receptor stimulation (+, agonist) or block (-, antagonist)."""
        x = (self.level - self.baseline) / self.tonic
        xd = (self.level_dip - self.baseline) / self.tonic
        if x > self.deadzone:
            x = min(x - self.deadzone, self.cap)
        elif xd < -self.deadzone_dip:
            x = -min(-xd - self.deadzone_dip, self.cap) * self.dip_gain
        else:
            x = 0.0
        return self.gain * x + self.offset


class Network:
    def __init__(self, seed=0, dt=1.0, fan_scale=1.0):
        # Every population and projection draws from its own random stream,
        # derived from the network seed and its own name, so adding or
        # removing one part leaves every other part's wiring, initial state and
        # noise unchanged (KARARLAR #81). ``rng`` remains for task-level draws.
        self.seed = int(seed)
        self.rng = np.random.default_rng(seed)
        self._stream_names = {}
        self.dt = dt
        # When every population is ``fan_scale`` times larger, every neuron
        # gets ``fan_scale`` times more inputs (connection probabilities stay
        # the same). Weights, their ceilings and learning rates are divided by
        # the same factor so the mean input per neuron, and the relative size
        # of each learning step, stay as tuned (KARARLAR #83).
        self.fan_scale = float(fan_scale)
        self.pops: Dict[str, Population] = {}
        self.projs: List[Projection] = []
        self._pending = []
        self.N = 0
        self.t = 0
        self.modulators: Dict[str, Modulator] = {}
        # A neuromodulator can also change how easily a population fires, not
        # only how its synapses learn: noradrenaline raises cortical
        # excitability for as long as it is released (Foote & Morrison 1987;
        # Berridge & Waterhouse 2003). Each entry is (modulator, slice, gain)
        # and an empty list leaves ``step`` bit for bit as it was.
        self.mod_drive: List[tuple] = []
        self._has_dep = False
        self.consolidate_every = 10
        self.tau_elig = 1000.0
        self.a_plus, self.a_minus = 1.0, 1.05
        self.recorders: Dict[str, list] = {}
        self.finalized = False
        self.refractory = 2.0      # ms
        self.pre_lag = 100         # ms, see _pre_rule_due
        self.plasticity = True     # switch learning off (e.g. while setting baseline rates)

    # ------------------------------------------------------------------ build
    def stream(self, kind: str, name: str):
        """A random generator owned by one named part of the network."""
        key = f"{kind}:{name}"
        k = self._stream_names.get(key, 0)
        self._stream_names[key] = k + 1
        tag = key if k == 0 else f"{key}#{k}"      # a second projection with the same name gets its own stream
        return np.random.default_rng([self.seed % (1 << 63), zlib.crc32(tag.encode("utf-8"))])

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
        f = self.fan_scale
        het = 0.0
        if f != 1.0 and kw.get("topographic") is None:
            # fixed in-degree is rounded, so the true growth of the number of
            # inputs can differ from the scale (1.8 inputs -> 2, 5.4 -> 5):
            # divide by the true ratio so the mean input stays exactly as tuned
            pp = min(kw.get("p", 0.1), 1.0)
            k1 = int(round(pp * round(self.pops[pre].n / f)))
            ks = int(round(pp * self.pops[pre].n))
            if k1 > 0 and ks > 0:
                f = ks / k1
                het = np.sqrt(max(1.0 / k1 - 1.0 / ks, 0.0))
        if f != 1.0:
            w = kw.get("w", 0.05)
            kw["w_max"] = (kw.get("w_max") or 3.0 * w) / f
            kw["w"] = w / f
            kw["lr"] = kw.get("lr", 0.0) / f
        # ``pre_sel`` keeps only the synapses whose presynaptic cell is in the
        # given set, so one projection can leave a population's other cells
        # alone (used for the time-cell bins of the shock-due moment). The
        # sample is drawn as always and then filtered, so no other
        # projection's wiring changes.
        pre_sel = kw.pop("pre_sel", None)
        # ``post_sel`` is its mirror on the target side: one projection can
        # reach part of a population's cells only, so a cue can have its own
        # fear cells inside a shared nucleus. Filtered the same way, after the
        # sample, so no other projection's wiring changes.
        post_sel = kw.pop("post_sel", None)
        pr = Projection(self.pops[pre], self.pops[post], name=kw.pop("name", f"{pre}->{post}"), **kw)
        pr.net = self
        rows, cols, vals = pr.sample(self.stream("proj", pr.name))
        if pre_sel is not None:
            keep = np.isin(cols, np.asarray(pre_sel))
            rows, cols, vals = rows[keep], cols[keep], vals[keep]
        if post_sel is not None:
            keep = np.isin(rows, np.asarray(post_sel))
            rows, cols, vals = rows[keep], cols[keep], vals[keep]
        if het > 0 and len(rows):
            # With k random inputs a neuron's summed input differs from its
            # neighbours' by about 1/sqrt(k) (which inputs it happened to get);
            # with s*k weaker inputs that spread shrinks, every neuron sees the
            # average and plasticity moves all of them at once (KARARLAR #86).
            # A per-neuron gain gives the lost spread back, mean 1.
            g = self.stream("hetero", pr.name).standard_normal(pr.post.n)
            g = np.exp(het * g - 0.5 * het * het)
            vals = vals * g[rows]
        pr.topographic = None
        self._pending.append((pr, rows + pr.post.offset, cols + pr.pre.offset, vals))
        self.projs.append(pr)
        return pr

    def rescale_projection(self, pr, w=1.0, lr=1.0, delay=None):
        """Change a projection of a built network in place, keeping what it
        has learned: weights, bounds and resting weights are multiplied by
        ``w`` (so learned differences between synapses stay), the learning
        rate by ``lr``; ``delay`` sets a new conduction delay (only shorter
        or equal to the longest delay already in the network). Used to let
        one brain grow older (H3, KARARLAR #87)."""
        idx = pr.idx
        if w != 1.0:
            self.sw[idx] *= w
            pr.w *= w
            pr.w_max *= w
        if len(self.pl):
            m = np.isin(self.pl, idx)
            if w != 1.0:
                self.pl_wmax[m] *= w
                self.pl_w0[m] *= w
            if lr != 1.0:
                self.pl_lr[m] *= lr
        if lr != 1.0:
            pr.lr *= lr
        if delay is not None:
            delay = int(min(max(1, delay), self.D - 1))
            self.sdel[idx] = delay
            pr.delay = delay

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
        depu = np.array([getattr(pr, "dep_u", 0.0) for pr in self.projs] + [0.0])
        deptau = np.array([getattr(pr, "dep_tau", 200.0) for pr in self.projs] + [200.0])
        self.dep_idx = np.flatnonzero(depu[self.sproj] > 0.0)
        self._has_dep = len(self.dep_idx) > 0
        self.sres = np.ones(len(self.sw))          # 1.0 = rested
        # what a spike leaves behind, 1.0 where the synapse does not depress,
        # and how much of the gap closes each millisecond
        self._keep_of = 1.0 - depu[self.sproj]
        self.dep_rec = 1.0 / deptau[self.sproj[self.dep_idx]] if self._has_dep else np.zeros(0)
        self.D = int(self.sdel.max()) + 1 if len(self.sdel) else 2
        self.buf = np.zeros((self.D, len(SYN_TYPES), N))
        # plasticity
        lr = np.array([pr.lr for pr in self.projs] + [0.0])
        sign = np.array([{"d1": 1.0, "d2": -1.0, "hebb": 1.0}.get(pr.plastic, 0.0) for pr in self.projs] + [0.0])
        hebb = np.array([pr.plastic == "hebb" for pr in self.projs] + [False])
        wmax = np.array([pr.w_max for pr in self.projs] + [0.0])
        prerule = np.array([pr.elig_rule == "pre" for pr in self.projs] + [False])
        nodep = np.array([pr.elig_rule == "coinc" for pr in self.projs] + [False])
        soft = np.array([bool(getattr(pr, "soft_bounds", False)) for pr in self.projs] + [False])
        cath = np.array([getattr(pr, "ca_thresh", 0.0) for pr in self.projs] + [0.0])
        prethr = np.array([getattr(pr, "pre_thresh", 0.0) for pr in self.projs] + [0.0])
        tau_e = np.array([pr.tau_elig for pr in self.projs] + [1000.0])
        relax = np.array([self.consolidate_every / pr.relax_tau if pr.relax_tau else 0.0
                          for pr in self.projs] + [0.0])
        self.mod_names = sorted({pr.modulator for pr in self.projs if pr.plastic})
        modi = np.array([self.mod_names.index(pr.modulator) if pr.plastic else 0 for pr in self.projs] + [0])
        plast = np.flatnonzero(sign[self.sproj] != 0.0)
        self.pl = plast                                   # indices into synapse arrays
        self.pl_lr = lr[self.sproj[plast]] * sign[self.sproj[plast]]
        self.pl_hebb = hebb[self.sproj[plast]]
        self.pl_wmax = wmax[self.sproj[plast]]
        self.pl_pre, self.pl_post = self.spre[plast], self.spost[plast]
        self.pl_prerule = prerule[self.sproj[plast]]
        self.pl_nodep = nodep[self.sproj[plast]]
        self.pl_soft = soft[self.sproj[plast]]
        self.pl_cath = cath[self.sproj[plast]]
        self.pl_prethr = prethr[self.sproj[plast]]
        self._any_prethr = bool((self.pl_prethr > 0.0).any())
        self.pl_mod = modi[self.sproj[plast]]
        self.pl_relax = relax[self.sproj[plast]]
        # Synapses pulled back toward their starting weight move even while idle,
        # but only while they are actually away from that weight.
        self.pl_rx = np.flatnonzero(self.pl_relax != 0.0)
        self.pl_rx_flag = np.zeros(len(plast), bool)
        self.pl_rx_flag[self.pl_rx] = True
        self._rx_live = np.zeros(0, dtype=np.int64)
        self._rx_in = np.zeros(len(plast), bool)
        self.pl_w0 = self.sw[plast].copy()
        self.pl_decay = np.exp(-self.consolidate_every / tau_e[self.sproj[plast]])
        self.elig = np.zeros(len(plast))
        o = np.argsort(self.pl_post, kind="stable")
        self.pl_by_post, self.pl_post_ptr = o, np.searchsorted(self.pl_post[o], np.arange(N + 1))
        self.pl_pre_ptr = np.searchsorted(self.pl_pre, np.arange(N + 1))   # pl sorted by pre already
        # The compiled kernel if there is one, the NumPy path otherwise. Read
        # once, so a run cannot change paths half way through.
        self._hizli = hizli.hazir()
        self._taze = np.empty(len(plast), np.int64)   # scratch for the compiled update
        self._init_rng = {p.name: self.stream("init", p.name) for p in self.pops.values()}
        self._noise_rng = {p.name: self.stream("noise", p.name) for p in self.pops.values()}
        self._noise_block = 500
        self._noise_buf = np.zeros((self._noise_block, N))
        self._noise_i = self._noise_block
        self.finalized = True
        self.reset()

    def reset(self):
        N = self.N
        self.v = self.c.copy()
        for p in self.pops.values():
            self.v[p.sl] += self._init_rng[p.name].uniform(0, 10, p.n)
        self.u = self.b * self.v
        self.g = np.zeros((len(SYN_TYPES), N))
        self.buf[:] = 0.0
        self.spikes = np.zeros(N, bool)
        self.ext = np.zeros(N)
        self.trace = np.zeros(N)
        self.ca = np.zeros(N)
        self._ca_decay = np.exp(-self.dt / 100.0)
        self.rate = np.zeros(N)
        self.refr = np.zeros(N)
        self._pre_hist = [None] * self.pre_lag
        self.elig[:] = 0.0
        for m in self.modulators.values():
            m.reset()

    # ---------------------------------------------------------------- dynamics
    def step(self):
        dt = self.dt
        slot = self.t % self.D
        g = self.g
        g += self.buf[slot]
        self.buf[slot] = 0.0
        v = self.v
        if self._noise_i >= self._noise_block:      # refill per population, in blocks (cheap)
            for p in self.pops.values():
                self._noise_buf[:, p.sl] = self._noise_rng[p.name].standard_normal((self._noise_block, p.n))
            self._noise_i = 0
        nb = self._noise_buf[self._noise_i]
        self._noise_i += 1
        if self._hizli and not self.mod_drive:
            # Everything each neuron does on its own, in one pass of compiled
            # code instead of a dozen passes over the arrays: the same
            # arithmetic in the same order, bit for bit (mozaik/bio/hizli.py,
            # KARARLAR #127). The NumPy branch below is what it mirrors, and
            # the one the brain falls back to with no compiler on the machine.
            s8 = np.empty(self.N, np.uint8)
            hizli.adim(v, self.u, g, np.exp(-0.062 * v), self.bias, self.ext,
                       self.noise, nb, self.lesion.view(np.uint8), self.refr,
                       self.trace, self.rate, self.a, self.b, self.c, self.d,
                       self._decay5, s8, dt, float(self.refractory))
            s = s8.view(bool)
            self.v = v
            self.spikes = s
            self._sonra(s, dt)
            return
        I = self.bias + self.ext + self.noise * nb
        if self.mod_drive:
            for name, sl, gain in self.mod_drive:
                m = self.modulators.get(name)
                if m is not None:
                    I[sl] += gain * m.signal()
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
        self._sonra(s, dt)

    def _sonra(self, s, dt):
        """The rest of the step: synapses, plasticity, modulators, recorders.

        Split out of :meth:`step` because the two paths above it, compiled and
        NumPy, both end here; nothing in it is per-neuron arithmetic.
        """
        if self._has_dep:                          # resources come back
            d = self.dep_idx
            self.sres[d] += (1.0 - self.sres[d]) * self.dep_rec
        fired = np.flatnonzero(s)
        if len(self.pl) and self.plasticity:
            self._pre_rule_due()
        if len(fired):
            self._deliver(fired)
            if len(self.pl) and self.plasticity:
                self._stdp(fired)
        # slow postsynaptic activity trace (calcium / up-state proxy, 100 ms),
        # read by the "coinc" rule before this step's spikes are added
        self.ca *= self._ca_decay
        self.ca[s] += 1.0
        for m in self.modulators.values():
            m.update(s, dt)
        if len(self.pl) and self.plasticity and self.t % self.consolidate_every == 0:
            self._consolidate()
        for name, rec in self.recorders.items():
            rec.append(np.flatnonzero(s[self.pops[name].sl]))
        self.t += 1

    @property
    def _decay5(self):
        """The four synaptic decay factors and the spike trace's, in one array.

        The compiled step wants them contiguous and in one place; NumPy reads
        them as ``_decay`` and ``_tr_decay``, which are the same numbers.
        """
        if not hasattr(self, "_dec5"):
            self._dec5 = np.append(self._decay.ravel(), self._tr_decay)
        return self._dec5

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
        w = self.sw[k]
        if self._has_dep:
            # a depressing synapse delivers what is left of its resources, then
            # uses up its share of them; a rested synapse has sres == 1.0, so
            # a network with no such synapse never reaches this branch
            w = w * self.sres[k]
        slot = (self.t + self.sdel[k]) % self.D
        flat = (slot * len(SYN_TYPES) + self.styp[k]) * self.N + self.spost[k]
        np.add.at(self.buf.reshape(-1), flat, w)
        nk = self.snmda[k] > 0
        if nk.any():
            kk = k[nk]
            slot = (self.t + self.sdel[kk]) % self.D
            flat = (slot * len(SYN_TYPES) + SYN_ID["nmda"]) * self.N + self.spost[kk]
            np.add.at(self.buf.reshape(-1), flat, w[nk] * self.snmda[kk])
        if self._has_dep:
            self.sres[k] *= self._keep_of[k]

    def _pre_rule_due(self):
        """Presynaptic-rule eligibility arrives ``pre_lag`` ms after the
        spike, so a synapse is credited for dopamine that follows its
        activity, not for the dopamine change its own activity causes
        (a temporal-difference ordering; Frémaux & Gerstner 2016)."""
        slot = self.t % self.pre_lag
        kk = self._pre_hist[slot]
        if kk is not None:
            self.elig[kk] += 1.0
            self._pre_hist[slot] = None

    def _stdp(self, fired):
        # post spike: potentiation from presynaptic traces
        kk = self.pl_by_post[self._syn_of(self.pl_post_ptr, fired)]
        if len(kk):
            kk = kk[~self.pl_prerule[kk]]
            inc = self.a_plus * self.trace[self.pl_pre[kk]]
            nd = self.pl_nodep[kk]
            if nd.any():
                # "coinc": LTP needs input AND recent postsynaptic firing
                # (an up-state / burst, as in the triplet rule of Pfister &
                # Gerstner 2006); single background spikes count little
                k3 = kk[nd]
                inc[nd] *= np.maximum(self.ca[self.pl_post[k3]] - self.pl_cath[k3], 0.0)
            self.elig[kk] += inc
        # pre spike: depression from postsynaptic traces ("pre" rule: +1)
        kk = self._syn_of(self.pl_pre_ptr, fired)
        if len(kk):
            pr = self.pl_prerule[kk]
            if pr.any():
                k1 = kk[pr]
                if self._any_prethr:
                    # a spike tags its synapse only while the presynaptic cell
                    # is busy, so background firing leaves no tag
                    thr = self.pl_prethr[k1]
                    k1 = k1[(thr <= 0.0) | (self.ca[self.pl_pre[k1]] > thr)]
                if len(k1):
                    self._pre_hist[self.t % self.pre_lag] = k1
            k2 = kk[~(pr | self.pl_nodep[kk])]
            self.elig[k2] -= self.a_minus * self.trace[self.pl_post[k2]]

    def _consolidate(self):
        # Only two kinds of plastic synapse can move: one whose eligibility is
        # not zero, and one that is pulled back toward its starting weight.
        # Every other one would compute w + 0 + 0 and then clip a weight already
        # inside its bounds, so leaving it out changes no bit and saves most of
        # the work: at a typical step about a tenth of the plastic synapses are
        # eligible. The weights start inside their bounds and every update
        # clips, so the skipped ones need no clipping (KARARLAR #117).
        every = self.consolidate_every
        sig = np.array([self.modulators[n].signal() if n in self.modulators else 0.0
                        for n in self.mod_names])
        if self._hizli:
            # The same update in one compiled walk over the plastic synapses:
            # no search for the eligible ones, no gathers, no temporaries.
            # Bit for bit the NumPy branch below (mozaik/bio/hizli.py).
            nt = hizli.pekistir(
                self.pl, self.pl_lr, self.pl_hebb.view(np.uint8), self.pl_mod,
                sig, self.elig, self.pl_wmax, self.pl_soft.view(np.uint8),
                self.pl_relax, self.pl_w0, self.pl_rx_flag.view(np.uint8),
                self._rx_in.view(np.uint8), self._taze, self.sw, float(every))
            if nt:
                self._rx_live = np.concatenate((self._rx_live, self._taze[:nt]))
            self._pekistir_rahatlat()
            self.elig *= self.pl_decay
            return
        act = np.flatnonzero(self.elig)
        if len(act):
            i = self.pl[act]
            wmax = self.pl_wmax[act]
            w = self.sw[i]
            mod = np.where(self.pl_hebb[act], 1.0, sig[self.pl_mod[act]])
            dw = self.pl_lr[act] * mod * self.elig[act] * every
            soft = self.pl_soft[act]
            if soft.any():
                f = np.where(dw > 0, (wmax - w) / wmax, w / wmax)
                dw = np.where(soft, dw * f, dw)
            w = w + dw + self.pl_relax[act] * (self.pl_w0[act] - w)
            np.clip(w, 0.0, wmax, out=w)
            self.sw[i] = w
            rxa = act[self.pl_rx_flag[act]]
            if len(rxa):
                fresh = rxa[~self._rx_in[rxa]]
                if len(fresh):
                    self._rx_in[fresh] = True
                    self._rx_live = np.concatenate((self._rx_live, fresh))
        self._pekistir_rahatlat()
        self.elig *= self.pl_decay

    def _pekistir_rahatlat(self):
        """Pull the synapses on the relax list back toward their start.

        Only the ones whose eligibility is zero: the rest were just moved by
        the update above, which already includes their relax term. Split out
        of :meth:`_consolidate` because both paths end here.
        """
        live = self._rx_live
        if len(live):
            idle = live[self.elig[live] == 0.0]
            if len(idle):
                i = self.pl[idle]
                w = self.sw[i]
                w = w + self.pl_relax[idle] * (self.pl_w0[idle] - w)
                np.clip(w, 0.0, self.pl_wmax[idle], out=w)
                self.sw[i] = w
            # one that has come all the way back to its starting weight is a
            # no-op from here on, so it leaves the list until learning moves it
            keep = self.sw[self.pl[live]] != self.pl_w0[live]
            if not keep.all():
                self._rx_in[live[~keep]] = False
                self._rx_live = live[keep]

    def dopamine(self):
        """Phasic dopamine signal (see Modulator.signal)."""
        m = self.modulators.get("da")
        return 0.0 if m is None else m.signal()

    def add_modulator(self, name, pop, tonic, **kw):
        self.modulators[name] = Modulator(name, self.pops[pop], tonic, **kw)
        return self.modulators[name]

    def add_mod_drive(self, name, pop, gain):
        """Let a neuromodulator add (or, with a negative gain, take away) tonic
        input to a population while it is released. The amount is the
        modulator's own phasic signal times ``gain``, so it lasts as long as
        the modulator's filter does, which is what carries an effect across
        hundreds of milliseconds that a synapse could not."""
        self.mod_drive.append((name, self.pops[pop].sl, float(gain)))

    # dopamine shortcuts used by tasks, drugs and the page
    da_gain = property(lambda self: self.modulators["da"].gain,
                       lambda self, v: setattr(self.modulators["da"], "gain", v))
    da_offset = property(lambda self: self.modulators["da"].offset,
                         lambda self, v: setattr(self.modulators["da"], "offset", v))
    da_level = property(lambda self: self.modulators["da"].level if "da" in self.modulators else 0.0)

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
