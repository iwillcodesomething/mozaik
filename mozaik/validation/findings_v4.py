"""V4 findings: emotion (amygdala, insula, anterior cingulate, ventromedial
PFC, hypothalamus and the cortisol axis). Every experiment runs on the
whole current circuit."""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from ..circuits import build_latest
from ..tasks import fear as fe
from ..tasks import flanker as fl
from ..tasks import gamble as gm
from ..tasks import horizon as hz
from ..tasks import memory as mm
from .findings_v1 import _fig, _status
from .registry import Result, finding

N_FEAR = 12       # rats per fear group
N_GAMBLE = 12     # people per gamble group
N_FLANKER = 8     # people in the flanker task (200 trials each)
N_HORIZON = 10    # people in the horizon task
N_EMO = 8         # people per emotional memory group
LESION = dict(lesion=True)
A, B = 0, 1
DAY = fe.DAY
N_ACQ, N_EXT, N_TEST = 8, 20, 4


# ----------------------------------------------------------------------
# Fear conditioning, extinction and relapse
# ----------------------------------------------------------------------
def _fear_run(seed, acq_ctx=A, ext_ctx=A, test_ctx=A, test_gap=DAY, n_ext=N_EXT,
              between=None, **kw):
    b = build_latest(seed=seed, **kw)
    acq = fe.block(b, N_ACQ, acq_ctx, 1.0, first_gap=DAY)
    ext = fe.block(b, n_ext, ext_ctx, 0.0, first_gap=DAY) if n_ext else np.zeros(0)
    if between is not None:
        between(b)
    test = fe.block(b, N_TEST, test_ctx, 0.0, first_gap=test_gap)
    return acq, ext, test


def _group(n=N_FEAR, **kw):
    rows = [_fear_run(s, **kw) for s in range(n)]
    return tuple(np.array([r[i] for r in rows]) for i in range(3))


@lru_cache(maxsize=None)
def fear_groups():
    return {
        "AAA": _group(),
        "ABA": _group(acq_ctx=A, ext_ctx=B, test_ctx=A),
        "ABB": _group(acq_ctx=A, ext_ctx=B, test_ctx=B),
        "ABA, hipokampus baskılı": _group(acq_ctx=A, ext_ctx=B, test_ctx=A,
                                         hippocampus=LESION),
        "ABB, hipokampus baskılı": _group(acq_ctx=A, ext_ctx=B, test_ctx=B,
                                         hippocampus=LESION),
        "AAA, IL lezyonu": _group(vmpfc=LESION),
    }


def _freeze_curve(ax, acq, ext, test, label, color):
    y = np.concatenate([acq.mean(0), ext.mean(0), test[:, :1].mean(0)])
    x = np.arange(len(y))
    ax.plot(x[:N_ACQ], fe.freezing(y[:N_ACQ]), "o-", color=color, ms=3, label=label)
    ax.plot(x[N_ACQ:N_ACQ + ext.shape[1]], fe.freezing(y[N_ACQ:N_ACQ + ext.shape[1]]),
            "o-", color=color, ms=3, alpha=0.6)
    ax.plot(x[-1] + 1, fe.freezing(y[-1]), "s", color=color, ms=7)


@finding("V4-01", "V4", "Korku koşullanması ve sönmesi",
         "LeDoux 2000; Milad & Quirk 2002", "ayarlandı")
def f_fear_conditioning():
    acq, ext, test = fear_groups()["AAA"]
    a_end, e_first, e_end = acq[:, -2:].mean(), ext[:, 0].mean(), ext[:, -3:].mean()
    ok = a_end > 0.6 and e_first > 0.6 and e_end < 0.2 * a_end
    fig, ax = _fig()
    _freeze_curve(ax, acq, ext, test, "aynı kafes (AAA)", "tab:red")
    ax.axvline(N_ACQ - 0.5, color="gray", ls=":", lw=1)
    ax.set_xlabel(f"deneme (1-{N_ACQ}: ses + şok, sonra yalnız ses; kare: ertesi gün)")
    ax.set_ylabel("donma (%)")
    ax.set_title("Korku koşullanması ve sönme")
    return Result(_status(ok),
                  f"öğrenme sonu donma %{fe.freezing(a_end):.0f}; sönmenin ilk denemesi "
                  f"%{fe.freezing(e_first):.0f}, son denemeleri %{fe.freezing(e_end):.0f}",
                  f"{N_ACQ} ses-şok eşleşmesinden sonra donma %60'tan fazla; şoksuz seslerle "
                  "öğrenme sonunun beşte birinin altına iner", fig,
                  note="Amigdala (BLA) sesi şoka bağlıyor; şok gelmeyince oluşan negatif "
                       "hata hem kısa süreli bir baskı hem de vmPFC'de (IL) kalıcı bir sönme "
                       "izi öğretiyor. Öğrenme hızları bu eğri için seçildi.")


@finding("V4-06", "V4", "Korkuda bağlam yenilenmesi: sönme başka kafeste olunca korku geri gelir",
         "Bouton & Bolles 1979; Bouton 2004", "kendiliğinden")
def f_fear_renewal():
    g = fear_groups()
    aba, abb = g["ABA"][2][:, 0].mean(), g["ABB"][2][:, 0].mean()
    ok = aba > abb + 0.15
    return Result(_status(ok),
                  f"donma: A'da test %{fe.freezing(aba):.0f}, B'de test %{fe.freezing(abb):.0f}",
                  "öğrenme kafesine (A) dönünce donma, sönme kafesindekinden en az 15 "
                  "puan yüksek", _renewal_fig(g),
                  note="Sönme izi bağlama bağlı öğreniliyor (hipokampusun bağlam kodu "
                       "vmPFC'ye gidiyor); korku izi ise bağlamdan büyük ölçüde bağımsız.")


def _renewal_fig(g):
    names = ["ABA", "ABB", "ABA, hipokampus baskılı", "ABB, hipokampus baskılı"]
    vals = [fe.freezing(g[n][2][:, 0].mean()) for n in names]
    fig, ax = _fig()
    ax.bar(range(4), vals, color=["tab:red", "0.6", "tab:orange", "0.8"])
    ax.set_xticks(range(4), ["ABA", "ABB", "ABA\nhip. baskılı", "ABB\nhip. baskılı"],
                  fontsize=8)
    ax.set_ylabel("ilk test sesinde donma (%)")
    ax.set_title("Korkunun bağlamla yenilenmesi (öğrenme A, sönme B)")
    return fig


