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
import re
import sys

import numpy as np

sys.path.insert(0, ".")
from mozaik.bio import skeleton as S  # noqa: E402

TARGETS = {"TH_sens": 5, "CTX_sens_FS": 15, "CTX_sens": 3, "PFC_FS": 12, "PFC": 3, "rIFG": 2,
           "M1_FS": 10, "M1": 3, "STR_D1": 1, "STR_D2": 1, "GPe": 60, "STN": 20, "GPi": 70,
           "TH_mot": 6, "STR_FSI": 10, "VS": 1, "VP": 40, "VTA_DA": 4, "VTA_GABA": 8, "LH": 2, "LHb": 20, "RMTg": 10,
           "PVN": 3, "HPC_CA3": 2, "BLA": 2, "CeA": 3, "CB_GrC": 2, "CB_PC": 50, "CB_DCN": 30,
           "IO": 1, "LC": 2, "DRN": 2, "PPN": 8, "BF": 3,
           # cortex, same sources as CTX_sens: RS 2-5 Hz (Hromadka 2008),
           # FS 10-20 Hz (Hu 2014)
           "S1": 3, "A1": 3, "AI": 3, "ACC": 3, "IL": 3, "STS": 3,
           "AI_FS": 12, "ACC_FS": 12,
           # thalamus 5-10 Hz, same sources as TH_sens and TH_mot
           "MGN": 6, "TH_noc": 6}

# Populations deliberately left without a target, each for its own reason:
#   BLA_FS, BLA_ext   the extinction circuit holds them silent until a cue
#                     arrives (EXTN_BIAS), so a resting rate is not wanted
#   GPe_A             arkypallidal cells fire far slower than the prototypic
#                     cells of GPe; the number has to be read from a source
#                     before it is tuned, and has not been yet
#   ITC, HPC_time,    no published resting rate was found for the role these
#   Rahatlama, EP_hb  populations play here
GRUPSUZ = ("BLA_FS", "BLA_ext", "GPe_A", "ITC", "HPC_time", "Rahatlama", "EP_hb")

# The action-selection loop sets its own rates by competition: at rest one
# channel wins and the others fall quiet, and a tonic input large enough to
# raise the quiet channel tips the whole loop into silence (measured: with
# these tuned too, M1 drops to 0.2 Hz and the striatum to 0). Their resting
# rates are left where the literature wiring puts them, which costs the
# striatum about a factor of two, and the loop keeps working.
DOKUNMA = ("M1", "M1_FS", "STR_D1", "STR_D2", "TH_mot")
assert not (set(GRUPSUZ) & set(TARGETS)), "a population cannot be both untargeted and targeted"


def taban(name):
    """Population name without its channel number: M1_0 -> M1."""
    return re.sub(r"_\d+$", "", name)


def target(name):
    """Target rate for a population, or None when it has none. The match is
    exact on the name without its channel number, so a population never
    inherits the target of another whose name it merely starts with
    (BLA_FS_0 is not BLA, GPe_A is not GPe)."""
    return TARGETS.get(taban(name))


SCALE = 1.0


def measure(seed=0, ms=2000, warm=300):
    sk = S.build_skeleton(seed=seed, scale=SCALE)
    sk.net.plasticity = False
    net = sk.net
    for _ in range(warm):
        net.step()
    cnt = np.zeros(net.N)
    s1, s2, k = np.zeros(net.N), np.zeros(net.N), np.zeros(net.N)
    for _ in range(ms):
        net.step()
        cnt += net.spikes
        sub = net.v < -50.0               # subthreshold membrane potential only
        s1 += np.where(sub, net.v, 0.0); s2 += np.where(sub, net.v ** 2, 0.0); k += sub
    rates = {n: cnt[p.sl].mean() * 1000.0 / ms for n, p in net.pops.items()}
    sd = np.sqrt(np.maximum(s2 / np.maximum(k, 1) - (s1 / np.maximum(k, 1)) ** 2, 0.0))
    global VSTD
    VSTD = {n: float(sd[p.sl].mean()) for n, p in net.pops.items()}
    return rates


VSTD = {}


