"""The engine's hot arithmetic, compiled once and called through ctypes.

Measuring the step showed where its time goes (KARARLAR #126, #127): nearly
all of it is plain double-precision arithmetic over long arrays with nothing
shared between entries, which NumPy walks as a dozen passes with a temporary
array for each. Two of those walks are compiled here instead:

* ``adim`` does everything a neuron does on its own in one step: the input
  current, the magnesium block, the conductance sums, the lesion and
  refractory masking, the voltage and recovery update, the spike reset, the
  refractory clock, the decays, the rate estimate.
* ``pekistir`` does the weight update of one consolidation, finding the
  eligible synapses as it walks instead of searching for them first.

Together they take the step from 1,53 to 1,11 ms at the default scale, a
quarter off every run, measured on the machine that builds the table.

Accuracy comes first, so the C is written to agree with NumPy bit for bit
rather than to be fast: the same order of operations, no fused multiply-add,
no reassociation. Nothing here is required. If there is no compiler, or the
build fails, or ``MOZAIK_SAF`` is set in the environment, the engine uses its
own NumPy path and every number is the same.
"""
from __future__ import annotations

import ctypes
import hashlib
import os
import subprocess
import sys
import tempfile

import numpy as np

_KAYNAK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hizli.c")
BAYRAKLAR = ["-O2", "-fPIC", "-shared", "-ffp-contract=off", "-fno-fast-math"]

_lib = None
_denendi = False
_neden = ""


def _derleyici() -> str | None:
    for ad in (os.environ.get("CC"), "cc", "gcc", "clang"):
        if not ad:
            continue
        try:
            subprocess.run([ad, "--version"], capture_output=True, timeout=20, check=True)
            return ad
        except (OSError, subprocess.SubprocessError):
            continue
    return None


def _yol(cc: str) -> str:
    """One file per source and compiler, so a changed kernel is rebuilt."""
    with open(_KAYNAK, "rb") as fh:
        imza = hashlib.sha256(fh.read() + cc.encode() + sys.version.encode()).hexdigest()[:16]
    yer = os.environ.get("MOZAIK_CACHE") or os.path.join(tempfile.gettempdir(), "mozaik-hizli")
    os.makedirs(yer, exist_ok=True)
    return os.path.join(yer, f"hizli-{imza}.so")


def _yukle():
    global _lib, _denendi, _neden
    _denendi = True
    if os.environ.get("MOZAIK_SAF"):
        _neden = "MOZAIK_SAF kuruldu"
        return
    if not os.path.exists(_KAYNAK):
        _neden = "kaynak yok"
        return
    cc = _derleyici()
    if cc is None:
        _neden = "derleyici yok"
        return
    so = _yol(cc)
    if not os.path.exists(so):
        gecici = so + f".{os.getpid()}"
        try:
            subprocess.run([cc, *BAYRAKLAR, "-o", gecici, _KAYNAK],
                           capture_output=True, timeout=120, check=True)
            os.replace(gecici, so)          # atomic: parallel jobs share one cache
        except (OSError, subprocess.SubprocessError) as e:
            _neden = f"derleme basarisiz: {e}"
            try:
                os.unlink(gecici)
            except OSError:
                pass
            return
    try:
        lib = ctypes.CDLL(so)
        p = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
        b1 = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
        i8 = np.ctypeslib.ndpointer(np.int64, flags="C_CONTIGUOUS")
        lib.pekistir.restype = ctypes.c_long
        lib.pekistir.argtypes = [i8, p, b1, i8] + [p] * 2 + [p, b1, p, p,
                                 b1, b1, i8, p, ctypes.c_double, ctypes.c_long]
        lib.adim.restype = None
        lib.adim.argtypes = ([p] * 8 + [b1] + [p] * 8
                             + [b1, ctypes.c_double, ctypes.c_double, ctypes.c_long])
        _lib = lib
    except (OSError, AttributeError) as e:
        _neden = f"yuklenemedi: {e}"


def hazir() -> bool:
    if not _denendi:
        _yukle()
    return _lib is not None


def neden() -> str:
    """Why the compiled path is not in use, for a report or a test."""
    if not _denendi:
        _yukle()
    return "" if _lib is not None else (_neden or "bilinmiyor")


def adim(v, u, g, ex, bias, ext, noise, nb, lesion, refr, trace, rate,
         a, b, c, d, decay, s, dt, refractory):
    """The whole per-neuron part of one step, in place.

    Everything the engine does to each neuron on its own: the input current,
    the magnesium block, the two conductance sums, the lesion and refractory
    masking, the voltage and recovery update, the spike reset, the refractory
    clock, the synaptic and trace decay, the rate estimate and the clearing of
    the external input. ``ex`` is exp(-0.062 * v), which stays in NumPy.
    """
    _lib.adim(v, u, g, ex, bias, ext, noise, nb, lesion, refr, trace, rate,
              a, b, c, d, decay, s, dt, refractory, len(v))


def pekistir(pl, lr, hebb, modi, sig, elig, wmax, soft, relax, w0,
             rx_flag, rx_in, taze, sw, every):
    """One consolidation's weight update, in place; returns the fresh count."""
    return _lib.pekistir(pl, lr, hebb, modi, sig, elig, wmax, soft, relax, w0,
                         rx_flag, rx_in, taze, sw, every, len(pl))