@finding("V4-07", "V4", "Hipokampus baskılanınca korku yenilenmesi kaybolur",
         "Corcoran & Maren 2001; Hobin, Ji & Maren 2006", "kendiliğinden")
def f_fear_renewal_lesion():
    g = fear_groups()
    aba_l = g["ABA, hipokampus baskılı"][2][:, 0].mean()
    abb_l = g["ABB, hipokampus baskılı"][2][:, 0].mean()
    aba = g["ABA"][2][:, 0].mean()
    ok = aba_l < abb_l + 0.1 and aba_l < aba - 0.15
    return Result(_status(ok),
                  f"baskılı: A'da test %{fe.freezing(aba_l):.0f}, B'de test %{fe.freezing(abb_l):.0f}; "
                  f"normal A'da test %{fe.freezing(aba):.0f}",
                  "baskılıda A ile B testi arasındaki fark 10 puandan az ve A testi "
                  "normalden en az 15 puan düşük", _renewal_fig(g),
                  note="Hipokampus olmadan bağlam ayrımı yapılamıyor, sönme izi her yerde "
                       "geçerli oluyor. Kaynaklarda tartışmalı: kalıcı lezyonlarla "
                       "yenilenmenin korunduğu çalışmalar da var (Frohardt ve ark. 2000).")


@finding("V4-09", "V4", "IL (vmPFC) lezyonu: sönme oturumda olur ama ertesi gün hatırlanmaz",
         "Quirk, Russo, Barron & Lebron 2000; Milad & Quirk 2002", "kendiliğinden")
def f_il_lesion():
    g = fear_groups()
    acq, ext, test = g["AAA, IL lezyonu"]
    _, ext_n, test_n = g["AAA"]
    within = ext[:, -3:].mean() < 0.5 * ext[:, 0].mean()
    recall, recall_n = test[:, 0].mean(), test_n[:, 0].mean()
    ok = within and recall > recall_n + 0.2
    fig, ax = _fig()
    _freeze_curve(ax, *g["AAA"], "normal", "k")
    _freeze_curve(ax, acq, ext, test, "IL lezyonu", "tab:purple")
    ax.axvline(N_ACQ - 0.5, color="gray", ls=":", lw=1)
    ax.set_xlabel("deneme (kare: ertesi gün sönme hatırlama testi)")
    ax.set_ylabel("donma (%)")
    ax.legend()
    ax.set_title("vmPFC (IL) lezyonu ve sönme hatırlama")
    return Result(_status(ok),
                  f"lezyonlu: sönme %{100 * ext[:, 0].mean():.0f} → "
                  f"%{100 * ext[:, -3:].mean():.0f}, ertesi gün %{fe.freezing(recall):.0f}; normal "
                  f"ertesi gün %{fe.freezing(recall_n):.0f}",
                  "lezyonluda donma oturum içinde yarıdan fazla azalır, ertesi gün normalden "
                  "en az 20 puan yüksektir", fig,
                  note="Oturum içi düşüş amigdaladaki kısa süreli baskıdan geliyor; bu "
                       "saatler içinde siliniyor. Kalıcı sönme izi IL'de.")


@finding("V4-11", "V4", "Korkuda kendiliğinden geri dönüş: sönmeden sonra zaman geçince korku kısmen döner",
         "Pavlov 1927; Quirk 2002; Rescorla 2004", "kendiliğinden")
def f_fear_recovery():
    res = recovery_experiment()
    acq_end = np.mean([v[0][:, -2:].mean() for v in res.values()])
    test = {k: v[2][:, 0].mean() for k, v in res.items()}
    imm, late = test["hemen (2 dk)"], test["7 gün"]
    ok = late > imm + 0.1 and late < acq_end
    fig, ax = _fig()
    ax.bar(range(3), [fe.freezing(v) for v in test.values()],
           color=["0.6", "tab:blue", "tab:purple"])
    ax.axhline(fe.freezing(acq_end), color="k", ls=":", lw=1, label="öğrenme sonu")
    ax.set_xticks(range(3), list(test.keys()))
    ax.set_xlabel("sönmeden sonra geçen süre")
    ax.set_ylabel("ilk test sesinde donma (%)")
    ax.legend()
    ax.set_title("Korkunun kendiliğinden geri dönüşü")
    return Result(_status(ok),
                  "donma: " + ", ".join(f"{k} %{fe.freezing(v):.0f}" for k, v in test.items())
                  + f" (öğrenme sonu %{fe.freezing(acq_end):.0f})",
                  "7 gün sonra donma, hemen test edilene göre en az 10 puan yüksek ve "
                  "öğrenme sonunun altında", fig,
                  note="Kısa süreli baskı (amigdalada, yarı ömrü ~2 saat) silinince "
                       "korkunun bir kısmı döner; IL'deki kalıcı iz geri kalanını tutar. "
                       "Model geri dönüşü 1 günde tamamlıyor, 1 gün ile 7 gün aynı çıkıyor; "
                       "insanda ve sıçanda geri dönüş haftalar boyunca artmaya devam eder.")


@lru_cache(maxsize=None)
def recovery_experiment():
    out = {}
    for name, gap in (("hemen (2 dk)", fe.ITI), ("1 gün", DAY), ("7 gün", 7 * DAY)):
        out[name] = _group(test_gap=gap)
    return out


@lru_cache(maxsize=None)
def reinstatement_experiment():
    def shocks(ctx_):
        def f(b):
            for i in range(3):
                fe.trial(b, ctx_, 1.0, elapsed=DAY if i == 0 else fe.ITI, tone=False)
        return f
    return {"şok A'da": _group(between=shocks(A)),
            "şok B'de": _group(between=shocks(B)),
            "şok yok": _group()}


@finding("V4-08", "V4", "Yeniden başlatma: sönmeden sonra habersiz şoklar korkuyu geri getirir (aynı kafeste)",
         "Rescorla & Heth 1975; Bouton & Bolles 1979", "kendiliğinden")