def main(iters=int(sys.argv[sys.argv.index("--iters") + 1]) if "--iters" in sys.argv else 12):
    """``--scale S``: tune a larger network (S times the neurons, S times the
    inputs per neuron) so that every population rests at the rate the scale-1
    network has now (measured here with the same seeds), not at the published
    targets: then the only difference between the two networks is their size.
    Writes mozaik/bio/rates_sS.json."""
    global SCALE
    match = None
    vmatch = None
    if "--scale" in sys.argv:
        r0 = measure(seed=0); v0 = dict(VSTD)
        r1 = measure(seed=1); v1 = dict(VSTD)
        match = {n: 0.5 * (r0[n] + r1[n]) for n in r0}
        # also match the size of membrane-potential fluctuations: with more,
        # weaker inputs the synaptic input fluctuates less, which changes how
        # steeply a neuron responds to a change in input; extra intrinsic noise
        # gives the lost fluctuation back (KARARLAR #83)
        vmatch = {n: 0.5 * (v0[n] + v1[n]) for n in v0}
        SCALE = float(sys.argv[sys.argv.index("--scale") + 1])
    # Start from the file itself, not from _pop_table: that adds the habenula
    # and empathy shifts on top of the file, and a value read with the shift
    # already in it gets the shift a second time when the next brain is built.
    varsayilan = S._default_table(SCALE)
    dosya = S._rates_for(SCALE)
    bias = {k: dosya.get(k, v[3]) for k, v in varsayilan.items()}
    noise = {k: dosya.get(k + "@noise", v[4]) for k, v in varsayilan.items()}
    en_iyi = (float("inf"), dict(bias), dict(noise))
    for it in range(iters):
        if SCALE == 1.0:
            S.RATE_BIAS.update(bias)
        else:
            S._rates_for = lambda s, b=bias, z=noise: {**S.RATE_BIAS, **b, **{k + "@noise": v for k, v in z.items()}}
        r0 = measure(seed=0); v0 = dict(VSTD)
        r1 = measure(seed=1); v1 = dict(VSTD)
        rates = {n: 0.5 * (r0[n] + r1[n]) for n in r0}
        olculen = dict(bias), dict(noise)   # the set these rates belong to
        gain = (0.4 if it < 6 else 0.2) if match is None else (0.25 if it < 6 else 0.1)
        if vmatch is not None:
            print("  Vm std hata", round(sum(abs(np.log(vmatch[n] / max(0.5 * (v0[n] + v1[n]), 1e-6))) for n in noise), 2))
            for n in noise:
                vs = 0.5 * (v0[n] + v1[n])
                if vs > 0 and vmatch[n] > 0:
                    noise[n] = float(np.clip(noise[n] * np.exp(gain * 2 * np.clip(np.log(vmatch[n] / vs), -0.5, 0.5)), 0.5, 30.0))
        err = 0.0
        if match is None:
            # Channels of one kind compete, so at rest one can fall silent
            # while another carries the action. The published rate belongs to
            # the whole population, so the error is read from the mean of the
            # channels and the same step is given to each of them.
            grup = {}
            for n, r in rates.items():
                grup.setdefault(taban(n), []).append(r)
            for n in rates:
                t = target(n)
                if t is None or taban(n) in DOKUNMA:
                    continue
                r = float(np.mean(grup[taban(n)]))
                e = np.log((t + 0.5) / (r + 0.5))
                bias[n] += gain * float(np.clip(e, -1.0, 1.0)) * (3.0 if t > 20 else 1.5)
                err += abs(e) / len(grup[taban(n)])
        else:
            for n, r in rates.items():
                t = match[n] if match[n] > 0.2 else None
                if t is None:
                    continue
                e = np.log((t + 0.5) / (r + 0.5))
                bias[n] += gain * float(np.clip(e, -1.0, 1.0)) * (3.0 if t > 20 else 1.5)
                err += abs(e)
        # The cortico-basal ganglia loop has two regimes: it either runs or
        # falls silent, and a tonic input large enough to raise one population
        # can tip the whole loop into silence. The error then jumps instead of
        # settling, so the best set measured is kept rather than the last one.
        if err < en_iyi[0]:
            en_iyi = (err, olculen[0], olculen[1])
        print(it, round(err, 2), "en iyi" if en_iyi[0] == err else "", flush=True)
    err, bias, noise = en_iyi                 # the best set, not the last
    print("en iyi hata", round(err, 2))
    # channels of the same kind (one per action or stimulus) share one value
    groups = {}
    for k, v in bias.items():
        groups.setdefault(re.sub(r"_\d+$", "", k), []).append(v)
    bias = {k: float(np.mean(groups[re.sub(r"_\d+$", "", k)])) for k in bias}
    ng = {}
    for k, v in noise.items():
        ng.setdefault(re.sub(r"_\d+$", "", k), []).append(v)
    noise = {k: float(np.mean(ng[re.sub(r"_\d+$", "", k)])) for k in noise}
    if SCALE == 1.0:
        S.RATE_BIAS.update(bias)
    else:
        S._rates_for = lambda s, b=bias, z=noise: {**S.RATE_BIAS, **b, **{k + "@noise": v for k, v in z.items()}}
    rates = measure(seed=0)
    check = measure(seed=2)
    for n in rates:
        print(f"{n:14s} {rates[n]:6.1f}  (other seed {check[n]:6.1f}, target {target(n)})  bias {bias[n]:.2f}")
    out = "mozaik/bio/rates.json" if SCALE == 1.0 else f"mozaik/bio/rates_s{SCALE:g}.json"
    res = {k: round(v, 3) for k, v in bias.items()}
    if SCALE != 1.0:
        res.update({k + "@noise": round(v, 3) for k, v in noise.items()})
        for n in rates:
            print(f"  {n:14s} Vm std {VSTD[n]:5.2f} (küçük ağ {vmatch[n]:5.2f})  gürültü {noise[n]:.2f}")
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
