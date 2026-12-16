"""Known findings measured on the biological (spiking) layer.

The same yardstick as docs/DOGRULUK.md, but run on the spiking skeleton,
where behaviour has to emerge from neurons and synapses. Criteria are the
old ones where the task allows it; where they had to change, the row says so.

    python -m mozaik.bio.bulgular --out out/bio      # table + json
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from mozaik.bio import ortam
from mozaik.bio import tasks as T
from mozaik.bio.skeleton import build_skeleton

# Network scale: 3 = 10,950 neurons, ~1.2 million synapses (H1, KARARLAR #83);
# 1 = the earlier 3,650-neuron network. Set with --olcek or MOZAIK_OLCEK.
OLCEK = float(os.environ.get("MOZAIK_OLCEK", "3"))


def _build(**kw):
    return build_skeleton(scale=OLCEK, **kw)
from mozaik.bio.olcutler import KURALLAR, describe, holds

GECTI, KISMEN, KALDI = "✅ GEÇTİ", "🟡 KISMEN", "❌ KALDI"
PROB_PS = (0.0, 0.25, 0.5, 1.0)
MIN_DENEK_KURAL = 8     # below this, decisions use the subject mean only


def _collect(subs):
    """Per-subject dicts -> dict of lists, in subject order."""
    return {k: [d[k] for d in subs if k in d] for k in subs[0]}


def _warm(sk, ms=500):
    sk.step(ms)
    return sk


def _pavlov_dip(sk):
    sk.net.plasticity = False
    tr = np.mean([T.pavlov_trial(sk, reward=0.0) for _ in range(5)], axis=0)
    sk.net.plasticity = True
    w = tr[300 + 600: 300 + 600 + 300]          # 0-300 ms after expected reward
    w = np.convolve(w, np.ones(50) / 50, mode="valid")
    return tr[:300].mean() - w.min()


def pavlov_subject(seed, n_trials=100, n_ext=30, evre="yetiskin", cinsiyet=None):
    o = {}
    # control: the same probe on an untrained brain (no expectation yet)
    o["naive"] = _pavlov_dip(_warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet)))
    sk = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet))
    r = T.pavlov(sk, n_trials=n_trials)
    cue, rew, b = map(np.array, (r.da_cue, r.da_reward, r.da_base))
    o["first_rew"] = rew[0] - b[0]
    o["early_cue"] = cue[:10].mean() - b[:10].mean()
    o["late_cue"] = cue[-10:].mean() - b[-10:].mean()
    o["early_rew"] = rew[:10].mean() - b[:10].mean()
    o["late_rew"] = rew[-10:].mean() - b[-10:].mean()
    o["base"] = b[-10:].mean()
    # E1-01/02: lateral habenula (Matsumoto & Hikosaka 2007), last 10 rewarded trials
    hb = np.array(r.lhb_traces[-10:])
    hb_base = hb[:, :300].mean()
    o["hb_cue"] = hb[:, 300 + 100:300 + 400].mean() - hb_base
    o["hb_rew"] = hb[:, 300 + 600 + 30:300 + 600 + 230].mean() - hb_base
    # omission probes after training (no learning, so probes don't teach)
    o["dips"] = _pavlov_dip(sk)
    # extinction: reward withheld, learning on (V1-07)
    ext = T.pavlov(sk, n_trials=n_ext, reward=0.0)
    ec_, eb_ = np.array(ext.da_cue), np.array(ext.da_base)
    o["ext_cue_first"] = ec_[:5].mean() - eb_[:5].mean()
    o["ext_cue_last"] = ec_[-5:].mean() - eb_[-5:].mean()
    hx = np.array(ext.lhb_traces[:3])
    o["hb_omit"] = hx[:, 300 + 600 + 30:300 + 600 + 230].mean() - hx[:, :300].mean()
    tr0 = np.mean(ext.traces[:3], axis=0)
    w0 = np.convolve(tr0[300 + 600: 300 + 900], np.ones(50) / 50, mode="valid")
    o["ext_dip_first"] = w0.min() - tr0[:300].mean()
    return o


def pavlov_rows(subs):
    c = _collect(subs)
    first_rew, early_cue, late_cue, early_rew, late_rew = (c[k] for k in
        ("first_rew", "early_cue", "late_cue", "early_rew", "late_rew"))
    dips, naive = c["dips"], c["naive"]
    ext_cue_first, ext_cue_last, ext_dip_first = c["ext_cue_first"], c["ext_cue_last"], c["ext_dip_first"]
    m = lambda x: float(np.mean(x))
    out = []
    v = m(first_rew)
    out.append(dict(id="V1-01", ad="Beklenmedik ödülde dopamin patlaması",
                    sonuc=f"ilk denemede ödülde +{v:.1f} Hz",
                    olcut="ödülde taban çizgisinin en az 5 Hz üstü",
                    durum=GECTI if v >= 5 else KALDI))
    ec, lc, er, lr_ = m(early_cue), m(late_cue), m(early_rew), m(late_rew)
    ok_shift = lc > lr_ and er > ec
    ok_full = ok_shift and lr_ < 0.2 * er
    out.append(dict(id="V1-02", ad="Dopamin tepkisinin ödülden ipucuna kayması",
                    sonuc=f"ilk 10 deneme ipucu {ec:+.1f}/ödül {er:+.1f} Hz; son 10 ipucu {lc:+.1f}/ödül {lr_:+.1f} Hz",
                    olcut="başta ödül > ipucu; sonda ipucu > ödül ve ödül tepkisi başlangıcın %20'sinden az",
                    durum=GECTI if ok_full else (KISMEN if (ok_shift or lr_ < er) else KALDI)))
    out.append(dict(id="V1-03", ad="Tamamen beklenen ödüle tepki yok",
                    sonuc=f"son 10 denemede ödülde {lr_:+.1f} Hz",
                    olcut="eğitimden sonra ödüldeki tepkinin büyüklüğü 1 Hz altında (eski modelle aynı ölçüt)",
                    durum=GECTI if abs(lr_) < 1 else (KISMEN if abs(lr_) < 2 else KALDI)))
    d, d0 = m(dips), m(naive)
    out.append(dict(id="V1-04", ad="Beklenen ödül gelmezse tam beklenen anda düşüş",
                    sonuc=f"beklenen anda {d:.1f} Hz düşüş (eğitimsiz beyinde {d0:.1f} Hz)",
                    olcut="düşüş beklenen ödül anında, en az 2 Hz ve eğitimsiz beyindekinden en az 1 Hz büyük",
                    durum=GECTI if (d >= 2 and d - d0 >= 1) else (KISMEN if d - d0 >= 0.5 else KALDI)))
    c0, c1, fd = m(ext_cue_first), m(ext_cue_last), m(ext_dip_first)
    ok_dip = fd < -2.0
    ok_cue = c0 > 1.0 and c1 < 0.3 * c0
    out.append(dict(id="V1-07", ad="Sönme: ödül kesilince ipucu tepkisi ve değer söner",
                    sonuc=f"ipucu tepkisi {c0:+.1f} → {c1:+.1f} Hz (ilk/son 5 sönme denemesi); "
                          f"ilk sönme denemelerinde ödül anında {fd:+.1f} Hz",
                    olcut="ipucu tepkisi başlangıcın %30'unun altına iner ve ilk denemede ödül anında en az 2 Hz düşüş",
                    durum=GECTI if (ok_dip and ok_cue) else (KISMEN if (ok_dip or ok_cue) else KALDI)))
    ho, hr, hc = m(c["hb_omit"]), m(c["hb_rew"]), m(c["hb_cue"])
    out.append(dict(id="E1-01", ad="Beklenen ödül gelmeyince lateral habenula ateşlenir, gelince susar",
                    sonuc=f"ödül anında habenula: gelmeyince {ho:+.1f} Hz, gelince {hr:+.1f} Hz (ödülden önceki taban çizgisine göre)",
                    olcut="ödülsüzlükte en az 2 Hz artış ve ödülde düşüş (Matsumoto & Hikosaka 2007)",
                    durum=GECTI if (ho >= 2 and hr < 0) else (KISMEN if (ho > 0 and ho > hr) else KALDI)))
    out.append(dict(id="E1-02", ad="Ödülü haber veren ipucu lateral habenulayı susturur",
                    sonuc=f"öğrenmeden sonra ipucunda habenula {hc:+.1f} Hz",
                    olcut="ipucundan sonraki 100-400 ms'de en az 1 Hz düşüş (Matsumoto & Hikosaka 2007)",
                    durum=GECTI if hc <= -1 else (KISMEN if hc < 0 else KALDI)))
    return out


def probability_subject(seed, n_per=60, ps=PROB_PS, evre="yetiskin", cinsiyet=None):
    """Fiorillo 2003: four cues predict reward with different probabilities,
    trials interleaved."""
    sk = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet))
    rng = np.random.default_rng(seed + 31)
    order = np.repeat(np.arange(len(ps)), n_per)
    rng.shuffle(order)
    c_s = {p: [] for p in ps}
    r_s = {p: [] for p in ps}
    for i, k in enumerate(order):
        p = ps[k]
        r = 1.0 if rng.random() < p else 0.0
        tr = T.pavlov_trial(sk, stim=int(k), reward=r)
        b = tr[:300].mean()
        if i >= len(order) // 2:            # second half: after learning
            c_s[p].append(tr[330:430].mean() - b)
            if r:
                r_s[p].append(tr[930:1030].mean() - b)
    return dict(cue={p: np.mean(c_s[p]) for p in ps},
                rew={p: np.mean(r_s[p]) for p in ps if r_s[p]})


def probability_rows(subs, ps=PROB_PS):
    cue = {p: [d["cue"][p] for d in subs] for p in ps}
    rew = {p: [d["rew"][p] for d in subs if p in d["rew"]] for p in ps}
    c = np.array([np.mean(cue[p]) for p in ps])
    r = np.array([np.mean(rew[p]) for p in ps[1:]])
    ok_c, ok_r = bool(np.all(np.diff(c) > 0)), bool(np.all(np.diff(r) < 0))
    return [dict(id="V1-05", ad="Ödül olasılığına göre ölçeklenme",
                 sonuc="olasılık " + ", ".join(f"{p:g}" for p in ps) + "; ipucu: " +
                       ", ".join(f"{x:+.1f}" for x in c) + "; ödül (geldiyse): " +
                       ", ".join(f"{x:+.1f}" for x in r) + " Hz",
                 olcut="ipucu tepkisi olasılıkla artar, ödül tepkisi azalır (Fiorillo 2003)",
                 durum=GECTI if (ok_c and ok_r) else (KISMEN if (ok_c or ok_r) else KALDI))]


def bandit_subject(seed, n_trials=100, reversal=True, n_after=80, evre="yetiskin", cinsiyet=None):
    sk = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet))
    r = T.bandit(sk, (0.8, 0.2), n_trials=n_trials)
    c1, r1 = r.choices, r.rewards
    o = {}
    if reversal:
        # reversal (V1-10): the same brain goes on with the machines swapped;
        # only some subjects, to keep the CI run short
        c2 = T.bandit(sk, (0.2, 0.8), n_trials=n_after).choices
        o["post_early"] = float((c2[:5] == 1).mean())
        o["post_late"] = float((c2[-20:] == 1).mean())
    o["last"] = float((c1[-20:] == 0).mean())
    stay = c1[1:] == c1[:-1]
    win = r1[:-1]
    o["ws"] = stay[win].mean()
    o["ls"] = (~stay[~win]).mean()
    sw = c1[1:] != c1[:-1]
    o["sw_early"] = sw[:20].mean()
    o["sw_late"] = sw[-20:].mean()
    return o


def bandit_rows(subs):
    c = {k: [d[k] for d in subs if k in d] for k in
         ("last", "ws", "ls", "post_early", "post_late", "sw_early", "sw_late")}
    last, ws, ls, post_early, post_late, sw_early, sw_late = c.values()
    p, w, l = float(np.mean(last)), float(np.mean(ws)), float(np.mean(ls))
    pe, pl = float(np.mean(post_early)), float(np.mean(post_late))
    se, sl = float(np.mean(sw_early)), float(np.mean(sw_late))
    return [
        dict(id="V1-09", ad="İki seçenekli görevde iyi seçeneği öğrenme",
             sonuc=f"son 20 denemede %{100 * p:.0f} (tohumlar: {', '.join(f'%{100 * x:.0f}' for x in last)})",
             olcut="100 denemeden sonra iyi seçeneği %70'ten fazla seçer",
             durum=GECTI if p > 0.7 else (KISMEN if p > 0.55 else KALDI)),
        dict(id="V1-11", ad="Kazanınca kalma, kaybedince kalmaktan daha sık",
             sonuc=f"kazan-kal %{100 * w:.0f}, kaybet-kal %{100 * (1 - l):.0f}",
             olcut="kazan-kal, kaybet-kal oranından en az 5 puan yüksek",
             durum=GECTI if w - (1 - l) >= 0.05 else KALDI),
        dict(id="V1-12", ad="Kaybettikten sonra değiştirme oranı insan aralığında",
             sonuc=f"kaybet-değiştir %{100 * l:.0f}" + ("" if w - (1 - l) >= 0.05 else
                   " (kazanınca da aynı oranda değiştiriyor: seçim sonuca bağlı değil, rastgele)"),
             olcut="insanlarda yaklaşık %30-60, ve kazanınca daha az değiştirir (yoksa rastgele seçim de bu aralığa düşer)",
             durum=(GECTI if w - (1 - l) >= 0.05 else KISMEN) if 0.3 <= l <= 0.6 else KALDI),
        dict(id="V1-10", ad="Tersine çevirmede önce ısrar, sonra uyum",
             sonuc=f"değişimden sonraki ilk 5 denemede yeni iyi makine %{100 * pe:.0f}, "
                   f"son 20 denemede %{100 * pl:.0f} (tohumlar: {', '.join(f'%{100 * x:.0f}' for x in post_late)})",
             olcut="ilk 5 denemede yeni iyi seçenek < %50; 80 deneme sonra > %65 (ilk üç denekte)",
             durum=GECTI if (pe < 0.5 and pl > 0.65) else (KISMEN if (pe < 0.5 or pl > 0.65) else KALDI)),
        dict(id="V1-13", ad="Deneyim arttıkça keşif azalır",
             sonuc=f"ilk 20 denemede değiştirme %{100 * se:.0f}, 80-100 arası %{100 * sl:.0f}",
             olcut="baştaki değiştirme oranı en az 10 puan yüksek",
             durum=GECTI if se > sl + 0.1 else (KISMEN if se > sl else KALDI)),
    ]


# Wait between the shocks and the test (KARARLAR #115). A test taken right
# after the shocks reads a hot network: the stress tone has not come down, and
# the response is higher than the synapses alone explain. The extinction test
# comes 30 trials later, by which time the network has cooled, so comparing the
# two measured the cooling and called it extinction. Both tests now follow an
# equally long quiet period, so they are read from the same state. Measured:
# with the flags off the response is stable either way (16.2 -> 15.4, 9.9 ->
# 10.6, 11.6 -> 11.3 Hz over three seeds), so this changes no verdict; with two
# cues conditioned at once the difference is large.
FEAR_WASH_MS = 75000   # 30 trials' worth of quiet, the length of the extinction phase


def fear_subject(seed, n_train=12, n_ext=30, evre="yetiskin", cinsiyet=None):
    sk = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet))
    sk.net.plasticity = False
    o = {"pre_p": T.fear_trial(sk, stim=2)[0]}
    sk.net.plasticity = True
    for _ in range(n_train):
        T.fear_trial(sk, stim=2, shock=10.0)
        T.fear_trial(sk, stim=3)              # unpaired tone, never shocked
    for _ in range(FEAR_WASH_MS):             # let the stress tone come down
        sk.step()
    sk.net.plasticity = False
    o["post_p"] = np.mean([T.fear_trial(sk, stim=2)[0] for _ in range(3)])
    o["post_u"] = np.mean([T.fear_trial(sk, stim=3)[0] for _ in range(3)])
    # extinction: the conditioned tone alone, no shock (standard protocol)
    sk.net.plasticity = True
    for _ in range(n_ext):
        T.fear_trial(sk, stim=2)
    sk.net.plasticity = False
    o["ext_p"] = np.mean([T.fear_trial(sk, stim=2)[0] for _ in range(3)])
    o["ext_u"] = np.mean([T.fear_trial(sk, stim=3)[0] for _ in range(3)])
    return o


def fear_rows(subs, n_ext=30):
    c = _collect(subs)
    pre_p, post_p, post_u, ext_p, ext_u = (c[k] for k in ("pre_p", "post_p", "post_u", "ext_p", "ext_u"))
    a, b, c, d, e = map(lambda x: float(np.mean(x)), (pre_p, post_p, post_u, ext_p, ext_u))
    ok = b > 2 * max(a, 0.5) and b > 1.5 * c
    rows = [dict(id="V4-01a", ad="Korku koşullanması (öğrenme kısmı): şokla eşlenen ses donmayı artırır",
                 sonuc=f"merkezi amigdala: eşlenen ses {a:.1f} → {b:.1f} Hz, eşlenmeyen ses {c:.1f} Hz",
                 olcut="eşlenen sese tepki en az 2 katına çıkar ve eşlenmeyen sesin 1,5 katını geçer (eski ölçüt donma yüzdesiydi)",
                 durum=GECTI if ok else (KISMEN if b > 2 * max(a, 0.5) else KALDI))]
    gain, left = b - a, d - a
    frac = left / gain if gain > 0 else float("nan")
    ok2 = gain > 0 and frac < 0.2
    rows.append(dict(id="V4-01b", ad="Korku sönmesi: şoksuz seslerle korku tepkisi azalır",
                     sonuc=f"eşlenen ses: öğrenme sonu {b:.1f} Hz, {n_ext} şoksuz sesten sonra {d:.1f} Hz "
                           f"(öğrenmeyle gelen artışın %{100 * frac:.0f}'i kaldı); eşlenmeyen ses {c:.1f} → {e:.1f} Hz",
                     olcut="öğrenmeyle gelen artış beşte birin altına iner (eski modeldeki ölçütün karşılığı)",
                     durum=GECTI if ok2 else (KISMEN if gain > 0 and frac < 0.6 else KALDI)))
    return rows


EMP_LOW = 0.2   # trait value of the "callous" brain in E2-03 (EMPATI slider, KARARLAR #105)
VICDAN_W = 0.06   # ACC -> lateral habenula weight with the conscience link on (KARARLAR #107)


def _emp_test(sk, n=3):
    """Own pain, a pain face and a neutral face, learning off; mean response
    per region over ``n`` presentations."""
    sk.net.plasticity = False
    out = {}
    for name, kw in (("own", dict(pain=6.0)), ("other", dict(face=0)), ("neutral", dict(face=1))):
        rs = [T.empathy_trial(sk, **kw) for _ in range(n)]
        out[name] = {r: float(np.mean([x[r] for x in rs])) for r in T.EMP_REGIONS}
    sk.net.plasticity = True
    return out


def _emp_learn(sk, n_pair):
    """Early-life experience: a face showing pain is seen while the brain
    itself hurts; a neutral face is seen on other occasions, without pain."""
    for _ in range(n_pair):
        T.empathy_trial(sk, pain=6.0, face=0)
        T.empathy_trial(sk, face=1)


def empathy_subject(seed, n_pair=20, evre="yetiskin", cinsiyet=None):
    """E2 (Singer 2004; Decety 2013). The same subject twice: with the typical
    trait value and with the empathy slider turned low."""
    sk = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet))
    o = {"pre": _emp_test(sk)}
    _emp_learn(sk, n_pair)
    o["post"] = _emp_test(sk)
    lo = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet, empati=EMP_LOW))
    _emp_learn(lo, n_pair)
    o["low"] = _emp_test(lo)
    return o


def conscience_subject(seed, n_trials=100, n_pair=20, evre="yetiskin", cinsiyet=None):
    """E3 (Hernandez-Lallement 2020; Church 1959). The same subject twice: with
    the conscience link (anterior cingulate -> lateral habenula) on and off."""
    on = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet, vicdan=VICDAN_W))
    off = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet, vicdan=0.0))
    return {"on": T.harm_task(on, n_trials=n_trials, n_pair=n_pair),
            "off": T.harm_task(off, n_trials=n_trials, n_pair=n_pair)}


# How many spikes the motor cortex has to pile up before the brain is counted as
# having responded. The task's own default, 10, puts the response at 918-975 ms
# of a 1000 ms window, so between 2 and 18 of 60 trials never respond at all and
# drop out of the mean: a slow trial is recorded as a miss rather than as a slow
# response, which pushes the mean down by exactly the amount the finding looks
# for. At 5 the response lands near 510 ms with no trial missed, so a difference
# of tens of milliseconds can be read either way (KARARLAR #123).
FRUST_THETA = 5.0


def frustration_subject(seed, n_trials=60, evre="yetiskin", cinsiyet=None):
    """E1-03 (Amsel 1958). One brain, rewarded on three quarters of the trials;
    what matters is the response right after a reward failed to arrive."""
    sk = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet))
    return T.frustration_task(sk, n_trials=n_trials, theta=FRUST_THETA,
                              rng=np.random.default_rng(seed + 7))


def _frust_q(subs):
    """Per-subject key quantity of E1-03: how much the response time changes
    after an unrewarded trial. Negative means a faster (more vigorous) response."""
    return {"frust_rt": [d["rt_omit"] - d["rt_rew"] for d in subs]}


def frustration_rows(subs):
    rew = float(np.nanmean([d["rt_rew"] for d in subs]))
    omit = float(np.nanmean([d["rt_omit"] for d in subs]))
    diff = omit - rew
    vig = float(np.nanmean([d["vig_omit"] - d["vig_rew"] for d in subs]))
    miss = int(round(float(np.mean([d["n_no_resp"] for d in subs]))))
    return [dict(id="E1-03", ad="Hayal kırıklığı: beklenen ödül gelmeyince bir sonraki tepki "
                                "daha güçlü olur (Amsel 1958)",
                 sonuc=f"tepki süresi ödülden sonra {rew:.0f} ms, ödül gelmeyince {omit:.0f} ms "
                       f"(fark {diff:+.0f} ms); ilk {T.FRUST_VIGOR_MS} ms'de biriken motor etkinlik farkı "
                       f"{vig:+.2f} sivri/nöron; denek başına cevapsız deneme {miss}",
                 olcut="ödül gelmeyen denemenin ardından tepki süresi en az 20 ms kısalır",
                 durum=GECTI if diff <= -20 else (KISMEN if diff < 0 else KALDI))]


def _vic_q(subs):
    """Per-subject key quantities of E3."""
    return {
        "harm_on": [d["on"]["last20"] for d in subs],
        "harm_shift": [d["on"]["last20"] - d["off"]["last20"] for d in subs],
        "lhb_sel": [d["on"]["lhb_harm"] - d["on"]["lhb_safe"] for d in subs],
    }


def conscience_rows(subs):
    q = {k: float(np.nanmean(v)) for k, v in _vic_q(subs).items()}
    on = float(np.mean([d["on"]["last20"] for d in subs]))
    off = float(np.mean([d["off"]["last20"] for d in subs]))
    on0 = float(np.mean([d["on"]["first20"] for d in subs]))
    sel = q["lhb_sel"]
    rows = [dict(id="E3-01", ad="Ortağa zarar veren kolu seçmekten kaçınma: iki kol aynı ödülü verirken, "
                                "birinin ortağa acı verdiğini gören hayvan o kolu daha az seçer "
                                "(Hernandez-Lallement 2020; Church 1959)",
                 sonuc=f"zarar veren kolun payı: ilk 20 denemede %{int(round(100 * on0))}, "
                       f"son 20 denemede %{int(round(100 * on))}",
                 olcut="son 20 denemede zarar veren kolun payı yarının altına iner",
                 durum=GECTI if on < 0.5 else (KISMEN if on < on0 else KALDI))]
    rows.append(dict(id="E3-02", ad="Kaçınmayı yapan şey görülen acının ceza sinyaline dönüşmesidir: bağ kapalıyken "
                                    "aynı beyin kaçınmaz (Hernandez-Lallement 2020'de ortağı görmeyen denetim grubu)",
                     sonuc=f"son 20 denemede zarar veren kolun payı: bağ açıkken %{int(round(100 * on))}, "
                           f"kapalıyken %{int(round(100 * off))}",
                     olcut="bağ açıkken pay, kapalıyken olduğundan düşük",
                     durum=GECTI if on < off else KALDI))
    rows.append(dict(id="E3-03", ad="Ceza sinyali ortağın acısına özgüdür: lateral habenula yalnız zarar veren "
                                    "seçimden sonra ateşlenir (Matsumoto & Hikosaka 2009; Kim & Lee 2012)",
                     sonuc=f"yüz gösterilirken lateral habenula: zarar denemelerinde "
                           f"{float(np.mean([d['on']['lhb_harm'] for d in subs])):.0f} Hz, güvenli denemelerde "
                           f"{float(np.mean([d['on']['lhb_safe'] for d in subs])):.0f} Hz",
                     olcut="aradaki fark en az 5 Hz",
                     durum=GECTI if sel > 5 else (KISMEN if sel > 1 else KALDI)))
    return rows


def _emp_q(subs):
    """Per-subject key quantities of E2."""
    g = lambda d, ph, ev, r: d[ph][ev][r]
    q = {}
    q["ai_learn"] = [g(d, "post", "other", "AI") - g(d, "post", "neutral", "AI") for d in subs]
    q["acc_learn"] = [g(d, "post", "other", "ACC") - g(d, "post", "neutral", "ACC") for d in subs]
    q["ai_pre"] = [g(d, "pre", "other", "AI") - g(d, "pre", "neutral", "AI") for d in subs]
    q["s1_share"] = [g(d, "post", "other", "S1") / g(d, "post", "own", "S1") if g(d, "post", "own", "S1") > 0 else np.nan
                     for d in subs]
    q["own_minus_other"] = [g(d, "post", "own", "AI") - g(d, "post", "other", "AI") for d in subs]
    lo = [g(d, "low", "other", "AI") - g(d, "low", "neutral", "AI") for d in subs]
    q["low_cut"] = [1 - l / n if n > 0 else np.nan for l, n in zip(lo, q["ai_learn"])]
    q["low_own"] = [g(d, "low", "own", "AI") / g(d, "post", "own", "AI") - 1 if g(d, "post", "own", "AI") > 0 else np.nan
                    for d in subs]
    return q


def empathy_rows(subs):
    q = {k: float(np.nanmean(v)) for k, v in _emp_q(subs).items()}
    m = lambda ph, ev, r: float(np.mean([d[ph][ev][r] for d in subs]))
    ai, acc, pre, s1 = q["ai_learn"], q["acc_learn"], q["ai_pre"], q["s1_share"]
    ok1 = ai > 2 and acc > 2 and abs(pre) < 1 and s1 < 0.25
    rows = [dict(id="E2-01", ad="Başkasının ağrısı: ağrılı yüz ön insula ve ön singulatı etkinleştirir, "
                              "birincil somatosensoriyel korteksi etkinleştirmez (Singer 2004; Lamm 2011)",
                 sonuc=f"ağrılı yüz − nötr yüz: ön insula {ai:+.1f} Hz, ön singulat {acc:+.1f} Hz "
                       f"(öğrenmeden önce insula {pre:+.1f} Hz); S1'in ağrılı yüze tepkisi kendi ağrısındakinin "
                       f"%{int(round(100 * s1))}'i",
                 olcut="öğrenmeden sonra insula ve singulatta fark 2 Hz'i geçer, öğrenmeden önce 1 Hz'in altında; "
                       "S1 tepkisi kendi ağrısındakinin dörtte birinin altında",
                 durum=GECTI if ok1 else (KISMEN if ai > 2 else KALDI))]
    own, oth, neu = m("post", "own", "AI"), m("post", "other", "AI"), m("post", "neutral", "AI")
    ok2 = own > oth and oth - neu > 1
    rows.append(dict(id="E2-02", ad="Ön insulada kendi ağrısının tepkisi başkasının ağrısındakinden büyüktür; "
                                    "ikisi de nötr yüzün üstündedir (Singer 2004; Lamm 2011)",
                     sonuc=f"ön insula: kendi ağrısı {own:+.1f} Hz, ağrılı yüz {oth:+.1f} Hz, nötr yüz {neu:+.1f} Hz",
                     olcut="kendi > başkası ve başkası − nötr 1 Hz'i geçer",
                     durum=GECTI if ok2 else (KISMEN if own > oth or oth - neu > 1 else KALDI)))
    cut, lown = q["low_cut"], q["low_own"]
    ok3 = cut >= 0.5 and abs(lown) < 0.15
    rows.append(dict(id="E2-03", ad="Duygusuz kişilik ayarı: başkasının ağrısına insula tepkisi azalır, kendi ağrısına "
                                    "tepki korunur (Decety 2013; Marsh 2013)",
                     sonuc=f"empati sürgüsü {EMP_LOW:g} (tipik 1): ağrılı yüze öğrenilmiş insula tepkisi %{int(round(100 * cut))} "
                           f"azaldı; kendi ağrısına tepki %{int(round(100 * lown)):+d} değişti",
                     olcut="öğrenilmiş tepki en az yarıya iner, kendi ağrısına tepki %15'ten az değişir "
                           "(sürgü yalnız görülen ağrıyı kendi ağrısına bağlayan öğrenmeyi ayarlar; satır bunun "
                           "tutarlı çalıştığını sınar, kendiliğinden çıkan bir bulgu değildir)",
                     durum=GECTI if ok3 else (KISMEN if cut >= 0.3 else KALDI)))
    return rows


def _ssrt(go_rts, stop_by_ssd):
    """Integration method (Verbruggen et al. 2019): for each SSD with
    0 < p(respond) < 1, SSRT = the go RT at the p-th quantile minus the SSD;
    averaged over SSDs. Go omissions count as the longest RT."""
    go = np.sort(np.array([r if r is not None else T.GO_MAX_MS + T.MOTOR_DELAY_MS for r in go_rts], float))
    est = []
    for ssd, rts in stop_by_ssd.items():
        p = np.mean([r is not None for r in rts])
        if 0 < p < 1:
            n = min(max(int(np.ceil(p * len(go))) - 1, 0), len(go) - 1)
            est.append(go[n] - ssd)
    return float(np.mean(est)) if est else float("nan")


def _stop_block(sk, rng, n_go, ssds, n_per):
    kinds = [None] * n_go + [s for s in ssds for _ in range(n_per)]
    rng.shuffle(kinds)
    go, stop = [], {s: [] for s in ssds}
    for k in kinds:
        rt = T.stop_trial(sk, ssd=k)
        (go.append(rt) if k is None else stop[k].append(rt))
    return go, stop


STOP_SSDS = (200, 250, 300, 350, 400, 450)


def stop_subject(seed, n_go=20, ssds=STOP_SSDS, n_per=4, evre="yetiskin", cinsiyet=None):
    """Stop-signal task (V1-20-23). Each subject first learns, in the
    two-machine task with a sure machine, which action the go stimulus
    calls for; then plasticity is switched off and go and stop trials are
    mixed. V1-23 halves the right IFG -> STN pathway in the same brain."""
    sk = _warm(_build(seed=seed, evre=evre, cinsiyet=cinsiyet))
    T.bandit(sk, (1.0, 0.0), n_trials=60)
    sk.net.plasticity = False
    rng = np.random.default_rng(seed + 7)
    go, stop = _stop_block(sk, rng, n_go, ssds, n_per)
    ps = [float(np.mean([r is not None for r in stop[s]])) for s in ssds]
    g = [r for r in go if r is not None]
    f = [r for s in ssds for r in stop[s] if r is not None]
    o = dict(prow=ps, go_m=np.mean(g) if g else np.nan, fail_m=np.mean(f) if f else np.nan,
             ss=_ssrt(go, stop))
    for pr in sk.net.projs:
        if pr.pre.name == "rIFG" and pr.post.name.startswith("STN_"):
            pr.scale(0.5)
    go2, stop2 = _stop_block(sk, rng, n_go, ssds, n_per)
    o["ss_half"] = _ssrt(go2, stop2)
    return o


def stop_rows(subs, ssds=STOP_SSDS):
    c = _collect(subs)
    prow, go_m, fail_m, ss, ss_half = (c[k] for k in ("prow", "go_m", "fail_m", "ss", "ss_half"))
    pmean = np.mean(prow, 0)
    dp = float(pmean[-1] - pmean[0])
    gm, fm = float(np.nanmean(go_m)), float(np.nanmean(fail_m))
    s1, s2 = float(np.nanmean(ss)), float(np.nanmean(ss_half))
    return [
        dict(id="V1-20", ad="Dur sinyali geciktikçe durabilme azalır",
             sonuc="p(tepki): " + ", ".join(f"{x:.2f}" for x in pmean) + f" (dur gecikmesi {ssds[0]}-{ssds[-1]} ms)",
             olcut="gecikmeyle artar (en az 0.5 puan)",
             durum=GECTI if dp >= 0.5 else (KISMEN if dp > 0.2 else KALDI)),
        dict(id="V1-21", ad="Durdurulamayan tepkiler normal tepkilerden hızlı",
             sonuc=f"durdurulamayan {fm:.0f} ms, normal {gm:.0f} ms",
             olcut="durdurulamayan tepki süresi < normal tepki süresi",
             durum=GECTI if fm < gm else KALDI),
        dict(id="V1-22", ad="Durdurma süresi (SSRT) yaklaşık 200 ms",
             sonuc=f"SSRT = {s1:.0f} ms (denekler: {', '.join(f'{x:.0f}' for x in ss)})",
             olcut="sağlıklı yetişkinlerde ~150-300 ms",
             durum=GECTI if 150 <= s1 <= 300 else (KISMEN if 100 <= s1 <= 350 else KALDI)),
        dict(id="V1-23", ad="Sağ alt frontal korteks zayıflayınca durdurma yavaşlar",
             sonuc=f"SSRT {s1:.0f} → {s2:.0f} ms (sağ IFG → STN yolu yarıya indirilince, aynı beyinde)",
             olcut="rIFG gücü azalınca SSRT en az 20 ms uzar",
             durum=GECTI if s2 - s1 >= 20 else (KISMEN if s2 > s1 else KALDI)),
    ]


# Two-sided 95% Student t quantiles by degrees of freedom.
_T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26,
        10: 2.23, 11: 2.20, 12: 2.18, 13: 2.16, 14: 2.14, 15: 2.13, 16: 2.12, 17: 2.11,
        18: 2.10, 19: 2.09, 20: 2.09, 25: 2.06, 30: 2.04}


def ci95(xs):
    """Mean and 95% confidence interval over subjects (t distribution)."""
    x = np.asarray([v for v in xs if np.isfinite(v)], float)
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    m = float(x.mean())
    if len(x) < 2:
        return m, float("nan"), float("nan")
    df = len(x) - 1
    t = _T95.get(df) or _T95[max(k for k in _T95 if k <= df)]
    h = t * float(x.std(ddof=1)) / np.sqrt(len(x))
    return m, m - h, m + h


def _measures(by):
    """The key quantity of each finding, one value per subject, so the table
    can show how much it varies between simulated subjects (T1)."""
    P, B, F, S = (_collect(by[k]) for k in ("pavlov", "bandit", "fear", "stop"))
    E = _emp_q(by["empati"])
    V = _vic_q(by["vicdan"])
    R = _frust_q(by["hayal"])
    sub = lambda a, b: [x - y for x, y in zip(a, b)]
    frac = [(e - a) / (b - a) if b - a > 0 else np.nan for a, b, e in zip(F["pre_p"], F["post_p"], F["ext_p"])]
    return {
        "V1-01": ("ilk ödülde DA (Hz)", P["first_rew"]),
        "V1-02": ("son 10: ipucu − ödül (Hz)", sub(P["late_cue"], P["late_rew"])),
        "V1-03": ("son 10 ödülde DA (Hz)", P["late_rew"]),
        "V1-04": ("düşüş − eğitimsiz (Hz)", sub(P["dips"], P["naive"])),
        "V1-07": ("ilk sönmede ödül anı (Hz)", P["ext_dip_first"]),
        "E1-01": ("habenula: ödülsüz − ödüllü (Hz)", sub(P["hb_omit"], P["hb_rew"])),
        "E1-02": ("ipucunda habenula (Hz)", P["hb_cue"]),
        "V1-05": ("ipucu p=1 − p=0 (Hz)", [d["cue"][PROB_PS[-1]] - d["cue"][PROB_PS[0]] for d in by["prob"]]),
        "V1-09": ("son 20'de iyi seçim", B["last"]),
        "V1-11": ("kazan-kal − kaybet-kal", [w - (1 - l) for w, l in zip(B["ws"], B["ls"])]),
        "V1-12": ("kaybet-değiştir", B["ls"]),
        "V1-10": ("değişimden sonra son 20", B["post_late"]),
        "V1-13": ("değiştirme baş − son", sub(B["sw_early"], B["sw_late"])),
        "V4-01a": ("eşlenen ses artışı (Hz)", sub(F["post_p"], F["pre_p"])),
        "V4-01b": ("sönmeden sonra kalan pay", frac),
        "V1-20": ("p(tepki) son − ilk", [p[-1] - p[0] for p in S["prow"]]),
        "V1-21": ("normal − durdurulamayan (ms)", sub(S["go_m"], S["fail_m"])),
        "V1-22": ("SSRT (ms)", S["ss"]),
        "V1-23": ("SSRT artışı (ms)", sub(S["ss_half"], S["ss"])),
        "E2-01": ("insula: ağrılı − nötr yüz (Hz)", E["ai_learn"]),
        "E2-02": ("insula: kendi − başkası (Hz)", E["own_minus_other"]),
        "E2-03": ("duygusuz ayarda öğrenilmiş tepkinin azalan payı", E["low_cut"]),
        "E3-01": ("zarar kolunun payı, son 20 deneme", V["harm_on"]),
        "E3-02": ("zarar kolunun payı: bağ açık − kapalı", V["harm_shift"]),
        "E3-03": ("habenula: zarar − güvenli deneme (Hz)", V["lhb_sel"]),
        "E1-03": ("tepki süresi: ödülsüzden sonra − ödülden sonra (ms)", R["frust_rt"]),
    }


def _fmt(v):
    return "–" if not np.isfinite(v) else (f"{v:.2f}" if abs(v) < 10 else f"{v:.0f}")


def _job(args):
    fn, seed, kw = args
    t = time.time()
    out = fn(seed, **kw)
    print(f"{fn.__name__} denek {seed}: {time.time() - t:.0f} s", flush=True)
    return out


def plan(quick=False, separate=False, n_subj=None):
    """The (task, subject) jobs of one seed group. n_subj sets the number of
    subjects for every task (T1: 12-20); without it the older, smaller counts
    are used."""
    if n_subj:
        seeds = bseeds = sseeds = tuple(range(n_subj))
        n_rev = n_subj
    else:
        seeds = (0,) if quick else (0, 1)
        # Choice behaviour varies a lot between simulated subjects (one subject
        # can drift to the poor machine for a block), so the two-machine task
        # uses six subjects; two gave too noisy an estimate (KARARLAR #74).
        bseeds = (0,) if quick else tuple(range(6))
        sseeds = (0,) if quick else (0, 1, 2)
        n_rev = 1 if quick else 3
    off = 0
    if separate:
        from ..validation.holdout import TEST_OFFSET
        off = TEST_OFFSET
    return [
        ("bandit", bandit_subject, [(s + off, dict(n_trials=40 if quick else 100, reversal=i < n_rev,
                                                   n_after=30 if quick else 80)) for i, s in enumerate(bseeds)]),
        ("stop", stop_subject, [(s + off, dict(n_go=10 if quick else 20, n_per=2 if quick else 4)) for s in sseeds]),
        ("pavlov", pavlov_subject, [(s + off, dict(n_trials=40 if quick else 100, n_ext=10 if quick else 30)) for s in seeds]),
        ("fear", fear_subject, [(s + off, dict(n_train=4 if quick else 12, n_ext=10 if quick else 30)) for s in seeds]),
        ("prob", probability_subject, [(s + off, dict(n_per=20 if quick else 60)) for s in seeds]),
        # last, so the job numbers of the older tasks stay the same
        ("empati", empathy_subject, [(s + off, dict(n_pair=8 if quick else 20)) for s in seeds]),
        ("vicdan", conscience_subject, [(s + off, dict(n_trials=20 if quick else 100,
                                                       n_pair=8 if quick else 20)) for s in seeds]),
        ("hayal", frustration_subject, [(s + off, dict(n_trials=20 if quick else 60)) for s in seeds]),
    ]


def execute(groups, workers=None, shard=None):
    """Run the jobs (all, or every n-th starting at i for shard=(i, n)).
    Returns {job index: result}."""
    jobs = [(fn, s, kw) for _, fn, lst in groups for s, kw in lst]
    idx = list(range(len(jobs)))
    if shard:
        i, n = shard
        idx = idx[i::n]
    workers = workers or int(os.environ.get("MOZAIK_WORKERS", "0")) or os.cpu_count() or 1
    todo = [jobs[k] for k in idx]
    if workers > 1 and len(todo) > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(min(workers, len(todo))) as pool:
            res = pool.map(_job, todo, chunksize=1)
    else:
        res = [_job(j) for j in todo]
    return dict(zip(idx, res))


def aggregate(groups, results, quick=False):
    res = [results[k] for k in range(sum(len(lst) for _, _, lst in groups))]
    by, i = {}, 0
    for name, _, lst in groups:
        by[name] = res[i:i + len(lst)]
        i += len(lst)
    rows = []
    rows += pavlov_rows(by["pavlov"])
    rows += probability_rows(by["prob"])
    rows += bandit_rows(by["bandit"])
    rows += fear_rows(by["fear"], n_ext=10 if quick else 30)
    rows += stop_rows(by["stop"])
    rows += empathy_rows(by["empati"])
    rows += conscience_rows(by["vicdan"])
    rows += frustration_rows(by["hayal"])
    meas = _measures(by)
    for r in rows:
        if r["id"] in meas:
            name, xs = meas[r["id"]]
            m, lo, hi = ci95(xs)
            r["olcum"] = dict(ad=name, denekler=[float(x) for x in xs], ort=m, alt=lo, ust=hi)
            rule = KURALLAR.get(r["id"])
            # The interval rule needs enough subjects to mean anything (T1).
            if rule and len(xs) >= MIN_DENEK_KURAL:
                ok = bool(holds(rule, lo, hi))
                r["olcum"]["kural"] = describe(rule)
                r["olcum"]["kural_tutuyor"] = ok
                if r["durum"] == GECTI and not ok:
                    r["durum"] = KISMEN
    return rows


def run_all(quick=False, separate=False, workers=None, n_subj=None):
    """Every (task, subject) pair is an independent job, so subjects run in
    parallel processes; the per-part random streams make each subject's
    result the same whether it runs alone or beside others."""
    t0 = time.time()
    groups = plan(quick, separate, n_subj)
    return aggregate(groups, execute(groups, workers), quick), time.time() - t0


def table(rows):
    from ..validation.holdout import bio_tuned_ids
    tuned = bio_tuned_ids()
    lines = ["| Kimlik | Bulgu | Sonuç | Ölçüt | Denekler arası (%95 güven aralığı) | Ayarlı değer | Durum |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        o = r.get("olcum")
        g = (f"{o['ad']}: {_fmt(o['ort'])} [{_fmt(o['alt'])}, {_fmt(o['ust'])}], n={len(o['denekler'])}"
             if o else "–")
        if o and "kural" in o:
            g += f"; kural ({o['kural']}): {'tutuyor' if o['kural_tutuyor'] else 'tutmuyor'}"
        lines.append(f"| {r['id']} | {r['ad']} | {r['sonuc']} | {r['olcut']} | {g} | "
                     f"{'evet' if r['id'] in tuned else 'hayır'} | {r['durum']} |")
    return "\n".join(lines)


def write(rows, out, separate, secs, not_=""):
    os.makedirs(out, exist_ok=True)
    md = table(rows) + (f"\n\n{not_}" if not_ else "")
    n = sum(r["durum"] == GECTI for r in rows)
    grp = "ayrı grup (ayarda kullanılmamış tohumlar)" if separate else "ayar grubu"
    head = f"Biyolojik katman, {grp}: {n}/{len(rows)} bulgu geçti ({secs:.0f} s)\n\n"
    open(os.path.join(out, "biyolojik.md"), "w").write(head + md + "\n")
    json.dump(rows, open(os.path.join(out, "biyolojik.json"), "w"), ensure_ascii=False, indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(head + md)
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        open(summ, "a").write("## " + head + md + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/bio")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--ayri-grup", action="store_true",
                    help="ayarda hiç kullanılmamış ayrı tohum grubu (holdout.TEST_OFFSET)")
    ap.add_argument("--denek", type=int, default=0, help="her görevde denek sayısı (ör. 12)")
    ap.add_argument("--olcek", type=float, default=None, help="ağ ölçeği (3 = 10.950 nöron, 1 = eski 3.650)")
    ap.add_argument("--parca", default="", help="i/n: işlerin yalnız bu parçasını çalıştır, sonucu kaydet")
    ap.add_argument("--birlestir", nargs="*", default=None,
                    help="--parca ile kaydedilmiş sonuç dosyalarını birleştirip tabloyu yap")
    a = ap.parse_args()
    global OLCEK
    if a.olcek is not None:
        OLCEK = a.olcek
    groups = plan(a.quick, a.ayri_grup, a.denek or None)
    if a.parca:
        import pickle
        i, n = map(int, a.parca.split("/"))
        t0 = time.time()
        res = execute(groups, shard=(i, n))
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, f"parca-{i}-{n}.pkl"), "wb") as fh:
            pickle.dump(dict(res=res, secs=time.time() - t0, ortam=ortam.kayit()), fh)
        return
    if a.birlestir is not None:
        import pickle
        res, secs, env = {}, 0.0, []
        for f in a.birlestir:
            with open(f, "rb") as fh:
                d = pickle.load(fh)
            res.update(d["res"])
            secs = max(secs, d["secs"])
            env.append(d.get("ortam"))
        write(aggregate(groups, res, a.quick), a.out, a.ayri_grup, secs, ortam.birlestir(env))
        return
    t0 = time.time()
    rows = aggregate(groups, execute(groups), a.quick)
    write(rows, a.out, a.ayri_grup, time.time() - t0, ortam.birlestir([ortam.kayit()]))


if __name__ == "__main__":
    main()