def f_reinstatement():
    res = reinstatement_experiment()
    t = {k: v[2][:, 0].mean() for k, v in res.items()}
    ok = t["şok A'da"] > t["şok yok"] + 0.2 and t["şok B'de"] < t["şok A'da"] - 0.2
    fig, ax = _fig()
    ax.bar(range(3), [fe.freezing(v) for v in t.values()],
           color=["tab:red", "tab:orange", "0.6"])
    ax.set_xticks(range(3), list(t.keys()))
    ax.set_ylabel("A'daki ilk test sesinde donma (%)")
    ax.set_title("Sönmeden sonra 3 habersiz şok, ertesi gün test")
    return Result(_status(ok),
                  "donma: " + ", ".join(f"{k} %{fe.freezing(v):.0f}" for k, v in t.items()),
                  "test kafesinde verilen şoklar donmayı şoksuza göre en az 20 puan artırır; "
                  "başka kafeste verilen şoklar artırmaz (en az 20 puan daha düşük)", fig,
                  note="Şoklar kafesin kendisini korkutucu yapıyor; bağlam korkusu sesin "
                       "korkusuyla toplanıyor. Bu yüzden etki yalnızca aynı kafeste çıkıyor.")


@lru_cache(maxsize=None)
def blocking_experiment():
    out = {}
    for name, first in (("engelleme", (0,)), ("kontrol", (2,))):
        vals = []
        for s in range(N_FEAR):
            b = build_latest(seed=s)
            for i in range(N_ACQ):
                fe.trial(b, A, 1.0, elapsed=DAY if i == 0 else fe.ITI, cues=first)
            for i in range(N_ACQ):
                fe.trial(b, A, 1.0, elapsed=DAY if i == 0 else fe.ITI, cues=(0, 1))
            vals.append(fe.trial(b, B, 0.0, elapsed=DAY, cues=(1,))["tone"])
        out[name] = np.array(vals)
    return out


@finding("V4-04", "V4", "Korkuda engelleme: önceden şoku haber veren ses, yeni sesin öğrenilmesini engeller",
         "Kamin 1969", "kendiliğinden")
def f_fear_blocking():
    r = blocking_experiment()
    blk, ctl = r["engelleme"].mean(), r["kontrol"].mean()
    ok = blk < 0.5 * ctl
    fig, ax = _fig()
    ax.bar([0, 1], [fe.freezing(blk), fe.freezing(ctl)], color=["tab:blue", "0.6"])
    ax.set_xticks([0, 1], ["önce X→şok, sonra XY→şok", "önce Z→şok, sonra XY→şok"],
                  fontsize=8)
    ax.set_ylabel("Y sesine donma (%)")
    ax.set_title("Kamin engellemesi (yeni kafeste test)")
    return Result(_status(ok),
                  f"Y'ye donma: engelleme %{fe.freezing(blk):.0f}, kontrol %{fe.freezing(ctl):.0f}",
                  "engelleme grubunda Y'ye donma kontrolün yarısından az", fig,
                  note="Amigdalanın öğrenmesi tahmin hatasıyla (Rescorla-Wagner gibi): "
                       "şok zaten bekleniyorsa yeni ses öğrenilmiyor.")


@lru_cache(maxsize=None)
def intensity_experiment():
    out = {}
    for us in (0.3, 0.6, 1.0):
        vals = []
        for s in range(N_FEAR):
            b = build_latest(seed=s)
            fe.block(b, N_ACQ, A, us, first_gap=DAY)
            vals.append(fe.trial(b, B, 0.0, elapsed=DAY)["tone"])
        out[us] = np.array(vals)
    return out


@finding("V4-05", "V4", "Şok şiddeti arttıkça koşullanmış korku artar",
         "Annau & Kamin 1961", "kendiliğinden")
def f_fear_intensity():
    r = intensity_experiment()
    m = [r[k].mean() for k in sorted(r)]
    ok = m[0] < m[1] < m[2] and m[2] > 2 * m[0]
    fig, ax = _fig()
    ax.plot(sorted(r), [fe.freezing(v) for v in m], "o-", color="tab:red")
    ax.set_xlabel("şok şiddeti (göreli)")
    ax.set_ylabel("ertesi gün sese donma (%)")
    ax.set_title("Şok şiddeti ve korku")
    return Result(_status(ok),
                  "donma: " + ", ".join(f"şiddet {k:g}: %{fe.freezing(v):.0f}" for k, v in zip(sorted(r), m)),
                  "şiddet arttıkça donma sürekli artar; en güçlü şokta en zayıfın iki "
                  "katından fazla", fig)


@lru_cache(maxsize=None)
def tone_context_experiment():
    out = {}
    for name, hc in (("normal", None), ("hipokampus lezyonu", LESION)):
        tone, cont = [], []
        for s in range(N_FEAR):
            b = build_latest(seed=s, hippocampus=hc)
            fe.block(b, N_ACQ, A, 1.0, first_gap=DAY)
            cont.append(fe.trial(b, A, 0.0, elapsed=DAY, tone=False)["context"])
            tone.append(fe.trial(b, B, 0.0, elapsed=fe.ITI)["tone"])
        out[name] = (np.array(tone), np.array(cont))
    return out


@finding("V4-10", "V4", "Hipokampus lezyonu bağlam korkusunu bozar, sese korku kalır",
         "Phillips & LeDoux 1992; Kim & Fanselow 1992", "kendiliğinden")
def f_tone_context():
    r = tone_context_experiment()
    (tn, cn), (tl, cl) = r["normal"], r["hipokampus lezyonu"]
    ok = abs(tl.mean() - tn.mean()) < 0.15 * tn.mean() + 0.05 and cl.mean() < 0.3 * cn.mean() \
        and cn.mean() > 0.15
    fig, ax = _fig()
    x = np.arange(2)
    ax.bar(x - 0.2, [fe.freezing(tn.mean()), fe.freezing(cn.mean())], 0.4, color="k",
           label="normal")
    ax.bar(x + 0.2, [fe.freezing(tl.mean()), fe.freezing(cl.mean())], 0.4,
           color="tab:red", label="hipokampus lezyonu")
    ax.set_xticks(x, ["sese donma (yeni kafes)", "kafese donma (ses yok)"])
    ax.set_ylabel("donma (%)")
    ax.legend()
    ax.set_title("Ses korkusu ve bağlam korkusu")
    return Result(_status(ok),
                  f"sese: normal %{fe.freezing(tn.mean()):.0f}, lezyonlu %{fe.freezing(tl.mean()):.0f}; "
                  f"kafese: normal %{fe.freezing(cn.mean()):.0f}, lezyonlu %{fe.freezing(cl.mean()):.0f}",
                  "lezyonlularda sese donma normale yakın (fark %15'ten az), kafese donma "
                  "normalin %30'unun altında; normalde kafese donma %15'ten fazla", fig,
                  note="Kafesin bütün olarak temsili hipokampusta kuruluyor; amigdala bunu "
                       "şokla eşleştiriyor. Ses ise amigdalaya doğrudan geliyor.")


