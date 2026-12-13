"""Speed benchmark behind docs/GERCEKCILIK.md section 4: a random Izhikevich
network (80% excitatory), 100 synapses per neuron, ~2 Hz. Usage:
    python tools/bench_spiking.py 1000 10000 100000
"""
import time, sys, numpy as np, scipy.sparse as sp
def run(N, K=100, T=1.0, dt=0.5e-3, seed=0):
    rng=np.random.default_rng(seed)
    ne=int(0.8*N)
    a=np.r_[np.full(ne,0.02),np.full(N-ne,0.1)]; d=np.r_[np.full(ne,8.),np.full(N-ne,2.)]
    rows=rng.integers(0,N,N*K); cols=np.repeat(np.arange(N),K)
    w=np.where(rows<ne,0.5,-1.0)*rng.random(N*K)*(100/K)
    W=sp.csr_matrix((w,(cols,rows)),shape=(N,N))  # W[post,pre]
    Wt=W.T.tocsr()
    v=np.full(N,-65.); u=0.2*v; I_syn=np.zeros(N); nsp=0
    steps=int(T/dt); t0=time.time()
    for s in range(steps):
        I=I_syn+rng.normal(0,1,N)*5.0
        for _ in range(2):
            v+= 0.5*dt*1e3*(0.04*v*v+5*v+140-u+I)
            np.minimum(v,35,out=v)
        u+= dt*1e3*a*(0.2*v-u)
        f=np.flatnonzero(v>=30); nsp+=len(f)
        v[f]=-65.; u[f]+=d[f]
        I_syn*=np.exp(-dt/5e-3)
        if len(f): I_syn+=np.asarray(Wt[f].sum(axis=0)).ravel()*2
    wall=time.time()-t0
    return wall, nsp/N/T
for N in map(int,sys.argv[1:]):
    wall,rate=run(N)
    print(f"N={N:>7} synapses={N*100:>9}  1 s simulated = {wall:6.2f} s wall, mean rate {rate:5.1f} Hz")
