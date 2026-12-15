"""Builds the live page: the spiking whole-brain skeleton itself, running in
the phone's browser. The network (neurons, every synapse, plasticity rules)
is exported from Python into the page; a JavaScript copy of the engine in
mozaik/bio/engine.py runs it step by step, so what the page shows is
computed live, not replayed.

    python -m mozaik.bio.canli --out out/canli
"""
from __future__ import annotations

import argparse
import base64

import datetime as _dt
import gzip
import json
import pathlib
import subprocess

import numpy as np

from ..engine import CELL_TYPES, SYN_TYPES
from .. import tasks as T
from .. import skeleton as S
from ..skeleton import BIN_MS, N_ACT, N_BINS, N_STIM, build_skeleton


OLCEK = 3.0   # 10,950 neurons, ~1.2 million synapses (H1); 1 = the old 3,650


def export(seed=0, scale=None) -> dict:
    sk = build_skeleton(seed=seed, scale=OLCEK if scale is None else scale)
    net = sk.net
    pops = [dict(name=p.name, region=p.region, offset=p.offset, n=p.n, cell=p.cell,
                 abcd=list(CELL_TYPES[p.cell]), bias=round(p.bias, 4), noise=p.noise)
            for p in net.pops.values()]
    projs = []
    for pr in net.projs:
        projs.append(dict(name=pr.name, syn=pr.syn, nmda=pr.nmda_ratio,
                          plastic=pr.plastic or "", lr=pr.lr, wmax=pr.w_max,
                          rule=pr.elig_rule, tau_e=pr.tau_elig, relax=pr.relax_tau, cath=getattr(pr, "ca_thresh", 0.0),
                          mod=pr.modulator, soft=bool(pr.soft_bounds), ref=pr.reference,
                          w=pr.w, delay=pr.delay))
    assert net.N < 65536 and len(net.projs) < 256
    # Compact form (about 2 MB compressed for 1.2 million synapses): for each
    # presynaptic neuron its targets as ascending steps, each synapse's
    # projection (its delay and type come from there) and its starting weight
    # as one byte: w * (0.75 + 0.5 q/255), the same 0.75-1.25 spread the
    # engine draws (error under 0.1 % of the weight).
    S_ = len(net.sw)
    post = net.spost.astype(np.int64)
    step_ = post.copy()
    new_pre = np.zeros(S_, bool)
    new_pre[net.pre_ptr[:-1][net.pre_ptr[:-1] < S_]] = True
    step_[1:] = np.where(new_pre[1:], post[1:], post[1:] - post[:-1])
    wp = np.array([pr.w for pr in net.projs])[net.sproj]
    q = np.clip(np.round((net.sw / wp - 0.75) / 0.5 * 255), 0, 255)
    assert (net.sdel == np.array([pr.delay for pr in net.projs])[net.sproj]).all()
    blobs = [step_.astype("<u2"), q.astype("<u1"), net.sproj.astype("<u1"), net.pre_ptr.astype("<u4")]
    raw = b"".join(b.tobytes() for b in blobs)
    mods = {k: dict(pop=m.pop.name, tonic=m.tonic, deadzone=m.deadzone, cap=m.cap, dip_gain=m.dip_gain, tau_level=m.tau_level,
                    deadzone_dip=m.deadzone_dip, tau_dip=m.tau_dip,
                    tau_tonic=m.tau_tonic) for k, m in net.modulators.items()}
    return dict(
        N=net.N, S=len(net.sw), pops=pops, projs=projs, mods=mods,
        syn_types=SYN_TYPES, n_act=N_ACT, n_stim=N_STIM, n_bins=N_BINS, bin_ms=BIN_MS,
        pre_lag=net.pre_lag, refractory=net.refractory, every=net.consolidate_every,
        a_plus=net.a_plus, a_minus=net.a_minus, act_eff=T.ACT_EFF, shock_lc=S.SHOCK_LC,
        blob=base64.b64encode(gzip.compress(raw, 9)).decode("ascii"), enc=2,
    )


# H5: the brains the page can switch between (stage, sex); the page applies
# each setting's per-projection changes to the exported adult network
AYARLAR = [
    ("bebek", None, "Bebek (1-2 yaş)"),
    ("ergen", "kadin_yuksek_e2", "Ergen kız"),
    ("ergen", "erkek", "Ergen erkek"),
    ("yetiskin", "kadin_yuksek_e2", "Yetişkin kadın"),
    ("yetiskin", "erkek", "Yetişkin erkek"),
]
# the same brain along its developmental schedule (KARARLAR #87); the named
# stages above are snapshots of it at 1.5, 15 and 30 years
TAKVIM_YAS = (3, 6, 10, 12, 17, 20, 25)


