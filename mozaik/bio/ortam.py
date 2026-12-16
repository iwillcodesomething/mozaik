"""Compute-environment record for reproducible results (KARARLAR #90).

NumPy picks its vector code (e.g. for ``np.exp``) by the CPU it runs on.
The AVX-512 and AVX2 versions of ``exp`` differ in the last bits, and a
spiking network turns such tiny differences into different spike trains
within a few hundred milliseconds. GitHub runners have different CPUs, so
without a fixed code path the same seed gave slightly different results
on different runners. CI therefore turns the AVX-512 paths off with
``NPY_DISABLE_CPU_FEATURES`` (it must be set before NumPy is imported),
and every result file records which path it was computed with, so that
results from different paths are never merged silently."""
import os
import platform

import numpy as np

# Feature names NumPy 2.5 uses; set in the environment before Python starts.
DISABLE = "X86_V4,AVX512_ICL,AVX512_SPR"


def simd() -> list:
    """The SIMD extensions NumPy actually dispatches to in this process."""
    try:
        from numpy._core._multiarray_umath import __cpu_dispatch__, __cpu_features__
        return sorted(k for k in __cpu_dispatch__ if __cpu_features__.get(k))
    except Exception:  # pragma: no cover - other NumPy layouts
        return ["?"]


def cpu() -> str:
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "?"


def kayit() -> dict:
    """What a result file stores about the machine that computed it."""
    return dict(numpy=np.__version__, simd=simd(), cpu=cpu(),
                disabled=os.environ.get("NPY_DISABLE_CPU_FEATURES", ""))


def birlestir(kayitlar) -> str:
    """Check that merged result parts were computed on one code path.
    Returns a one-line Turkish note for the table; raises if paths differ,
    because merging them would mix two slightly different models."""
    ks = [k for k in kayitlar if k]
    if not ks:
        return "Hesap ortamı kaydı yok (eski sonuç dosyaları)."
    paths = {(k["numpy"], tuple(k["simd"])) for k in ks}
    if len(paths) > 1:
        raise SystemExit("Sonuç parçaları farklı NumPy/SIMD yollarında hesaplanmış: " + repr(paths))
    (npv, sv), = paths
    cpus = sorted({k["cpu"] for k in ks})
    return (f"Hesap ortamı: NumPy {npv}, vektör yolu {', '.join(sv) or 'temel'}; "
            f"{len(ks)} parça, işlemciler: {'; '.join(cpus)}.")
