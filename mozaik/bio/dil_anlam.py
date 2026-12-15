"""Language track, stage D2: word-object mapping from cross-situational
statistics (Smith & Yu 2008; Yu & Smith 2007).

A baby hears words while seeing several objects, and nobody says which word
goes with which object. Within one scene the mapping is ambiguous; across
scenes, a word and its object keep turning up together while the other
pairings come and go. Infants (12-14 months) and adults pick up the mapping
from these co-occurrences alone.

Circuit added to the D1 auditory network (``dil.py``):
  OBJ    - a visual object representation (inferotemporal cortex): each
           object is a sparse random code computed from its identity, as for
           sounds; nothing about words is built into it.
  OBJ_FS - fast-spiking interneurons that keep object activity sparse.
  STG -> OBJ is plastic (coincidence Hebbian, soft bounds): sequence neurons
  that fire while an object is on view strengthen onto its neurons. In the
  brain this binding runs through the medial temporal lobe and anterior
  temporal cortex (Breitenstein 2005; Davis & Gaskell 2009); here it is one
  projection, which is a simplification and is written as one.

Test: the word is heard with nothing on view, and the object whose code is
most depolarised is the one the network "looks at". Nothing language-specific
is built in; the same network and settings are used for Turkish, English and
invented words.
"""
from __future__ import annotations

import numpy as np

from . import dil
from .engine import Population

# Settings, identical for every language. Tuned values are listed in
# mozaik/validation/holdout.py (BIO_TUNED, D2 rows).
PO = dict(n_o=300, k_o=20, drive_o=9.0, o_bias=-2.0, o_p=0.3, o_w0=0.002, o_lr=2e-4, o_wmax=0.3,
          o_inh=0.06, word_gap=150, scene_gap=300, test_tail=60)

# Child-directed object words, one list per language, in the same order of
# meaning (the order is not used by the network: pairings are drawn per
# subject).
WORDS = {
    "tr": ["top", "kedi", "elma", "araba", "kaşık", "balık", "köpek", "kuş", "ayakkabı",
           "bardak", "şapka", "masa", "kitap", "çiçek", "inek", "tavşan", "saat", "anahtar"],
    "en": ["ball", "cat", "apple", "car", "spoon", "fish", "dog", "bird", "shoe",
           "cup", "hat", "table", "book", "flower", "cow", "rabbit", "clock", "key"],
}


def pseudo_words(n=18, seed=11):
    """Invented words of 2-3 consonant-vowel syllables, as in the
    cross-situational experiments (their words were nonsense words)."""
    r = np.random.default_rng(seed)
    cons, vows = list("ptkbdgmnslrfvz"), list("aeiou")
    out = []
    while len(out) < n:
        w = "".join(r.choice(cons) + r.choice(vows) for _ in range(r.integers(2, 4)))
        if w not in out:
            out.append(w)
    return out


def words(lang, n):
    return (pseudo_words(n) if lang == "yapay" else WORDS[lang])[:n]


def add_object_pops(net, q, prefix=""):
    o, ofs = prefix + "OBJ", prefix + "OBJ_FS"
    net.add(Population(o, q["n_o"], "RS", q["o_bias"], 2.0, region="İnferotemporal korteks (nesne temsili)"))
    net.add(Population(ofs, 40, "FS", 1.0, 2.0, region="İnferotemporal korteks (ara nöronlar)"))
    net.obj_names = (o, ofs)


def add_object_connections(net, q):
    o, ofs = net.obj_names
    s = net.dil_names[1]
    net.connect(s, o, p=q["o_p"], w=q["o_w0"], delay=2, plastic="hebb", elig_rule="coinc", lr=q["o_lr"],
                w_max=q["o_wmax"], soft_bounds=True, tau_elig=30.0, fan_fixed=True,
                reference="Smith & Yu 2008; Breitenstein 2005")
    net.connect(o, ofs, p=0.2, w=0.03, delay=1, fan_fixed=True)
    net.connect(ofs, o, p=0.3, w=q["o_inh"], syn="gaba_a", delay=1, fan_fixed=True)


def add_object_layer(net, q, prefix=""):
    add_object_pops(net, q, prefix)
    add_object_connections(net, q)


def add_object_ear(net, q):
    net.ear_o = dil.Ear(q["n_o"], q["k_o"], 20)


