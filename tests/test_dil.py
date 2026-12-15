"""Language network wired into the whole brain (roadmap step 7)."""
import numpy as np

from mozaik.bio import dil
from mozaik.bio import skeleton as S


def _spikes(net, names, steps=300):
    out = []
    for _ in range(steps):
        net.step()
        out.append(np.concatenate([net.spikes[net.pops[n].sl] for n in names]))
    return np.array(out)


def test_language_network_is_in_the_brain():
    net = S.build_skeleton(seed=0, scale=1).net
    a, s, fs = net.dil_names
    assert (net.pops[a].n, net.pops[s].n, net.pops[fs].n) == (dil.P["n_a"], dil.P["n_s"], dil.P["n_fs"])
    # its size and weights do not follow the brain's scale
    assert S.build_skeleton(seed=0, scale=3).net.pops[s].n == dil.P["n_s"]


def test_rest_of_brain_unchanged_while_nothing_is_heard():
    """Adding the language network changes nothing else in a silent room: same
    wiring, same noise, same spikes."""
    on = S.build_skeleton(seed=3, scale=1).net
    old = S.DIL_ON
    try:
        S.DIL_ON = False
        off = S.build_skeleton(seed=3, scale=1).net
    finally:
        S.DIL_ON = old
    names = list(off.pops)
    assert np.array_equal(_spikes(on, names), _spikes(off, names))


def test_hearing_in_the_brain_reaches_hippocampus_and_pfc():
    net = dil.build_brain(seed=0, scale=1)
    pred = dil.hear(net, "pabikutibudo" * 3)
    assert pred.shape == (36,) and np.all(np.isfinite(pred))
    a, s, _ = net.dil_names
    assert any(p.pre is net.pops[s] and p.post is net.pops["HPC_CA3"] for p in net.projs)
    assert any(p.pre is net.pops[s] and p.post is net.pops["PFC"] for p in net.projs)


def test_twin_holds_the_brains_language_synapses():
    """The live page lets a twin of the language network listen to the
    corpora and copies what it learned into the whole brain: the twin must
    draw the very same synapses and ear gains, at every brain scale."""
    tw = dil.twin(0)
    for scale in (1, 3):
        net = S.build_skeleton(seed=0, scale=scale).net
        assert np.array_equal(tw.gain_s, net.gain_s)
        tw.sw[:] = np.arange(len(tw.sw)) * 1e-6
        names = dil.copy_learned(tw, net)
        assert names == ["DIL_STG->DIL_A1"]
        a = next(p for p in tw.projs if p.name == names[0])
        b = next(p for p in net.projs if p.name == names[0])
        assert np.array_equal(net.sw[b.idx], tw.sw[a.idx])
