"""Language track, stage D1: a spiking auditory network that hears a raw
stream of symbols and, through spike-timing plasticity alone, learns which
sound tends to follow which. Word boundaries then show up where the network's
prediction of the next sound is weakest (Saffran, Aslin & Newport 1996).

Nothing language-specific is built in: no alphabet, no syllable list, no
dictionary, no rule. Every symbol, symbol pair and symbol triple gets a sparse
random code computed from its own UTF-8 bytes (``Ear``), so any script works
and a never-seen symbol simply gets a fresh code. The same network and the
same settings are used for every language.

Circuit (Hickok & Poeppel 2007; Mesgarani et al. 2014; Leonard et al. 2015):
  A1  - primary auditory cortex: a brief onset response to each sound.
  STG - superior temporal gyrus: slower neurons selective for short sound
        sequences (the last two and three sounds), answering ~12 ms later.
  FS  - fast-spiking interneurons: feedback and feed-forward inhibition.
  STG -> A1 is plastic (STDP): sequence neurons that are active just before a
  sound's A1 neurons fire strengthen onto them, so after learning they
  depolarise the A1 neurons of the sound that usually comes next. That
  depolarisation is the prediction we read out.

Honest limits: letters stand in for speech sounds (no acoustics yet), and the
network only learns transitions, not meaning. See docs/DIL.md.
"""
from __future__ import annotations

import pathlib

import numpy as np

from .engine import Network, Population

SYM_MS = 30          # one sound every 30 ms of brain time
GAP_MS = 300         # silence between utterances
DATA = pathlib.Path(__file__).parent / "veri" / "dil"


def _hash(s: str, salt: int) -> int:
    """FNV-1a over the UTF-8 bytes; mirrored exactly in the live page."""
    h = (2166136261 ^ (salt * 2654435761)) & 0xFFFFFFFF
    for b in s.encode("utf-8"):
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h or 1


class Ear:
    """Sparse random code (k of n neurons) for any string, from its bytes."""

    def __init__(self, n, k, salt=0):
        self.n, self.k, self.salt, self.cache = n, k, salt, {}

    def code(self, s):
        c = self.cache.get(s)
        if c is None:
            x, got = _hash(s, self.salt), []
            while len(got) < self.k:
                x ^= (x << 13) & 0xFFFFFFFF
                x ^= x >> 17
                x ^= (x << 5) & 0xFFFFFFFF
                i = x % self.n
                if i not in got:
                    got.append(i)
            c = self.cache[s] = np.array(sorted(got))
        return c


# Settings, identical for every language. Values marked tuned in
# mozaik/validation/holdout.py (BIO_TUNED, D1 rows) were chosen on the tuning
# seeds and are checked on the separate seed group.
P = dict(n_a=300, n_s=600, n_fs=60, k=15, p=0.3, w0=0.003, wmax=1.0, lr=3e-4, inh_w=0.08, drive=25.0,
         bias_a=-3.0, bias_s=-1.0, onset_ms=8, drive_s=14.0, ff_w=0.03, het=0.5, s_from=12, tri_g=0.5)


def add_pops(net, q, prefix=""):
    """Add the three language populations to ``net``. Their size does not
    follow the brain's scale (the language network is already wide)."""
    a, s, fs = prefix + "A1", prefix + "STG", prefix + "STG_FS"
    net.add(Population(a, q["n_a"], "RS", q["bias_a"], 2.0, region="İşitsel korteks (birincil)"))
    net.add(Population(s, q["n_s"], "RS", q["bias_s"], 2.0, region="Üst temporal girus (ses dizisi seçici)"))
    net.add(Population(fs, q["n_fs"], "FS", 1.0, 2.0, region="Üst temporal girus (ara nöronlar)"))
    net.dil_names = (a, s, fs)
    return net.dil_names


def add_connections(net, q):
    a, s, fs = net.dil_names
    net.connect(s, a, p=q["p"], w=q["w0"], delay=1, plastic="hebb", elig_rule="stdp", lr=q["lr"],
                w_max=q["wmax"], soft_bounds=True, tau_elig=30.0, fan_fixed=True,
                reference="Mesgarani 2014; Saffran 1996")
    net.connect(a, fs, p=0.2, w=0.03, delay=1, fan_fixed=True)
    net.connect(s, fs, p=0.2, w=q["ff_w"], delay=1, fan_fixed=True)          # feed-forward inhibition
    net.connect(fs, a, p=0.3, w=q["inh_w"], syn="gaba_a", delay=1, fan_fixed=True)


