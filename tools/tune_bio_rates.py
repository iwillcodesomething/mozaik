"""Set the tonic input (bias) of every skeleton population so that resting
firing rates match published ranges. Learning is switched off while this
runs. The resulting biases are written to mozaik/bio/rates.json and used by
build_skeleton. This tunes baseline activity only, never a finding.

Target resting rates (Hz) and sources:
  cortex RS 2-5 (Hromádka 2008), FS 10-20 (Hu 2014), striatal MSN ~1
  (Berke 2004), striatal FSI ~10 (Berke 2004), GPe ~60, GPi/SNr ~70, STN ~20
  (DeLong 1985; Wichmann 1999), VTA dopamine ~4 (Grace & Bunney 1984),
  VTA GABA ~8 (Cohen 2012), thalamus ~5-10, Purkinje ~50 simple spikes,
  deep cerebellar nuclei ~30, inferior olive ~1 (Ito 2001), LC ~2
  (Aston-Jones 1981), dorsal raphe ~2 (Jacobs & Azmitia 1992), PPN ~8,
  basal forebrain ~3, ventral pallidum ~40 (Smith 2009), lateral habenula
  ~20 (Matsumoto & Hikosaka 2007), RMTg ~10 (Jhou 2009).
"""
import json
import sys

import numpy as np

sys.path.insert(0, ".")
from mozaik.bio import skeleton as S  # noqa: E402

TARGETS = {"TH_sens": 5, "CTX_sens_FS": 15, "CTX_sens": 3, "PFC_FS": 12, "PFC": 3, "rIFG": 2,
           "M1_FS": 10, "M1": 3, "STR_D1": 1, "STR_D2": 1, "GPe": 60, "STN": 20, "GPi": 70,
           "TH_mot": 6, "STR_FSI": 10, "VS": 1, "VP": 40, "VTA_DA": 4, "VTA_GABA": 8, "LH": 2, "LHb": 20, "RMTg": 10,
           "PVN": 3, "HPC_CA3": 2, "BLA": 2, "CeA": 3, "CB_GrC": 2, "CB_PC": 50, "CB_DCN": 30,
           "IO": 1, "LC": 2, "DRN": 2, "PPN": 8, "BF": 3}


def target(name):
    best = None
    for k in TARGETS:
        if (name == k or name.startswith(k + "_")) and (best is None or len(k) > len(best)):
            best = k
    return None if best is None else TARGETS[best]


SCALE = 1.0


def measure(seed=0, ms=2000, warm=300):
    sk = S.build_skeleton(seed=seed, scale=SCALE)
    sk.net.plasticity = False
    net = sk.net
    for _ in range(warm):
        net.step()
    cnt = np.zeros(net.N)
    for _ in range(ms):
        net.step()
        cnt += net.spikes
    return {n: cnt[p.sl].mean() * 1000.0 / ms for n, p in net.pops.items()}


def main(iters=int(sys.argv[sys.argv.index("--iters") + 1]) if "--iters" in sys.argv else 12):
    """``--scale S``: tune a larger network (S times the neurons, S times the
    inputs per neuron) so that every population rests at the rate the scale-1
    network has now (measured here with the same seeds), not at the published
    targets: then the only difference between the two networks is their size.
    Writes mozaik/bio/rates_sS.json."""
    global SCALE
    match = None
    if "--scale" in sys.argv:
        r0, r1 = measure(seed=0), measure(seed=1)
        match = {n: 0.5 * (r0[n] + r1[n]) for n in r0}
        SCALE = float(sys.argv[sys.argv.index("--scale") + 1])
    bias = {k: v[3] for k, v in S._pop_table(SCALE).items()}   # start from the current file
    for it in range(iters):
        if SCALE == 1.0:
            S.RATE_BIAS.update(bias)
        else:
            S._rates_for = lambda s, b=bias: {**S.RATE_BIAS, **b}
        r0, r1 = measure(seed=0), measure(seed=1)
        rates = {n: 0.5 * (r0[n] + r1[n]) for n in r0}
        err = 0.0
        gain = (0.4 if it < 6 else 0.2) if match is None else (0.25 if it < 6 else 0.1)
        for n, r in rates.items():
            t = target(n) if match is None else (match[n] if match[n] > 0.2 else None)
            if t is None:
                continue
            e = np.log((t + 0.5) / (r + 0.5))
            bias[n] += gain * float(np.clip(e, -1.0, 1.0)) * (3.0 if t > 20 else 1.5)
            err += abs(e)
        print(it, round(err, 2), flush=True)
    # channels of the same kind (one per action or stimulus) share one value
    import re
    groups = {}
    for k, v in bias.items():
        groups.setdefault(re.sub(r"_\d+$", "", k), []).append(v)
    bias = {k: float(np.mean(groups[re.sub(r"_\d+$", "", k)])) for k in bias}
    if SCALE == 1.0:
        S.RATE_BIAS.update(bias)
    else:
        S._rates_for = lambda s, b=bias: {**S.RATE_BIAS, **b}
    rates = measure(seed=0)
    check = measure(seed=2)
    for n in rates:
        print(f"{n:14s} {rates[n]:6.1f}  (other seed {check[n]:6.1f}, target {target(n)})  bias {bias[n]:.2f}")
    out = "mozaik/bio/rates.json" if SCALE == 1.0 else f"mozaik/bio/rates_s{SCALE:g}.json"
    json.dump({k: round(v, 3) for k, v in bias.items()}, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
