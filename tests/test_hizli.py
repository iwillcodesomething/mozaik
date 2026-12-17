"""The compiled kernels have to agree with NumPy bit for bit.

mozaik/bio/hizli.py compiles a little C at first use and the engine runs it
instead of a dozen passes over the arrays: once for everything a neuron does on
its own in a step, once for the weight update of a consolidation. That is only
allowed to be a speed change. Every number the two paths produce must be
identical, not merely close, because the whole accuracy table is reproducible
to the last bit (KARARLAR #90, #127). A compiler or a flag that reorders the
arithmetic fails here, and not in the table.

Where no compiler is on the machine the engine falls back to NumPy on its own,
these tests are skipped and the brain still works.
"""

from __future__ import annotations

import hashlib
import os

import numpy as np
import pytest

from mozaik.bio import hizli
from mozaik.bio.engine import E_EXC, E_INH, Network, Population


hizli_yok = pytest.mark.skipif(
    not hizli.hazir(), reason=f"derleyici yok ({hizli.neden()})"
)


def _sha(x) -> str:
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()


def _numpy_adim(st, dt, refractory):
    """The engine's own NumPy branch, written out once for comparison."""
    v, u, g = st["v"].copy(), st["u"].copy(), st["g"].copy()
    refr, trace, rate = st["refr"].copy(), st["trace"].copy(), st["rate"].copy()
    dec = st["decay"]

    I = st["bias"] + st["ext"] + st["noise"] * st["nb"]
    mg = 1.0 / (1.0 + st["ex"] * (1.0 / 3.57))
    gE = g[0] + g[1] * mg
    gI = g[2] + g[3]
    Isyn = gE * E_EXC + gI * E_INH
    G = gE + gI
    off = st["lesion"] | (refr > 0)
    I[off] = -50.0
    Isyn[off] = 0.0
    G[off] = 0.0

    h = 0.5 * dt
    for _ in range(2):
        v = (v + h * (0.04 * v * v + 5.0 * v + 140.0 - u + I + Isyn)) / (1.0 + h * G)
        np.minimum(v, 35.0, out=v)
    u += dt * st["a"] * (st["b"] * v - u)
    s = v >= 30.0
    v[s] = st["c"][s]
    u[s] += st["d"][s]

    refr -= dt
    refr[s] = refractory
    g *= dec[:4]
    trace *= dec[4, 0]
    trace[s] += 1.0
    rate += (s * (1000.0 / dt) - rate) * (dt / 50.0)
    return dict(v=v, u=u, g=g, refr=refr, trace=trace, rate=rate, s=s,
                ext=np.zeros_like(st["ext"]))


def _c_adim(st, dt, refractory):
    """The same, through the compiled kernel."""
    out = {k: st[k].copy() for k in ("v", "u", "g", "refr", "trace", "rate", "ext")}
    s8 = np.empty(st["v"].size, np.uint8)
    hizli.adim(out["v"], out["u"], out["g"], st["ex"], st["bias"], out["ext"],
               st["noise"], st["nb"], st["lesion"].view(np.uint8), out["refr"],
               out["trace"], out["rate"], st["a"], st["b"], st["c"], st["d"],
               np.append(st["decay"][:4, 0], st["decay"][4, 0]), s8, dt, refractory)
    out["s"] = s8.view(bool)
    return out


def _karsilastir(st, dt=1.0, refractory=2.0):
    a = _numpy_adim(st, dt, refractory)
    b = _c_adim(st, dt, refractory)
    for ad in ("v", "u", "g", "refr", "trace", "rate", "ext"):
        assert _sha(b[ad]) == _sha(a[ad]), ad
    assert np.array_equal(b["s"], a["s"])
    return a["s"]


def _durum(n, rng, lesion_p=0.1):
    dec = np.append(np.exp(-1.0 / np.array([5.0, 100.0, 10.0, 150.0])),
                    np.exp(-1.0 / 20.0))[:, None]
    return dict(
        v=rng.uniform(-80.0, 35.0, n), u=rng.uniform(-20.0, 20.0, n),
        g=np.ascontiguousarray(rng.uniform(0.0, 1.5, (4, n))),
        ex=np.exp(-0.062 * rng.uniform(-80.0, 35.0, n)),
        bias=rng.uniform(-5.0, 15.0, n), ext=rng.uniform(0.0, 20.0, n),
        noise=np.full(n, 2.0), nb=rng.standard_normal(n),
        lesion=rng.random(n) < lesion_p,
        refr=np.where(rng.random(n) < 0.1, 1.0, -3.0),
        trace=rng.uniform(0.0, 2.0, n), rate=rng.uniform(0.0, 40.0, n),
        a=np.full(n, 0.02), b=np.full(n, 0.2),
        c=np.full(n, -65.0), d=np.full(n, 8.0), decay=dec,
    )


