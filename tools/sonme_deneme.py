"""Fear conditioning + extinction probe (KARARLAR #101, #103).
Usage: PYTHONPATH=. python3 tools/sonme_deneme.py SEED [NAME=VALUE ...]
NAME=VALUE overrides a constant in mozaik.bio.skeleton (e.g. EXT_SRC=\"time\" FEAR_TIME=True).
Prints dopamine during conditioning, tone -> IL weights and per-block extinction rates."""
import sys, numpy as np
from mozaik.bio import skeleton as S, bulgular as B, tasks as T
B.OLCEK=3.0
def _ft(sk, stim=2, cs_ms=1000, shock=0.0, shock_ms=100, iti_ms=1500, strength=6.0, da_out=None):
    for _ in range(iti_ms): sk.step()
    cea=[]
    if S.FEAR_TIME: sk.start_cue(stim)
    for t in range(cs_ms):
        sk.stimulus(stim, strength)
        if shock and t >= cs_ms - shock_ms: sk.shock(shock)
        sk.step(); cea.append(sk.pop("CeA").spikes.mean()*1000)
        if da_out is not None: da_out.append(sk.pop("VTA_DA").spikes.mean()*1000)
    cea=np.array(cea); return float(cea[:cs_ms-shock_ms].mean()), cea
T.fear_trial=_ft
seed=int(sys.argv[1])
for a in sys.argv[2:]:
    k,v=a.split("="); setattr(S,k,type(getattr(S,k))(eval(v)))
sk = B._warm(B._build(seed=seed)); net=sk.net
il=[p for p in net.projs if p.post.name=="IL" and p.plastic]
def ilw():
    if S.EXT_SRC!="time": return np.mean(np.concatenate([net.sw[p.idx] for p in il])) if il else 0
    p=[p for p in il if p.pre.name=="HPC_time_2"][0]; pre=net.spre[p.idx]-net.pops["HPC_time_2"].sl.start
    ch=sk.time_chains[2]; late=np.isin(pre,np.concatenate([np.flatnonzero(np.asarray(ch[b])) if np.asarray(ch[b]).dtype==bool else np.asarray(ch[b]) for b in range(16,20)]))
    e=np.isin(pre,np.concatenate([np.flatnonzero(np.asarray(ch[b])) if np.asarray(ch[b]).dtype==bool else np.asarray(ch[b]) for b in range(0,4)]))
    return f"late {net.sw[p.idx][late].mean():.4f} early {net.sw[p.idx][e].mean():.4f}"
net.plasticity=False; pre=T.fear_trial(sk, stim=2)[0]; net.plasticity=True
dtr=[]
for i in range(12):
    da=[]; T.fear_trial(sk, stim=2, shock=10.0, da_out=da); T.fear_trial(sk, stim=3)
    dtr.append(np.array(da))
net.plasticity=False; pp=[T.fear_trial(sk, stim=2)[0] for _ in range(3)]; post=np.mean(pp); print('  post trials', np.round(pp,1)); net.plasticity=True
d=np.array(dtr); print(f"seed {seed} {' '.join(sys.argv[2:])} | cond DA early tone {d[:3,100:500].mean():.2f}/{d[-3:,100:500].mean():.2f} on {d[:3,0:100].mean():.2f}/{d[-3:,0:100].mean():.2f} shock {d[:3,900:].mean():.2f}/{d[-3:,900:].mean():.2f} ILw {ilw()}")
rows=[]
for i in range(30):
    da=[]; acc={n:[] for n in ("IL","ITC","BLA","LHb")}
    _st=sk.step
    def st():
        _st()
        for n in acc: acc[n].append(sk.pop(n).spikes.mean())
    sk.step=st
    c,ctr=T.fear_trial(sk, stim=2, da_out=da); sk.step=_st; da=np.array(da)
    rt={n:np.mean(acc[n][-1000:-100])*1000-np.mean(acc[n][:1400])*1000 for n in acc}
    rows.append((c, rt["IL"], rt["LHb"], rt["BLA"], da[0:100].mean(), ilw(), da[100:900].mean(), da[900:].mean(), ctr[600:900].mean()))
r=np.array(rows,dtype=object)
print('  first ext trials CeA', np.round(r[:8,0].astype(float),1), 'ILw', r[:4,5])
for a,b in ((0,5),(5,10),(10,20),(20,30)):
    x=r[a:b,:5].astype(float).mean(0); x=list(x)+[r[a,5]]+list(r[a:b,6:].astype(float).mean(0)); print(f"  ext {a:2d}-{b:2d}: CeA {x[0]:5.2f} IL {x[1]:5.2f} LHb {x[2]:5.2f} BLA {x[3]:5.2f} DAon {x[4]:5.2f} DAtone {x[6]:5.2f} DAdue {x[7]:5.2f} CeAlate {x[8]:5.2f} ILw {x[5]}")
net.plasticity=False; _e=[T.fear_trial(sk, stim=2) for _ in range(3)]; ext=np.mean([e[0] for e in _e]); print('  ext test CeA late', round(float(np.mean([e[1][600:900].mean() for e in _e])),2))
print(f"  pre {pre:.2f} post {post:.2f} ext {ext:.2f} left {(ext-pre)/(post-pre):.2f}", flush=True)