def add_ears(net, q, rng):
    net.q = q
    # unequal drive across sequence neurons, so they do not burst in lockstep
    net.gain_s = 1.0 + q["het"] * (2 * rng.random(q["n_s"]) - 1)
    net.ear_a = Ear(q["n_a"], q["k"], 0)       # single sounds -> A1
    net.ear_2 = Ear(q["n_s"], q["k"], 1)       # last two sounds -> STG
    net.ear_3 = Ear(q["n_s"], q["k"], 2)       # last three sounds -> STG
    net.heard = []                             # sounds heard so far, in order of first hearing


def build(seed=0, **kw):
    """The language network on its own (stage D1)."""
    q = {**P, **kw}
    net = Network(seed=seed)
    add_pops(net, q)
    add_connections(net, q)
    net.finalize()
    add_ears(net, q, net.rng)
    return net


def build_brain(seed=0, scale=None, **kw):
    """The whole brain with the language network wired in (roadmap step 7):
    the same experiments then run on one brain."""
    from . import skeleton as S
    sk = S.build_skeleton(seed=seed, scale=S_OLCEK() if scale is None else scale, dil=kw or None)
    return sk.net


def S_OLCEK():
    from .bulgular import OLCEK
    return OLCEK


def normalize(text: str) -> str:
    """Lower-case and keep letters only (any script). Spaces are dropped: the
    network must find the words itself."""
    return "".join(ch for ch in text.lower() if ch.isalpha())


def silence(net, ms=GAP_MS, during=None):
    for _ in range(ms):
        if during:
            during()
        net.step()


def hear(net, text, sym_ms=SYM_MS, during=None):
    """Play a stream of sounds. Returns ``pred``: for every position i, how
    strongly the network expected sound i+1 during the last 10 ms of sound i
    (mean depolarisation of its A1 code minus the mean over the other sounds
    it has heard, mV per neuron). ``during`` is called before every step
    (other input that goes on at the same time, e.g. an object on view)."""
    q = net.q
    a, s = net.pops[net.dil_names[0]], net.pops[net.dil_names[1]]
    pred = np.zeros(len(text))
    p1 = p2 = " "
    for ch in text:
        if ch not in net.heard:
            net.heard.append(ch)
    for i, ch in enumerate(text):
        ca = net.ear_a.code(ch)
        c2, c3 = net.ear_2.code(p1 + ch), net.ear_3.code(p2 + p1 + ch)
        cs = np.concatenate([c2, c3])
        gs = q["drive_s"] * np.concatenate([net.gain_s[c2], q["tri_g"] * net.gain_s[c3]])
        acc = np.zeros(q["n_a"])
        for t in range(sym_ms):
            if t < q["onset_ms"]:
                a.ext[ca] += q["drive"]
            if t >= q["s_from"]:
                s.ext[cs] += gs
            if during:
                during()
            net.step()
            if t >= sym_ms - 10:
                acc += net.v[a.sl]
        if i + 1 < len(text):
            nxt = text[i + 1]
            others = [c for c in net.heard if c != nxt]
            base = np.mean([acc[net.ear_a.code(c)].sum() for c in others]) if others else 0.0
            pred[i] = (acc[net.ear_a.code(nxt)].sum() - base) / (q["k"] * 10)
        p2, p1 = p1, ch
    return pred


def boundaries(pred):
    """A boundary after position j where the prediction of the next sound is a
    local minimum."""
    b = np.zeros(len(pred), bool)
    for j in range(len(pred)):
        left = pred[j - 1] if j > 0 else np.inf
        right = pred[j + 1] if j + 1 < len(pred) else np.inf
        b[j] = pred[j] < left and pred[j] < right
    return b


# ---------------------------------------------------------------- corpora
def corpus(lang: str):
    """Utterances as word lists. 'tr' and 'en' are short child-directed
    sentences written for this project; 'yapay' is generated."""
    if lang == "yapay":
        return artificial()
    lines = (DATA / f"{lang}.txt").read_text(encoding="utf-8").splitlines()
    return [[normalize(w) for w in l.split() if normalize(w)] for l in lines if l.strip()]


def artificial(n_sent=140, seed=7):
    """An invented language: 24 words of 2-3 syllables built from random
    consonant-vowel pairs, sentences of 2-6 words with Zipf-like word
    frequencies. Fixed seed, so every run hears the same language."""
    r = np.random.default_rng(seed)
    cons, vows = list("ptkbdgmnslrfvz"), list("aeiou")
    words = set()
    while len(words) < 24:
        words.add("".join(r.choice(cons) + r.choice(vows) for _ in range(r.integers(2, 4))))
    words = sorted(words)
    r.shuffle(words)
    f = 1.0 / np.arange(1, len(words) + 1)
    f /= f.sum()
    return [[words[i] for i in r.choice(len(words), r.integers(2, 7), p=f)] for _ in range(n_sent)]


# ---------------------------------------------------------------- experiments
SAFFRAN_WORDS = ("pabiku", "tibudo", "golatu", "daropi")
SAFFRAN_PARTS = ("kutibu", "dogola", "tudaro", "pigola")   # end of one word + start of the next