@lru_cache(maxsize=None)
def bechara_experiment():
    out = {}
    rng0 = np.random.default_rng(4242)
    for name, kw in (("normal", {}), ("amigdala lezyonu", dict(amygdala=LESION)),
                     ("hipokampus lezyonu", dict(hippocampus=LESION))):
        cr, dec = [], []
        for s in range(N_FEAR):
            b = build_latest(seed=s, **kw)
            hc = b.regions["hippocampus"]
            P = mm.make_pairs(np.random.default_rng(s + 99), 1, hc.mem_size, hc.mem_k)
            for i in range(N_ACQ):
                fe.trial(b, A, 1.0, elapsed=DAY if i == 0 else fe.ITI, pattern=P)
            cr.append(fe.trial(b, B, 0.0, elapsed=3600.0)["tone"])
            half = P.shape[1] // 2
            cue = P.copy()
            cue[:, half:] = 0.0
            r = b.step({"recall_cue": cue})["neocortex"]["recalled"]
            dec.append(float((r[0, half:] * P[0, half:]).sum() / hc.mem_k >= 0.8))
        out[name] = (np.array(cr), np.array(dec))
    del rng0
    return out


@finding("V4-12", "V4", "Amigdala/hipokampus çift ayrışması: korku tepkisi ile 'ne olduğunu bilme' ayrı",
         "Bechara ve ark. 1995", "kendiliğinden")
def f_bechara():
    r = bechara_experiment()
    cr = {k: v[0].mean() for k, v in r.items()}
    dec = {k: v[1].mean() for k, v in r.items()}
    ok = (cr["normal"] > 0.3 and dec["normal"] > 0.7
          and cr["amigdala lezyonu"] < 0.2 * cr["normal"] and dec["amigdala lezyonu"] > 0.7
          and cr["hipokampus lezyonu"] > 0.7 * cr["normal"] and dec["hipokampus lezyonu"] < 0.3)
    fig, axes = _fig(n=2, w=3.4)
    names = list(r)
    cols = ["k", "tab:red", "tab:blue"]
    axes[0].bar(range(3), [fe.freezing(cr[n]) for n in names], color=cols)
    axes[0].set_title("koşullanmış korku tepkisi", fontsize=9)
    axes[0].set_ylabel("donma / deri iletkenliği (%)")
    axes[1].bar(range(3), [100 * dec[n] for n in names], color=cols)
    axes[1].set_title("sesin şoku haber verdiğini hatırlama", fontsize=9)
    axes[1].set_ylabel("doğru (%)")
    for ax in axes:
        ax.set_xticks(range(3), ["normal", "amigdala\nlezyonu", "hipokampus\nlezyonu"],
                      fontsize=8)
    return Result(_status(ok),
                  "; ".join(f"{n}: tepki %{fe.freezing(cr[n]):.0f}, hatırlama %{100 * dec[n]:.0f}"
                            for n in names),
                  "amigdala lezyonunda tepki normalin %20'sinin altında ama hatırlama "
                  "korunur (%70+); hipokampus lezyonunda tepki korunur (%70+), hatırlama "
                  "%30'un altında", fig,
                  note="Bechara'nın hastaları insandı ve tepki deri iletkenliğiyle ölçüldü; "
                       "burada aynı ayrışma koşullanmış korku çıktısı ve bölüm belleği "
                       "üzerinden kuruldu. Tepki, bağlam korkusu karışmasın diye yeni bir "
                       "odada sese karşı ölçüldü.")


# ----------------------------------------------------------------------
# Emotional memory
# ----------------------------------------------------------------------
EMO_DELAYS = (0.5, 168.0)


def _emo_run(seed, delay, **kw):
    b = build_latest(seed=seed, **kw)
    rng = np.random.default_rng(seed + 77)
    life = mm.Life(b, rng)
    life.advance(72)
    life.advance_to(10.0)
    P = mm.make_pairs(rng, 20, life.size, life.k)
    emo = np.zeros(20)
    emo[::2] = 1.0
    b.step({"pattern": P, "encode": life.strengths(20), "emotional": emo,
            "elapsed": 120.0})
    b.step({"elapsed": 60.0})
    life.clock += 3 / 60
    life.advance(delay)
    half = P.shape[1] // 2
    cue = P.copy()
    cue[:, half:] = 0.0
    r = b.step({"recall_cue": cue})["neocortex"]["recalled"]
    ok = (r[:, half:] * P[:, half:]).sum(1) / life.k >= 0.8
    return ok[emo == 1].mean(), ok[emo == 0].mean()


@lru_cache(maxsize=None)
def emotional_memory_experiment():
    out = {}
    for name, kw in (("plasebo", {}), ("propranolol", dict(amygdala=dict(beta_block=1.0))),
                     ("amigdala lezyonu", dict(amygdala=LESION))):
        out[name] = np.array([[_emo_run(s, d, **kw) for d in EMO_DELAYS]
                              for s in range(N_EMO)])   # seed x delay x (emo, neu)
    return out


def _emo_fig(r):
    fig, axes = _fig(n=3, w=2.6)
    for ax, (name, R) in zip(axes, r.items()):
        m = R.mean(0)
        ax.plot([0, 1], 100 * m[:, 0], "o-", color="tab:red", label="duygusal")
        ax.plot([0, 1], 100 * m[:, 1], "o-", color="0.5", label="nötr")
        ax.set_xticks([0, 1], ["30 dk", "1 hafta"])
        ax.set_ylim(0, 100)
        ax.set_title(name, fontsize=9)
    axes[0].set_ylabel("hatırlanan (%)")
    axes[0].legend(fontsize=7)
    return fig


@finding("V4-13", "V4", "Duygusal olaylar zamanla nötrlerden daha iyi hatırlanır",
         "LaBar & Phelps 1998; Cahill & McGaugh 1998", "ayarlandı")