def settings(seed=0, scale=None):
    """Per-projection changes of every page setting relative to the exported
    adult network: weight factor (mean input per target neuron, so a change in
    synapse density shows as its net effect), delay and learning-rate factor.
    Women also get the low-oestradiol phase. The page cannot add or remove
    synapses, so the denser young prefrontal wiring appears only through its
    mean effect (the measurements use the real wiring)."""
    sc = OLCEK if scale is None else scale
    base = build_skeleton(seed=seed, scale=sc).net
    nb = {p.name: (p.w * p.n_syn, p.delay, p.lr) for p in base.projs}
    out = []
    conds = []
    for evre, cins, ad in AYARLAR:
        conds.append((evre, cins, ad))
        if cins == "kadin_yuksek_e2":
            conds.append((evre, "kadin_dusuk_e2", ad + " · düşük östradiol"))
    for y in TAKVIM_YAS:
        conds.append((f"yas:{y}", None, f"Büyüme takvimi: {y} yaş"))
    for evre, cins, ad in conds:
        net = build_skeleton(seed=seed, scale=sc, evre=evre, cinsiyet=cins, tipik=True).net
        d = {p.name: p for p in net.projs}
        wf, dl, lf = [], [], []
        for p in base.projs:
            q = d[p.name]
            w0, d0, l0 = nb[p.name]
            wf.append(round((q.w * q.n_syn) / w0, 4) if w0 else 1.0)
            dl.append(int(q.delay))
            lf.append(round(q.lr / l0, 4) if l0 else 1.0)
        from ..evreler import evre_yasi
        out.append(dict(evre=evre, cinsiyet=cins or "", ad=ad, yas=evre_yasi(evre), wf=wf, delay=dl, lrf=lf))
    return out


DIL_GECIS = 3   # times the page's language network has heard each corpus sentence


def export_dil(nets, seed=0, passes=DIL_GECIS) -> dict:
    """The brain's language network after listening to the project's three
    corpora (Turkish, English, the artificial language). A twin of the
    network with the same synapses listens alone (the rest of the brain would
    only slow this down); its learned weights then go into the exported
    brain, and the unlearned ones stay in the page so it can start a baby
    that has heard nothing. The page also gets what it needs to play sounds
    the same way as mozaik/bio/dil.py."""
    from .. import dil
    tw = dil.twin(seed)
    w0 = {}
    for p in tw.projs:
        if p.plastic:
            w0[p.name] = tw.sw[p.idx].astype("<f4").copy()
    n = dil.listen_corpora(tw, passes=passes, seed=seed)
    for net in nets:                       # the full and the light brain hold the same synapses
        names = dil.copy_learned(tw, net)
    a, s, _ = net.dil_names
    enc = lambda x: base64.b64encode(gzip.compress(x.astype("<f4").tobytes(), 9)).decode("ascii")
    return dict(a=a, s=s, q={k: v for k, v in tw.q.items()},
                gain_s=[round(float(x), 4) for x in tw.gain_s], heard=tw.heard,
                samples={lang: [" ".join(u) for u in dil.corpus(lang)[:12]] for lang in ("tr", "en", "yapay")},
                trained=f"{passes} kez, {n} cümle",
                learned={nm: enc(net.sw[next(p for p in net.projs if p.name == nm).idx]) for nm in names},
                unlearned={nm: enc(w0[nm]) for nm in names})


def build(out: pathlib.Path):
    data = export(0)
    if S.DIL_ON:
        data["dil"] = export_dil([build_skeleton(seed=0, scale=sc).net for sc in (OLCEK, 1.0)], 0)
    data["ayarlar"] = settings(0)
    # light version for slow phones: the earlier 3,650-neuron network
    hafif = export(0, scale=1.0)
    hafif["ayarlar"] = settings(0, scale=1.0)
    data["hafif"] = {k: hafif[k] for k in ("N", "S", "pops", "projs", "mods", "blob", "ayarlar")}
    try:
        sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:  # noqa: BLE001
        sha = "?"
    data["built"] = f"{sha} · {_dt.date.today().isoformat()}"
    page = (pathlib.Path(__file__).parent / "page.html").read_text(encoding="utf-8")
    html = page.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    out.mkdir(parents=True, exist_ok=True)
    f = out / "mozaik-canli.html"
    f.write_text(html, encoding="utf-8")
    print(f"{f}  {f.stat().st_size / 1e6:.2f} MB  {data['N']} neurons, {data['S']} synapses")
    return f


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/canli")
    build(pathlib.Path(ap.parse_args().out))