def _net(seed, beyin, kw):
    return build_brain(seed=seed, **kw) if beyin else build(seed=seed, **kw)


def saffran(seed, n_words=180, reps=6, beyin=False, **kw):
    """Saffran, Aslin & Newport (1996): hear a continuous stream of four
    nonsense words with no pauses, then test words vs part-words."""
    rng = np.random.default_rng(seed)
    seq, last = [], None
    for _ in range(n_words):
        w = rng.choice([x for x in SAFFRAN_WORDS if x != last])
        seq.append(w)
        last = w
    net = _net(seed, beyin, kw)
    hear(net, "".join(seq))
    net.plasticity = False

    def score(item):
        out = []
        for _ in range(reps):
            silence(net, 200)
            out.append(hear(net, item)[:-1].mean())
        return float(np.mean(out))

    return dict(words=[score(w) for w in SAFFRAN_WORDS], parts=[score(w) for w in SAFFRAN_PARTS])


def segmentation(lang, seed, passes=3, beyin=False, **kw):
    """Hear 80% of the utterances (``passes`` times, shuffled, 300 ms silence
    between), then mark boundaries in the unseen 20% without learning.
    Returns precision, recall and F1 against the true word boundaries, the F1
    of the same number of boundaries placed at random, and the mean
    prediction at true boundaries vs inside words."""
    sents = corpus(lang)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(sents))
    nt = len(sents) // 5
    test, train = perm[:nt], perm[nt:]
    net = _net(seed, beyin, kw)
    for _ in range(passes):
        for i in rng.permutation(train):
            hear(net, "".join(sents[i]))
            silence(net)
    net.plasticity = False
    preds, trues = [], []
    for i in test:
        w = sents[i]
        s = "".join(w)
        if len(s) < 3:
            continue
        a = hear(net, s)[:-1]
        tr = np.zeros(len(s) - 1, bool)
        c = 0
        for x in w[:-1]:
            c += len(x)
            tr[c - 1] = True
        preds.append(a)
        trues.append(tr)
        silence(net)

    def prf(pred_sets):
        tp = sum((p & t).sum() for p, t in zip(pred_sets, trues))
        fp = sum((p & ~t).sum() for p, t in zip(pred_sets, trues))
        fn = sum((~p & t).sum() for p, t in zip(pred_sets, trues))
        P_, R_ = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
        return P_, R_, 2 * P_ * R_ / max(P_ + R_, 1e-9)

    marks = [boundaries(a) for a in preds]
    P_, R_, F = prf(marks)
    rs = []
    for _ in range(200):
        rand = []
        for m, t in zip(marks, trues):
            x = np.zeros_like(t)
            x[rng.choice(len(t), min(int(m.sum()), len(t)), replace=False)] = True
            rand.append(x)
        rs.append(prf(rand)[2])
    A, T_ = np.concatenate(preds), np.concatenate(trues)
    return dict(P=P_, R=R_, F1=F, F1_rand=float(np.mean(rs)), at_b=float(A[T_].mean()), inside=float(A[~T_].mean()))


def twin(seed=0, **kw):
    """The language network on its own, wired exactly as inside the whole
    brain built with the same seed: same population and projection names, so
    the same random streams draw the same synapses and ear gains. Used to let
    the brain's language network listen to the corpora without running the
    rest of the brain (the live page starts from that experience)."""
    q = {**P, **kw}
    net = Network(seed=seed)
    add_pops(net, q, prefix="DIL_")
    add_connections(net, q)
    net.finalize()
    net.reset()
    add_ears(net, q, net.stream("gain", "DIL_STG"))
    return net


def listen_corpora(net, passes=3, seed=0, langs=("tr", "en", "yapay")):
    """Play every corpus sentence ``passes`` times in a shuffled order."""
    rng = np.random.default_rng(seed)
    utts = ["".join(u) for lang in langs for u in corpus(lang)]
    for _ in range(passes):
        for i in rng.permutation(len(utts)):
            hear(net, utts[i])
            silence(net)
    return len(utts)


def copy_learned(src, dst):
    """Copy the plastic language weights of ``src`` (a twin) into ``dst`` (the
    whole brain). The synapses must be the same ones, in the same order."""
    names = [p.name for p in src.projs if p.plastic]
    for name in names:
        a = next(p for p in src.projs if p.name == name)
        b = next(p for p in dst.projs if p.name == name)
        ia, ib = a.idx, b.idx
        assert len(ia) == len(ib)
        assert np.array_equal(src.spre[ia] - a.pre.offset, dst.spre[ib] - b.pre.offset)
        assert np.array_equal(src.spost[ia] - a.post.offset, dst.spost[ib] - b.post.offset)
        dst.sw[ib] = src.sw[ia]
    return names
