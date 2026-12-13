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


def _net_dict(net) -> dict:
    pops = [dict(name=p.name, region=p.region, offset=p.offset, n=p.n, cell=p.cell,
                 abcd=list(CELL_TYPES[p.cell]), bias=round(p.bias, 4), noise=p.noise)
            for p in net.pops.values()]
    projs = []
    for pr in net.projs:
        projs.append(dict(name=pr.name, syn=pr.syn, nmda=pr.nmda_ratio,
                          plastic=pr.plastic or "", lr=pr.lr, wmax=pr.w_max,
                          rule=pr.elig_rule, tau_e=pr.tau_elig, relax=pr.relax_tau, cath=getattr(pr, "ca_thresh", 0.0),
                          mod=pr.modulator, soft=bool(pr.soft_bounds), ref=pr.reference))
    assert net.N < 65536 and len(net.projs) < 65536
    blobs = [net.spost.astype("<u2"), net.sw.astype("<f4"), net.sdel.astype("<u1"),
             net.sproj.astype("<u2"), net.pre_ptr.astype("<u4")]
    raw = b"".join(b.tobytes() for b in blobs)
    mods = {k: dict(pop=m.pop.name, tonic=m.tonic, deadzone=m.deadzone, cap=m.cap, dip_gain=m.dip_gain, tau_level=m.tau_level,
                    deadzone_dip=m.deadzone_dip, tau_dip=m.tau_dip,
                    tau_tonic=m.tau_tonic) for k, m in net.modulators.items()}
    return dict(
        N=net.N, S=len(net.sw), pops=pops, projs=projs, mods=mods, syn_types=SYN_TYPES,
        pre_lag=net.pre_lag, refractory=net.refractory, every=net.consolidate_every,
        a_plus=net.a_plus, a_minus=net.a_minus,
        blob=base64.b64encode(gzip.compress(raw, 9)).decode("ascii"),
    )


def export(seed=0) -> dict:
    sk = build_skeleton(seed=seed)
    d = _net_dict(sk.net)
    d.update(n_act=N_ACT, n_stim=N_STIM, n_bins=N_BINS, bin_ms=BIN_MS, act_eff=T.ACT_EFF, shock_lc=S.SHOCK_LC)
    return d


def export_dil(seed=0, passes=3) -> dict:
    """The language network after hearing the project's three corpora
    (Turkish, English, the artificial language), plus its unlearned weights
    so the page can start a fresh baby."""
    from .. import dil
    net = dil.build(seed=seed)
    w0 = net.sw.astype("<f4").copy()
    rng = np.random.default_rng(seed)
    utts = [("".join(u)) for lang in ("tr", "en", "yapay") for u in dil.corpus(lang)]
    for _ in range(passes):
        for i in rng.permutation(len(utts)):
            dil.hear(net, utts[i])
            dil.silence(net)
    d = _net_dict(net)
    samples = {}
    for lang in ("tr", "en", "yapay"):
        samples[lang] = [" ".join(u) for u in dil.corpus(lang)[:12]]
    d.update(q={k: v for k, v in net.q.items()}, gain_s=[round(float(x), 4) for x in net.gain_s],
             heard=net.heard, samples=samples, trained=f"{passes} geçiş, {len(utts)} cümle",
             w0=base64.b64encode(gzip.compress(w0.tobytes(), 9)).decode("ascii"))
    return d


def build(out: pathlib.Path):
    data = export(0)
    try:
        sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:  # noqa: BLE001
        sha = "?"
    data["built"] = f"{sha} · {_dt.date.today().isoformat()}"
    page = (pathlib.Path(__file__).parent / "page.html").read_text(encoding="utf-8")
    html = page.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    dl = export_dil(0)
    html = html.replace("/*__DATA_DIL__*/null", json.dumps(dl, ensure_ascii=False, separators=(",", ":")))
    out.mkdir(parents=True, exist_ok=True)
    f = out / "mozaik-canli.html"
    f.write_text(html, encoding="utf-8")
    print(f"{f}  {f.stat().st_size / 1e6:.2f} MB  {data['N']} neurons, {data['S']} synapses")
    return f


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/canli")
    build(pathlib.Path(ap.parse_args().out))