@hizli_yok
def test_step_kernel_matches_numpy_on_random_state():
    """Random voltages, currents, conductances, lesions: every bit the same."""
    rng = np.random.default_rng(7)
    s = _karsilastir(_durum(5000, rng))
    assert s.sum() > 0           # the test is worthless if nothing fired


@hizli_yok
def test_step_kernel_matches_numpy_at_the_spike_threshold():
    """Voltages sitting on 30.0 and on 35.0, where the branches could part."""
    n = 7
    rng = np.random.default_rng(1)
    st = _durum(n, rng, lesion_p=0.0)
    st["v"] = np.array([29.999999999, 30.0, 30.000000001,
                        34.999999999, 35.0, 1e3, -1e3])
    st["g"][:] = 0.0
    st["ext"][:] = 0.0
    st["bias"][:] = 0.0
    st["noise"][:] = 0.0
    st["refr"][:] = -3.0
    _karsilastir(st)


@hizli_yok
def test_step_kernel_handles_an_empty_brain():
    """No neurons at all: the kernel must not walk off the end of anything."""
    rng = np.random.default_rng(2)
    _karsilastir(_durum(0, rng))


@hizli_yok
def test_a_whole_run_of_a_small_brain_is_identical():
    """Not one step but two hundred, with synapses and plasticity running.

    A difference in the last bit of one neuron's voltage changes which neurons
    fire a few steps later, so this is the test that matters: the two paths are
    run side by side and every state array is compared at the end. It covers
    the consolidation kernel too, through the plastic projection.
    """

    def kos(saf: bool):
        net = Network(seed=3)
        net.add(Population("a", 200, "RS", bias=6.0, noise=2.0))
        net.add(Population("b", 200, "FS", bias=4.0, noise=2.0))
        net.connect("a", "b", w=0.05, p=0.2, plastic="hebb", lr=1e-4)
        net.connect("b", "a", w=0.05, p=0.2, syn="gaba_a")
        net.finalize()
        net._hizli = (not saf) and hizli.hazir()
        for _ in range(200):
            net.step()
        return net

    saf = kos(True)
    der = kos(False)
    assert der._hizli is True
    assert saf._hizli is False

    for ad in ("v", "u", "sw", "elig", "ca", "trace", "rate", "g", "refr"):
        assert _sha(getattr(der, ad)) == _sha(getattr(saf, ad)), ad
    assert float(saf.rate.max()) > 0.0           # worthless if the brain was silent


def test_every_plastic_synapse_has_one_entry():
    """What the consolidation kernel rests on.

    NumPy gathers the weights, updates them and scatters them back, so two
    entries pointing at one synapse would silently keep only the last write.
    The kernel walks them in order and writes as it goes, which is the same
    thing only while the indices are unique. They are, by construction, and
    this is the test that says so.
    """
    net = Network(seed=1)
    net.add(Population("a", 50, "RS"))
    net.add(Population("b", 50, "RS"))
    net.connect("a", "b", w=0.05, p=0.5, plastic="hebb", lr=1e-4)
    net.connect("a", "b", w=0.02, p=0.5, plastic="d1", lr=1e-5, modulator="da")
    net.finalize()
    assert len(net.pl) > 0
    assert len(np.unique(net.pl)) == len(net.pl)


def test_env_switch_turns_the_kernel_off():
    """MOZAIK_SAF in the environment forces the NumPy path, for comparing."""
    eski_env = os.environ.get("MOZAIK_SAF")
    eski = (hizli._lib, hizli._denendi, hizli._neden)
    try:
        os.environ["MOZAIK_SAF"] = "1"
        hizli._lib, hizli._denendi, hizli._neden = None, False, ""
        assert hizli.hazir() is False
        assert "MOZAIK_SAF" in hizli.neden()
    finally:
        if eski_env is None:
            os.environ.pop("MOZAIK_SAF", None)
        else:
            os.environ["MOZAIK_SAF"] = eski_env
        hizli._lib, hizli._denendi, hizli._neden = eski