def f_emotional_memory():
    R = emotional_memory_experiment()["plasebo"].mean(0)
    adv_imm, adv_late = R[0, 0] - R[0, 1], R[1, 0] - R[1, 1]
    ok = adv_late > 0.1 and adv_late > adv_imm + 0.1
    return Result(_status(ok),
                  f"30 dk: duygusal %{100 * R[0, 0]:.0f}, nötr %{100 * R[0, 1]:.0f}; 1 hafta: "
                  f"duygusal %{100 * R[1, 0]:.0f}, nötr %{100 * R[1, 1]:.0f}",
                  "bir hafta sonra duygusal olanlar en az 10 puan önde ve bu fark hemen "
                  "testtekinden en az 10 puan büyük", _emo_fig(emotional_memory_experiment()),
                  note="Duygusal olay amigdalayı (BLA) ve noradrenalini harekete geçiriyor; "
                       "BLA, hipokampusta o izleri uykuda yeniden oynatılmak için öne alıyor "
                       "(sinaptik etiketleme). Öne alma kazancı bu bulgu için seçildi. Yan "
                       "etki: nötr olayların haftalık hatırlanması biraz düşüyor; bu, uykudaki "
                       "duygusal bellek takası bulgusuyla uyumlu (Payne ve ark. 2008), ama "
                       "ayrıca hedeflenmedi.")


@finding("V4-14", "V4", "Propranolol ve amigdala hasarı duygusal bellek üstünlüğünü kaldırır",
         "Cahill, Prins, Weber & McGaugh 1994; Cahill ve ark. 1995", "kendiliğinden")
def f_emotional_memory_block():
    r = emotional_memory_experiment()
    adv = {k: (v[:, 1, 0] - v[:, 1, 1]).mean() for k, v in r.items()}
    ok = (adv["propranolol"] < 0.05 and adv["amigdala lezyonu"] < 0.05
          and adv["plasebo"] > 0.1)
    return Result(_status(ok),
                  "1 haftada duygusal-nötr farkı: " + ", ".join(
                      f"{k} {100 * v:+.0f} puan" for k, v in adv.items()),
                  "propranolol ve amigdala lezyonunda fark 5 puanın altında; plaseboda "
                  "10 puandan fazla", _emo_fig(r),
                  note="Propranolol BLA'daki beta-adrenerjik etkiyi kesiyor; bu model "
                       "etkiyi tümüyle kesiyor (insanda kısmi).")


# ----------------------------------------------------------------------
# Loss aversion
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def gamble_experiment():
    out = {}
    for name, kw in (("normal", {}), ("amigdala lezyonu", dict(amygdala=LESION)),
                     ("propranolol", dict(amygdala=dict(beta_block=1.0)))):
        lam, acc = [], []
        for s in range(N_GAMBLE):
            b = build_latest(seed=s, **kw)
            rows = gm.session(b, np.random.default_rng(s), reps=2)
            lam.append(gm.fit_lambda(rows)[0])
            acc.append(rows)
        out[name] = (np.array(lam), np.vstack(acc))
    return out


def _gamble_fig(r):
    fig, axes = _fig(n=2, w=3.4)
    cols = {"normal": "k", "amigdala lezyonu": "tab:red", "propranolol": "tab:blue"}
    for name, (lam, rows) in r.items():
        ratio = rows[:, 0] / rows[:, 1]
        bins = np.array([0.5, 1, 1.5, 2, 2.5, 3, 4, 8.1])
        idx = np.digitize(ratio, bins)
        y = [rows[idx == i, 2].mean() for i in range(1, len(bins))]
        axes[0].plot(0.5 * (bins[1:] + bins[:-1]), y, "o-", color=cols[name], label=name)
    axes[0].axvline(1, color="gray", ls=":", lw=1)
    axes[0].set_xlabel("kazanç / kayıp oranı")
    axes[0].set_ylabel("kumarı kabul oranı")
    axes[0].legend(fontsize=7)
    axes[1].bar(range(3), [np.median(v[0]) for v in r.values()],
                color=[cols[n] for n in r])
    axes[1].axhline(1, color="gray", ls=":", lw=1)
    axes[1].set_xticks(range(3), ["normal", "amigdala\nlezyonu", "propranolol"], fontsize=8)
    axes[1].set_ylabel("kayıptan kaçınma λ (ortanca)")
    return fig


@finding("V4-02", "V4", "Kayıptan kaçınma: kayıp, aynı büyüklükteki kazancın yaklaşık 2 katı ağır gelir",
         "Kahneman & Tversky 1979; Tom ve ark. 2007", "tasarımla")
def f_loss_aversion():
    r = gamble_experiment()
    lam = np.median(r["normal"][0])
    ok = 1.5 <= lam <= 2.5
    return Result(_status(ok),
                  f"ortanca λ = {lam:.2f} (kişiler arası {r['normal'][0].min():.2f}-"
                  f"{r['normal'][0].max():.2f})",
                  "%50 kazan/kaybet kumarlarında kabul kararlarından kestirilen λ 1,5-2,5 "
                  "arası (Tom ve ark.: ortanca ~2)", _gamble_fig(r),
                  note="Beklenen kayıp insuladan amigdalaya gidiyor; amigdala bunu "
                       "noradrenalin düzeyiyle ölçekleyip seçime ekstra bir ceza olarak "
                       "ekliyor. Dinlenme düzeyinde λ = 1 + 1 = 2 olacak biçimde kuruldu "
                       "(tasarımla); λ'nın kendisi seçimlerden istatistikle kestiriliyor.")


@finding("V4-15", "V4", "Amigdala hasarı kayıptan kaçınmayı ortadan kaldırır",
         "De Martino, Camerer & Adolphs 2010", "tasarımla")
def f_loss_aversion_amygdala():
    r = gamble_experiment()
    les, nor = np.median(r["amigdala lezyonu"][0]), np.median(r["normal"][0])
    ok = les < 1.4 and les < nor - 0.4
    return Result(_status(ok),
                  f"ortanca λ: amigdala lezyonu {les:.2f}, normal {nor:.2f}",
                  "lezyonlularda λ 1,4'ün altında ve normalden en az 0,4 düşük",
                  _gamble_fig(r),
                  note="De Martino'nun iki hastası (Urbach-Wiethe) λ≈1 gösterdi. Model "
                       "aynı yolu kullandığı için bu sonuç kuruluştan geliyor.")