def build(seed=0, **kw):
    """The D1 language network plus the object layer, on their own."""
    q = {**dil.P, **PO, **kw}
    from .engine import Network
    net = Network(seed=seed)
    dil.add_pops(net, q)
    add_object_layer(net, q)
    dil.add_connections(net, q)
    net.finalize()
    dil.add_ears(net, q, net.rng)
    add_object_ear(net, q)
    return net


def build_brain(seed=0, scale=None, **kw):
    """The whole brain, whose language network carries the object layer
    (``skeleton.DIL_OBJ_ON``): the same experiment on one brain."""
    return dil.build_brain(seed=seed, scale=scale, **kw)


def _show(net, objs):
    """Return a callable that drives the codes of the objects on view."""
    o = net.pops[net.obj_names[0]]
    idx = np.concatenate([net.ear_o.code("nesne:" + str(x)) for x in objs]) if objs else None
    d = net.q["drive_o"]

    def during():
        if idx is not None:
            o.ext[idx] += d
    return during


def scene(net, objs, said):
    """One training scene: the objects stay on view while each word is said
    once, in the given order, with short pauses."""
    q, on = net.q, _show(net, objs)
    for w in said:
        dil.hear(net, w, during=on)
        dil.silence(net, q["word_gap"], during=on)
    dil.silence(net, q["scene_gap"])


def look(net, w, choices):
    """Hear ``w`` with nothing on view; return the mean excitatory synaptic
    input (AMPA + NMDA conductance per neuron) that each choice's object code
    receives over the word and the moment after. Input, not voltage: a neuron
    that fires is reset, so its mean voltage would understate its drive."""
    q = net.q
    o = net.pops[net.obj_names[0]]
    acc = np.zeros(q["n_o"])
    n = [0]

    def during():
        acc[:] += net.g[0, o.sl] + net.g[1, o.sl]
        n[0] += 1
    plast = net.plasticity
    net.plasticity = False
    dil.hear(net, w, during=during)
    dil.silence(net, q["test_tail"], during=during)
    net.plasticity = plast
    dil.silence(net, q["scene_gap"])
    acc /= max(n[0], 1)
    return np.array([acc[net.ear_o.code("nesne:" + str(x))].mean() for x in choices])


def cross_situational(seed, lang="yapay", n_pairs=6, per_scene=2, reps=10, n_choices=2,
                      consistent=True, net=None, beyin=False, **kw):
    """Smith & Yu (2008) with infants: ``n_pairs`` word-object pairs, scenes of
    ``per_scene`` objects and as many words (spoken in random order), each pair
    in ``reps`` scenes. ``consistent=False`` is the control: the word heard
    with an object is redrawn every scene, so there is nothing to learn.
    Returns the share of test trials where the target object is looked at
    most, and the mean input difference (target minus others, relative to the
    mean input)."""
    rng = np.random.default_rng(10_000 + seed)
    net = net or (build_brain(seed=seed, **kw) if beyin else build(seed=seed, **kw))
    ws = words(lang, n_pairs)
    obj = rng.permutation(n_pairs)              # word i names object obj[i]
    # scenes: each pair appears ``reps`` times, never twice in one scene
    pool = []
    for _ in range(reps):
        pool.extend(rng.permutation(n_pairs).tolist())
    scenes = []
    while pool:
        sc = []
        for i in list(pool):
            if i not in sc:
                sc.append(i)
                pool.remove(i)
            if len(sc) == per_scene:
                break
        scenes.append(sc)
    for sc in scenes:
        objs = [obj[i] for i in sc]
        if consistent:
            said = [ws[i] for i in rng.permutation(sc)]
        else:
            said = [ws[i] for i in rng.choice(n_pairs, len(sc), replace=False)]
        scene(net, rng.permutation(objs).tolist(), said)
    hits, diffs = [], []
    for _ in range(2):                         # each word tested twice, as in the infant study
        for i in rng.permutation(n_pairs):
            others = rng.choice([j for j in range(n_pairs) if j != i], n_choices - 1, replace=False)
            choices = [obj[i]] + [obj[j] for j in others]
            v = look(net, ws[i], choices)
            hits.append(float(v[0] > v[1:].max()))
            diffs.append(float((v[0] - v[1:].mean()) / max(v.mean(), 1e-9)))
    return dict(seed=seed, lang=lang, beyin=beyin, per_scene=per_scene, n_pairs=n_pairs, consistent=consistent,
                correct=float(np.mean(hits)), diff=float(np.mean(diffs)), n_scenes=len(scenes))
