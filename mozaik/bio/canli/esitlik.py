"""Python and phone engine parity (roadmap step 5, T2).

The live page runs a JavaScript copy of mozaik/bio/engine.py on the network
exported from Python. This check runs the same protocol in both engines on
the same network (same seed, same synapses) and compares each population's
firing rate in each phase. The two engines draw their noise from different
random generators, so the comparison is statistical: each engine runs the
protocol K times with different noise, and a population passes when the
difference of the means is within three standard errors plus 10 % of the
larger rate and 0.3 Hz. Action channels compete and which one wins at rest
is chance, so their populations are compared as sorted pairs.

    python -m mozaik.bio.canli.esitlik --page out/deneme/mozaik-canli.html --out out/esitlik
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import tempfile

import numpy as np

from ..skeleton import N_ACT, build_skeleton

# (name, ms, what happens each step); the first phase is not compared
PHASES = [("yerlesme", 500, None), ("dinlenme", 1000, None), ("uyaran", 500, "stim"),
          ("sonrasi", 500, None), ("odul", 500, "reward")]
REWARD_MS = 100
ACTION_POPS = ("M1", "STR_D1", "STR_D2", "GPe", "STN", "GPi", "TH_mot")
PASS_SHARE = 0.9     # share of populations that must pass in every phase (written before the first run)

JS = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const m = html.match(/<script>([\s\S]*)<\/script>/);
let src = m[1].replace(/main\(\)\.catch\([\s\S]*$/, "");
const fake = () => new Proxy(function(){}, { get: (t, k) => k === "style" ? {} : k === "classList" ? { add(){}, remove(){} } : fake(), set: () => true, apply: () => fake() });
global.document = { getElementById: () => fake(), createElement: () => fake(), querySelectorAll: () => [], body: {} };
global.getComputedStyle = () => ({ color: "#000" }); global.devicePixelRatio = 1; global.requestAnimationFrame = () => {};
src += `
(async () => {
  await unpack(); D.every = 1e12; setup();   // learning off, as in the Python run
  const P = JSON.parse(process.argv[3]), REW = +process.argv[4], K = +process.argv[5], runs = [];
  for (let j = 0; j < K; j++) {
  seed = (12345 + 7919 * j) | 0; resetState(); const out = {};
  for (const [name, ms, what] of P) {
    const c = {}; for (const p of D.pops) c[p.name] = 0;
    for (let t = 0; t < ms; t++) {
      if (what === "stim") stimulus(0);
      if (what === "reward" && t < REW) reward(1);
      step();
      for (const p of D.pops) { let s = 0; for (let i = p.offset; i < p.offset + p.n; i++) s += SPK[i]; c[p.name] += s; }
    }
    out[name] = c;
  }
  runs.push(out); }
  process.stdout.write(JSON.stringify(runs));
})().catch(e => { console.error("ERR", e.stack); process.exit(1); });`;
const tmp = require("path").join(require("os").tmpdir(), "mozaik_esitlik_page.js");
fs.writeFileSync(tmp, src);
require(tmp);
"""


K_RUNS = 6          # noise seeds per engine


def python_counts(seed=0, scale=3.0, k_runs=K_RUNS):
    """``k_runs`` runs of the protocol on one network, each with its own noise."""
    sk = build_skeleton(seed=seed, scale=scale)
    net = sk.net
    net.plasticity = False
    runs = []
    for j in range(k_runs):
        net._noise_rng = {p: np.random.default_rng([seed, 991, j, i]) for i, p in enumerate(net.pops)}
        net._noise_i = net._noise_block
        net.reset()
        out = {}
        for name, ms, what in PHASES:
            c = {p: 0 for p in net.pops}
            for t in range(ms):
                if what == "stim":
                    sk.stimulus(0)
                if what == "reward" and t < REWARD_MS:
                    sk.reward(1.0)
                net.step()
                for p, pop in net.pops.items():
                    c[p] += int(net.spikes[pop.sl].sum())
            out[name] = c
        runs.append(out)
    sizes = {p: pop.n for p, pop in net.pops.items()}
    return runs, sizes


def js_counts(page, k_runs=K_RUNS):
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "esitlik.js"
        f.write_text(JS)
        r = subprocess.run(["node", str(f), str(page), json.dumps(PHASES), str(REWARD_MS), str(k_runs)],
                           capture_output=True, text=True, check=True, timeout=3600)
    return json.loads(r.stdout)


