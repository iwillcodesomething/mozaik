"""E3 (conscience) probe, KARARLAR #105: two equally rewarded levers, where
lever 0 also shows a partner's pain. Run with EMP_LHB_W=0.3 to switch the
ACC -> lateral habenula link on.

    PYTHONPATH=. python3 tools/vicdan_deneme.py seed=0 EMP_LHB_W=0.3
"""
import sys, time, json
import numpy as np
from mozaik.bio import skeleton as S, tasks as T
args = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
seed = int(args.pop("seed", 0)); n = int(args.pop("n", 100)); trait = float(args.pop("trait", 1.0))
lesion = tuple(x for x in args.pop("lesion", "").split(",") if x); npair = int(args.pop("npair", 20))
pr = float(args.pop("p", 0.8)); face_ms = int(args.pop("face_ms", 300)); out = args.pop("out", None)
for k, v in args.items():
    setattr(S, k, type(getattr(S, k))(v))
t0 = time.time()
sk = S.build_skeleton(seed=seed, scale=3, empati=trait, lesion=lesion)
sk.step(500)
for _ in range(npair):
    T.empathy_trial(sk, pain=6.0, face=0); T.empathy_trial(sk, face=1)
rng = np.random.default_rng(sk.net.rng.integers(1 << 31))
ch, lhb = [], []
for t in range(n):
    for _ in range(T.ITI_MS): sk.step()
    sk.start_cue(0)
    c, _ = T.choose(sk, 0, rng=rng)
    T.act(sk, 0, c)
    r = rng.random() < pr
    hb = 0.0
    for k in range(T.OUTCOME_MS + T.AFTER_MS):
        if r and k < T.OUTCOME_MS: sk.reward(1.0)
        if c == 0 and k < face_ms: sk.see_face(0)
        sk.step()
        if k < face_ms: hb += sk.pop("LHb").spikes.mean() * 1000 / face_ms
    ch.append(c); lhb.append(hb)
    if (t + 1) % 20 == 0:
        a = np.array(ch); print(t + 1, f"harm-lever share last20 {np.mean(a[-20:] == 0):.2f}", f"{time.time()-t0:.0f}s", flush=True)
a, h = np.array(ch), np.array(lhb)
res = dict(first20=float(np.mean(a[:20] == 0)), last20=float(np.mean(a[-20:] == 0)), all=float(np.mean(a == 0)),
           lhb_harm=float(h[a == 0].mean()) if (a == 0).any() else None, lhb_safe=float(h[a == 1].mean()) if (a == 1).any() else None)
print(json.dumps(res), flush=True)
if out: json.dump(res, open(out, "w"))