@finding("V4-16", "V4", "Propranolol (beta-bloker) kayıptan kaçınmayı azaltır",
         "Sokol-Hessner ve ark. 2015", "tasarımla")
def f_loss_aversion_propranolol():
    r = gamble_experiment()
    pro, nor = np.median(r["propranolol"][0]), np.median(r["normal"][0])
    ok = pro < nor - 0.3
    return Result(_status(ok),
                  f"ortanca λ: propranolol {pro:.2f}, plasebo {nor:.2f}",
                  "propranololde λ plasebodan en az 0,3 düşük", _gamble_fig(r),
                  note="Sokol-Hessner'da etki daha küçüktü (λ yaklaşık %20 düştü) ve "
                       "kişiden kişiye değişti; model beta etkisini tümüyle kestiği için "
                       "düşüş daha büyük.")


# ----------------------------------------------------------------------
# Horizon task: directed exploration
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def horizon_experiment():
    return np.vstack([hz.session(build_latest(seed=s), np.random.default_rng(s), 40)
                      for s in range(N_HORIZON)])


def _indifference(rows):
    from scipy.optimize import minimize
    d, y = rows[:, 1], rows[:, 2]

    def nll(w):
        z = w[0] + w[1] * d
        return np.sum(np.logaddexp(0, z) - y * z)

    w = minimize(nll, np.array([0.0, 0.1])).x
    return -w[0] / w[1], w[1]


@finding("V4-03", "V4", "Uzun ufukta daha çok yönlü keşif (az bilinen seçeneği deneme)",
         "Wilson, Geana, White, Ludvig & Cohen 2014", "tasarımla")
def f_horizon():
    R = horizon_experiment()
    b1, s1 = _indifference(R[R[:, 0] == 1])
    b6, s6 = _indifference(R[R[:, 0] == 6])
    bonus = b1 - b6           # extra points the less-known option is worth at H6
    ok = bonus > 2.0 and abs(b1) < 2.0
    fig, ax = _fig()
    for h, c in ((1, "tab:blue"), (6, "tab:red")):
        m = R[:, 0] == h
        ax.plot(hz.DIFFS, [R[m & (R[:, 1] == d), 2].mean() for d in hz.DIFFS], "o-",
                color=c, label=f"ufuk {h}")
    ax.axhline(0.5, color="gray", ls=":", lw=1)
    ax.axvline(0, color="gray", ls=":", lw=1)
    ax.set_xlabel("az bilinen makinenin ortalaması − çok bilinenin (puan)")
    ax.set_ylabel("az bilineni seçme oranı")
    ax.legend()
    ax.set_title("Ufuk görevi (eşit olmayan bilgi, ilk serbest seçim)")
    return Result(_status(ok),
                  f"bilgi primi: ufuk 1'de {-b1:+.1f}, ufuk 6'da {-b6:+.1f} puan (fark "
                  f"{bonus:.1f}); seçim keskinliği ufuk 1: {s1:.2f}, ufuk 6: {s6:.2f}",
                  "uzun ufukta az bilinen seçenek en az 2 puan daha değerli; kısa ufukta "
                  "prim 2 puandan küçük (Wilson ve ark.: ufuk 6'da birkaç puan)", fig,
                  note="ACC, belirsizlik ve kalan seçim sayısıyla büyüyen bir bilgi primi "
                       "ekliyor (tasarımla). Wilson ve ark. uzun ufukta seçimlerin daha "
                       "rastgele olduğunu da buldu (rastgele keşif); model bunu üretmiyor, "
                       "seçim keskinliği iki ufukta aynı.")


# ----------------------------------------------------------------------
# Flanker task: conflict, control, errors
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def flanker_experiment():
    rows = []
    for s in range(N_FLANKER):
        b = build_latest(seed=s, dt=fl.DT)
        for i, r in enumerate(fl.session(b, np.random.default_rng(s), 200)):
            rows.append((s, i, r["congruent"], r["correct"],
                         np.nan if r["rt"] is None else r["rt"], r["conflict"]))
    a = np.array(rows, dtype=float)
    return dict(seed=a[:, 0], i=a[:, 1], con=a[:, 2] > 0, cor=a[:, 3] > 0, rt=a[:, 4],
                conflict=a[:, 5])


def _flanker_cells(d):
    first = d["i"] == 0
    prev_con = np.r_[True, d["con"][:-1]]
    prev_cor = np.r_[True, d["cor"][:-1]]
    ok = d["cor"] & ~first
    return first, prev_con, prev_cor, ok


@finding("V4-17", "V4", "Flanker etkisi: uyumsuz yan oklar tepkiyi yavaşlatır, hatayı ve ACC çatışmasını artırır",
         "Eriksen & Eriksen 1974; Botvinick ve ark. 2001; van Veen & Carter 2002", "ayarlandı")
def f_flanker():
    d = flanker_experiment()
    con, cor, rt, cf = d["con"], d["cor"], d["rt"], d["conflict"]
    rc, ri = np.nanmean(rt[con & cor]), np.nanmean(rt[~con & cor])
    ec, ei = 1 - cor[con].mean(), 1 - cor[~con].mean()
    cc, ci = cf[con].mean(), cf[~con].mean()
    ok = 0.03 < ri - rc < 0.15 and ei > ec + 0.03 and ci > 1.5 * cc
    partial = ri > rc and ei > ec and ci > cc
    fig, axes = _fig(n=3, w=2.6)
    for ax, (vals, lab) in zip(axes, (((1000 * rc, 1000 * ri), "tepki süresi (ms)"),
                                      ((100 * ec, 100 * ei), "hata (%)"),
                                      ((cc, ci), "ACC çatışma"))):
        ax.bar([0, 1], vals, color=["0.6", "tab:red"])
        ax.set_xticks([0, 1], ["uyumlu", "uyumsuz"])
        ax.set_title(lab, fontsize=9)
    return Result(_status(ok, partial),
                  f"tepki süresi uyumlu {1000 * rc:.0f} ms, uyumsuz {1000 * ri:.0f} ms; hata "
                  f"%{100 * ec:.1f} / %{100 * ei:.1f}; ACC çatışması {cc:.3f} / {ci:.3f}",
                  "uyumsuzda tepki 30-150 ms yavaş, hata en az 3 puan fazla, çatışma "
                  "1,5 katından büyük; yalnız yön doğruysa KISMEN", fig,
                  note="İki tepki birbirini baskılayan sızıntılı biriktiricilerle yarışıyor; "
                       "dikkat başta geniş, birkaç yüz ms'de hedefe daralıyor. ACC iki tepkinin "
                       "aynı anda etkin olmasını çatışma olarak ölçüyor. Gürültü, sürüş ve "
                       "dikkat değerleri bu görev için seçildi.")