def _families(sizes):
    """Action channels compete: which channel wins at rest is chance (it is
    decided by the noise), so their populations are compared as the sorted
    pair (the more active channel with the more active one). Every other
    population is compared by name."""
    fam, seen = [], set()
    for p in sizes:
        base, _, k = p.rpartition("_")
        if base in ACTION_POPS and k.isdigit():
            if base not in seen:
                seen.add(base)
                fam.append((base, [f"{base}_{a}" for a in range(N_ACT)]))
        else:
            fam.append((p, [p]))
    return fam


def _rates(runs, name, members, sizes, T):
    """Per run: rates of the members, sorted high to low (one value for a single population)."""
    return np.array([sorted((r[name][m] / (sizes[m] * T) for m in members), reverse=True) for r in runs])


def compare(py, js, sizes):
    rows, summary = [], {}
    fam = _families(sizes)
    for name, ms, _ in PHASES[1:]:
        T = ms / 1000.0
        ok_n = tot = 0
        for label, members in fam:
            a, b = _rates(py, name, members, sizes, T), _rates(js, name, members, sizes, T)
            for j in range(a.shape[1]):
                ma, mb = a[:, j].mean(), b[:, j].mean()
                se = np.sqrt(a[:, j].var(ddof=1) / len(a) + b[:, j].var(ddof=1) / len(b))
                tol = 3 * se + 0.1 * max(ma, mb) + 0.3
                ok = bool(abs(ma - mb) <= tol)
                ok_n += int(ok)
                tot += 1
                lab = label if len(members) == 1 else f"{label} ({'daha etkin' if j == 0 else 'daha az etkin'} kanal)"
                rows.append(dict(evre=name, topluluk=lab, n=sizes[members[0]], python=round(float(ma), 2),
                                 js=round(float(mb), 2), fark=round(float(mb - ma), 2), tolerans=round(float(tol), 2),
                                 tutuyor=ok))
        summary[name] = (ok_n, tot)
    return rows, summary


def write(rows, summary, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / "esitlik.json").write_text(json.dumps(dict(satirlar=rows, ozet=summary), ensure_ascii=False, indent=1))
    passed = all(k / n >= PASS_SHARE for k, n in summary.values())
    L = [f"## Python ve telefon motoru eşitliği (yol haritası adım 5)", "",
         "Aynı ağ (tohum 0, 10.950 nöron), aynı deney, iki motor. Gürültü iki motorda farklı rastgele "
         "üreteçten geldiği için karşılaştırma istatistiksel: bir topluluk, ateşleme farkı şansın açıklayabileceği "
         f"kadarsa tutuyor: her motorda gürültüsü farklı {K_RUNS} koşu, ortalamalar arasındaki fark 3 standart hata artı büyük hızın %10'u artı 0,3 Hz içinde olmalı. "
         "Eylem kanalları (motor korteks, striatum, GPe, STN, GPi, motor talamus) birbiriyle yarıştığı için hangi kanalın dinlenmede kazandığı şansa bağlı; "
         "bu topluluklar 'daha etkin kanal' ve 'daha az etkin kanal' olarak karşılaştırılıyor. "
         f"Ölçüt: her evrede toplulukların en az %{100 * PASS_SHARE:.0f}'i tutmalı. Bu oran ilk koşudan önce yazıldı; "
         "karşılaştırma yöntemi (tek koşu yerine çok koşu, kanal sıralaması) ilk koşudan sonra değişti, nedeni KARARLAR #92'de. Öğrenme kapalı.", "",
         "| Evre | Tutan topluluk | Durum |", "|---|---|---|"]
    for name, (k, n) in summary.items():
        L.append(f"| {name} | {k}/{n} | {'✅' if k / n >= PASS_SHARE else '❌'} |")
    L += ["", f"**Sonuç: {'eşit' if passed else 'eşit değil'}.**", ""]
    bad = [r for r in rows if not r["tutuyor"]]
    if bad:
        L += ["Tutmayan satırlar (Hz):", "", "| Evre | Topluluk | n | Python | Telefon | Fark | Tolerans |", "|---|---|---|---|---|---|---|"]
        for r in sorted(bad, key=lambda r: -abs(r["fark"]))[:40]:
            L.append(f"| {r['evre']} | {r['topluluk']} | {r['n']} | {r['python']} | {r['js']} | {r['fark']} | {r['tolerans']} |")
    (out / "esitlik.md").write_text("\n".join(L) + "\n")
    return passed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True)
    ap.add_argument("--out", default="out/esitlik")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    py, sizes = python_counts(a.seed)
    js = js_counts(a.page)
    rows, summary = compare(py, js, sizes)
    passed = write(rows, summary, pathlib.Path(a.out))
    print((pathlib.Path(a.out) / "esitlik.md").read_text())
    print("PASS" if passed else "FAIL")
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