@finding("V4-18", "V4", "Gratton etkisi: uyumsuz denemeden sonra flanker etkisi küçülür",
         "Gratton, Coles & Donchin 1992; Botvinick ve ark. 2001", "ayarlandı")
def f_gratton():
    d = flanker_experiment()
    first, prev_con, prev_cor, ok_ = _flanker_cells(d)
    eff = {}
    for pc in (True, False):
        m = ok_ & (prev_con == pc) & prev_cor
        eff[pc] = np.nanmean(d["rt"][m & ~d["con"]]) - np.nanmean(d["rt"][m & d["con"]])
    ok = eff[False] < eff[True] - 0.01
    fig, ax = _fig()
    ax.bar([0, 1], [1000 * eff[True], 1000 * eff[False]], color=["0.6", "tab:red"])
    ax.set_xticks([0, 1], ["önceki deneme uyumlu", "önceki deneme uyumsuz"])
    ax.set_ylabel("flanker etkisi (ms)")
    ax.set_title("Çatışmaya uyum (Gratton)")
    return Result(_status(ok),
                  f"flanker etkisi: uyumlu sonrası {1000 * eff[True]:.0f} ms, uyumsuz sonrası "
                  f"{1000 * eff[False]:.0f} ms",
                  "uyumsuz denemeden sonra etki en az 10 ms küçük", fig,
                  note="ACC'nin ölçtüğü çatışma bir sonraki denemede PFC'nin dikkatini "
                       "hedefe daha çok yöneltiyor. Model bunu yalnızca çatışma izleme ile "
                       "yapıyor; insandaki etkinin bir kısmı uyaran tekrarından gelir (Mayr "
                       "ve ark. 2003) ve burada ayrıştırılmadı.")


@finding("V4-19", "V4", "Hatadan sonra yavaşlama", "Rabbitt 1966; Yeung, Botvinick & Cohen 2004",
         "ayarlandı")
def f_post_error():
    d = flanker_experiment()
    first, prev_con, prev_cor, ok_ = _flanker_cells(d)
    after_err = np.nanmean(d["rt"][ok_ & ~prev_cor])
    after_cor = np.nanmean(d["rt"][ok_ & prev_cor])
    n_err = int((ok_ & ~prev_cor).sum())
    ok = after_err > after_cor + 0.02 and n_err >= 20
    fig, ax = _fig()
    ax.bar([0, 1], [1000 * after_cor, 1000 * after_err], color=["0.6", "tab:red"])
    ax.set_xticks([0, 1], ["doğrudan sonra", "hatadan sonra"])
    ax.set_ylabel("doğru tepki süresi (ms)")
    ax.set_title("Hata sonrası yavaşlama")
    return Result(_status(ok),
                  f"doğrudan sonra {1000 * after_cor:.0f} ms, hatadan sonra "
                  f"{1000 * after_err:.0f} ms ({n_err} hata sonrası deneme)",
                  "hatadan sonraki doğru tepkiler en az 20 ms yavaş (en az 20 örnek)", fig,
                  note="Hatadan hemen sonra doğru tepki de yükselmeye devam ediyor; ACC "
                       "bunu tepki sonrası çatışma olarak görüp bir sonraki denemede tepki "
                       "eşiğini yükseltiyor (Yeung ve ark. 2004).")


# ----------------------------------------------------------------------
# Hypothalamus and cortisol
# ----------------------------------------------------------------------
def _stress_trace(seed=0, minutes=15, **kw):
    b = build_latest(seed=seed, hypothalamus=dict(start_hour=13.0), **kw)
    for _ in range(120):
        b.step({"elapsed": 60.0})
    base = b.regions["hypothalamus"].cort
    tr = []
    for m in range(180):
        o = b.step({"elapsed": 60.0, "stress": 1.0 if m < minutes else 0.0})
        tr.append(o["hypothalamus"]["cortisol"])
    return base, np.array(tr)


@finding("V4-20", "V4", "Kısa bir stresten sonra kortizol 20-40 dakikada tepe yapar, ~1-2 saatte iner",
         "Dickerson & Kemeny 2004; Kirschbaum ve ark. 1993", "tasarımla")
def f_cortisol_timecourse():
    base, tr = _stress_trace()
    peak = int(np.argmax(tr)) + 1
    rise = tr.max() / base
    resid = (tr[119] - base) / (tr.max() - base)
    ok = 20 <= peak <= 40 and rise > 1.5 and resid < 0.3
    fig, ax = _fig()
    ax.plot(np.arange(1, 181), tr, color="tab:purple")
    ax.axvspan(0, 15, color="tab:red", alpha=0.15, label="15 dk stres")
    ax.axhline(base, color="gray", ls=":", lw=1, label="önceki düzey")
    ax.set_xlabel("stres başlangıcından sonra dakika")
    ax.set_ylabel("kortizol (göreli)")
    ax.legend()
    ax.set_title("Stres tepkisi (öğleden sonra)")
    return Result(_status(ok),
                  f"tepe {peak}. dakikada, başlangıcın {rise:.1f} katı; 120. dakikada artışın "
                  f"%{100 * resid:.0f}'i kalıyor",
                  "tepe 20-40. dakikada, en az 1,5 kat artış, 2 saatte artışın %30'undan azı "
                  "kalır", fig,
                  note="CRH → ACTH → kortizol zincirinin zaman sabitleri bilinen "
                       "fizyolojiden alındı (kortizolün yarı ömrü ~1 saat); tepe zamanı "
                       "bunlardan çıkıyor. Stres amigdaladan (CeA) PVN'ye geliyor.")


@finding("V4-21", "V4", "Kortizolün günlük ritmi: uyanmadan önce tepe, gece yarısı en düşük",
         "Weitzman ve ark. 1971", "tasarımla")
def f_circadian():
    b = build_latest(seed=0, hypothalamus=dict(start_hour=0.0))
    day = []
    for h in range(24):
        day.append(b.step({"elapsed": 3600.0})["hypothalamus"]["cortisol"])
    day = np.array(day)
    hours = (np.arange(24) + 1) % 24
    peak_h, min_h = hours[np.argmax(day)], hours[np.argmin(day)]
    ok = 6 <= peak_h <= 9 and (min_h >= 21 or min_h <= 2) and day.max() > 3 * day.min()
    fig, ax = _fig()
    order = np.argsort(hours)
    ax.plot(hours[order], day[order], "o-", color="tab:purple")
    ax.set_xlabel("saat")
    ax.set_ylabel("kortizol (göreli)")
    ax.set_title("Günlük kortizol ritmi")
    return Result(_status(ok),
                  f"tepe saat {peak_h}:00, en düşük saat {min_h}:00, oran "
                  f"{day.max() / day.min():.1f}",
                  "tepe 06-09 arası, en düşük 21-02 arası, tepe en düşüğün 3 katından fazla",
                  fig,
                  note="Hipotalamusa (suprakiyazmatik çekirdekten gelen) günlük bir sürüş "
                       "doğrudan yazıldı; ritmin kendisi kuruluştan geliyor.")


@finding("V4-22", "V4", "Deksametazon baskılama testi: gece verilen deksametazon sabah kortizolünü bastırır",
         "Carroll ve ark. 1981", "ayarlandı")
def f_dst():
    r = []
    for dose in (0.0, 1.0):
        b = build_latest(seed=0, hypothalamus=dict(start_hour=22.0))
        b.step({"elapsed": 3600.0})
        b.step({"dexamethasone": dose})
        for _ in range(9):
            o = b.step({"elapsed": 3600.0})
        r.append(o["hypothalamus"]["cortisol"])
    ratio = r[1] / r[0]
    ok = ratio < 0.35
    fig, ax = _fig()
    ax.bar([0, 1], r, color=["0.6", "tab:blue"])
    ax.set_xticks([0, 1], ["ilaçsız", "23:00'te 1 mg deksametazon"])
    ax.set_ylabel("saat 08:00 kortizolü (göreli)")
    ax.set_title("Deksametazon baskılama testi")
    return Result(_status(ok),
                  f"sabah kortizolü ilaçsız düzeyin %{100 * ratio:.0f}'i",
                  "deksametazondan sonra sabah kortizolü ilaçsız düzeyin %35'inin altında "
                  "(sağlıklı kişilerde baskılanır)", fig,
                  note="Glukokortikoid reseptörü geri bildiriminin gücü bu test için "
                       "seçildi. Depresyondaki baskılanmama (Carroll'un asıl bulgusu) henüz "
                       "denenmedi.")


@lru_cache(maxsize=None)
def hpa_lesion_experiment():
    out = {}
    for name, kw in (("normal", {}), ("hipokampus lezyonu", dict(hippocampus=LESION)),
                     ("amigdala lezyonu", dict(amygdala=LESION))):
        out[name] = _stress_trace(minutes=30, **kw)
    return out


def _hpa_fig(r):
    fig, ax = _fig()
    cols = {"normal": "k", "hipokampus lezyonu": "tab:blue", "amigdala lezyonu": "tab:red"}
    for name, (base, tr) in r.items():
        ax.plot(np.arange(1, 181), tr, color=cols[name], label=name)
    ax.axvspan(0, 30, color="tab:red", alpha=0.1, label="30 dk stres")
    ax.set_xlabel("stres başlangıcından sonra dakika")
    ax.set_ylabel("kortizol (göreli)")
    ax.legend(fontsize=7)
    ax.set_title("Lezyonlar ve stres kortizolü")
    return fig


@finding("V4-23", "V4", "Hipokampus hasarı stresten sonra kortizolü daha yüksek ve uzun tutar",
         "Herman ve ark. 1995; Jacobson & Sapolsky 1991", "ayarlandı")
def f_hpa_hippocampus():
    r = hpa_lesion_experiment()
    (bn, tn), (bl, tl) = r["normal"], r["hipokampus lezyonu"]
    at = {m: (tl[m - 1] / tn[m - 1]) for m in (60, 90)}
    half_n = int(np.argmax((np.arange(180) > tn.argmax()) & (tn - bn < 0.5 * (tn.max() - bn))))
    half_l = int(np.argmax((np.arange(180) > tl.argmax()) & (tl - bl < 0.5 * (tl.max() - bl))))
    ok = at[60] > 1.1 and at[90] > 1.1
    return Result(_status(ok),
                  f"lezyonlu/normal kortizol oranı: 60. dk {at[60]:.2f}, 90. dk {at[90]:.2f}; "
                  f"tepe {tl.max() / tn.max():.2f}; yarıya inme {half_l + 1} / {half_n + 1} dk",
                  "lezyonlularda stresten sonraki 60. ve 90. dakikada kortizol en az %10 "
                  "yüksek", _hpa_fig(r),
                  note="Hipokampus kortizolü algılayıp PVN'ye giden stres sürüşünü frenliyor; "
                       "frenin gücü seçildi. Modelde lezyon tepeyi de yükseltiyor, ama inişin "
                       "hızı değişmiyor (kortizolün kendi yıkım hızına bağlı). Herman ve "
                       "ark.'nda daha çok uzama görülür.")


@finding("V4-24", "V4", "Amigdala hasarı psikolojik strese kortizol yanıtını küçültür",
         "Feldman, Conforti, Itzik & Weidenfeld 1994; Herman ve ark. 2005", "kendiliğinden")
def f_hpa_amygdala():
    r = hpa_lesion_experiment()
    (bn, tn), (ba, ta) = r["normal"], r["amigdala lezyonu"]
    rn, ra = tn.max() - bn, ta.max() - ba
    ok = ra < 0.5 * rn
    return Result(_status(ok),
                  f"kortizol artışı: normal {rn:.2f}, amigdala lezyonu {ra:.2f}",
                  "lezyonlularda artış normalin yarısından az", _hpa_fig(r),
                  note="Modelde stres yalnızca amigdala üzerinden PVN'ye ulaşıyor, bu yüzden "
                       "lezyon yanıtı tümüyle siliyor. Gerçekte fiziksel stresler (ağrı, kan "
                       "kaybı) beyin sapından doğrudan gelir ve amigdala hasarında da kalır; "
                       "bu yol henüz yok.")
