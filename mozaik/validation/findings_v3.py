"""V3 findings: memory (entorhinal cortex, hippocampus, neocortex).
Every experiment runs on the whole current circuit."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy import ndimage
from scipy.optimize import curve_fit

from ..circuits import build_latest
from ..tasks import choice as ch
from ..tasks import extinction as ex
from ..tasks import memory as mm
from ..tasks import watermaze as wm
from .findings_v1 import _fig, _status
from .registry import Result, finding

N_PAV = 12        # simulated animals per Pavlovian group
N_NAV = 8         # rats per water-maze group
N_MEM = 6         # people per memory experiment
LESION = dict(lesion=True)

# ----------------------------------------------------------------------
# Pavlovian extinction and relapse
# ----------------------------------------------------------------------
A, B = 0, 1
DAY = ex.DAY


def _extinction_run(seed, acq_ctx, ext_ctx, test_ctx, test_gap=DAY,
                    hippocampus=None, n_acq=30, n_ext=30):
    b = build_latest(seed=seed, hippocampus=hippocampus)
    acq = ex.block(b, n_acq, acq_ctx, 1.0, first_gap=DAY)
    ext = ex.block(b, n_ext, ext_ctx, 0.0, first_gap=DAY)
    test = ex.block(b, 4, test_ctx, 0.0, first_gap=test_gap)
    return acq, ext, test, b


@lru_cache(maxsize=None)
def renewal_experiment():
    out = {}
    groups = {"ABA": (A, B, A, None), "ABB": (A, B, B, None),
              "ABA, hipokampus baskılı": (A, B, A, LESION)}
    for name, (c1, c2, c3, hc) in groups.items():
        rows = [_extinction_run(s, c1, c2, c3, hippocampus=hc)[:3]
                for s in range(N_PAV)]
        out[name] = tuple(np.array([r[i] for r in rows]) for i in range(3))
    return out


@lru_cache(maxsize=None)
def recovery_experiment():
    out = {}
    for name, gap in (("hemen (2 dk)", ex.ITI), ("1 gün", DAY), ("7 gün", 7 * DAY)):
        rows = [_extinction_run(s, A, A, A, test_gap=gap)[:3] for s in range(N_PAV)]
        out[name] = tuple(np.array([r[i] for r in rows]) for i in range(3))
    return out


@lru_cache(maxsize=None)
def savings_experiment():
    first, re_, n1, n2 = [], [], [], []
    for s in range(N_PAV):
        b = build_latest(seed=s)
        acq = ex.block(b, 30, A, 1.0, first_gap=DAY)
        ex.block(b, 30, A, 0.0, first_gap=DAY)
        rea = ex.block(b, 30, A, 1.0, first_gap=DAY)
        first.append(acq), re_.append(rea)
        n1.append(ex.acquisition_trials_to(acq, 0.35))
        n2.append(ex.acquisition_trials_to(rea, 0.35))
    return np.array(first), np.array(re_), np.array(n1), np.array(n2)


@finding("V3-01", "V3", "Sönmeden sonra yeniden öğrenme ilk öğrenmeden hızlıdır (savings)",
         "Napier, Macrae & Kehoe 1992; Bouton 2004", "kendiliğinden")
def f_savings():
    first, rea, n1, n2 = savings_experiment()
    ok = n2.mean() < 0.5 * n1.mean()
    fig, ax = _fig()
    x = np.arange(1, first.shape[1] + 1)
    ax.plot(x, first.mean(0), color="k", label="ilk öğrenme")
    ax.plot(x, rea.mean(0), color="tab:blue", label="sönmeden sonra yeniden öğrenme")
    ax.axhline(0.35, color="gray", ls=":", lw=1)
    ax.set_xlabel("deneme")
    ax.set_ylabel("koşullu tepki (ipucu değeri)")
    ax.legend()
    ax.set_title("Yeniden öğrenmede hızlanma")
    return Result(_status(ok),
                  f"0,35 düzeyine ilk öğrenmede {n1.mean():.1f}, yeniden öğrenmede "
                  f"{n2.mean():.1f} deneme",
                  "yeniden öğrenme, ilk öğrenmenin yarısından az deneme sürer", fig,
                  note="Sönme eski bağı silmez: hipokampus sönmeyi yeni bir 'durum' "
                       "olarak ayırır; ödül geri gelince eski durum yeniden seçilir.")


@finding("V3-02", "V3", "Sönmeden sonra zaman geçince tepkinin kendiliğinden geri dönmesi",
         "Pavlov 1927; Rescorla 2004", "kendiliğinden")
def f_spontaneous_recovery():
    res = recovery_experiment()
    acq_end = np.mean([v[0][:, -5:].mean() for v in res.values()])
    test = {k: v[2][:, 0].mean() for k, v in res.items()}
    ext_end = np.mean([v[1][:, -5:].mean() for v in res.values()])
    imm, late = test["hemen (2 dk)"], test["7 gün"]
    ok = late > imm + 0.05 and late < acq_end
    fig, ax = _fig()
    ax.bar(range(3), list(test.values()), color=["0.6", "tab:blue", "tab:purple"])
    ax.axhline(acq_end, color="k", ls=":", lw=1, label="öğrenme sonu")
    ax.axhline(ext_end, color="gray", ls="--", lw=1, label="sönme sonu")
    ax.set_xticks(range(3), list(test.keys()))
    ax.set_xlabel("sönmeden sonra geçen süre")
    ax.set_ylabel("ilk test denemesinde tepki")
    ax.legend()
    ax.set_title("Kendiliğinden geri dönüş (aynı bağlam)")
    return Result(_status(ok),
                  f"tepki: hemen {imm:.2f}, 1 gün {test['1 gün']:.2f}, 7 gün {late:.2f} "
                  f"(öğrenme sonu {acq_end:.2f})",
                  "7 gün sonra tepki, hemen test edilene göre en az 0,05 yüksek; tam "
                  "geri dönmez", fig,
                  note="Sönme durumunun yakınlık üstünlüğü zamanla azalır (kuvvet "
                       "yasası, Anderson & Schooler 1991); eski durum yeniden pay alır.")


@finding("V3-03", "V3", "Bağlam değişince sönmüş tepkinin geri gelmesi (ABA yenilenme)",
         "Bouton & Bolles 1979; Bouton 2004", "kendiliğinden")
def f_renewal():
    res = renewal_experiment()
    aba, abb = res["ABA"][2][:, 0].mean(), res["ABB"][2][:, 0].mean()
    ext_end = res["ABA"][1][:, -5:].mean()
    ok = aba > abb + 0.1
    fig = _renewal_fig(res)
    return Result(_status(ok),
                  f"A'da test {aba:.2f}, B'de test {abb:.2f} (sönme sonu {ext_end:.2f})",
                  "öğrenme bağlamına (A) dönünce tepki, sönme bağlamındakinden en az "
                  "0,1 yüksek", fig)


def _renewal_fig(res):
    fig, ax = _fig()
    names = list(res)
    vals = [res[n][2][:, 0].mean() for n in names]
    ax.bar(range(len(names)), vals, color=["tab:red", "0.6", "tab:orange"])
    ax.axhline(res["ABA"][0][:, -5:].mean(), color="k", ls=":", lw=1,
               label="öğrenme sonu")
    ax.set_xticks(range(len(names)), names, fontsize=8)
    ax.set_ylabel("ilk test denemesinde tepki")
    ax.legend()
    ax.set_title("Bağlam yenilenmesi (öğrenme A, sönme B)")
    return fig


@finding("V3-09", "V3", "Hipokampus baskılanınca bağlam yenilenmesi kaybolur",
         "Corcoran & Maren 2001; Ji & Maren 2005", "kendiliğinden")
def f_renewal_lesion():
    res = renewal_experiment()
    aba = res["ABA"][2][:, 0].mean()
    les = res["ABA, hipokampus baskılı"]
    les_test, les_ext = les[2][:, 0].mean(), les[1][:, -5:].mean()
    ok = les_test < les_ext + 0.05 and les_test < aba - 0.1
    return Result(_status(ok),
                  f"baskılı: A'da test {les_test:.2f} (sönme sonu {les_ext:.2f}); "
                  f"normal: {aba:.2f}",
                  "baskılıda test tepkisi sönme sonundan en fazla 0,05 yüksek ve "
                  "normalden en az 0,1 düşük", _renewal_fig(res),
                  note="Kaynaklarda tartışmalı: bazı lezyon çalışmaları (Wilson ve ark. "
                       "1995) yenilenmeyi korunmuş buldu; burada Corcoran & Maren'in "
                       "geçici baskılama sonucu hedef alındı.")


# ----------------------------------------------------------------------
# Space: grid cells, place cells, water maze
# ----------------------------------------------------------------------
GRID_XS = np.linspace(-1, 1, 41)
GRID_PTS = np.array([[x, y] for y in GRID_XS for x in GRID_XS])
INSIDE = (np.linalg.norm(GRID_PTS, axis=1) < 1).reshape(41, 41)


def _count_fields(m, min_bins=4):
    if m.max() <= 0:
        return 0
    lab, n = ndimage.label(m > 0.3 * m.max())
    sizes = ndimage.sum(np.ones_like(m), lab, range(1, n + 1))
    return int((np.asarray(sizes) >= min_bins).sum())


@lru_cache(maxsize=None)
def place_experiment():
    b = build_latest(seed=0)
    rng = np.random.default_rng(0)
    wm.explore(b, rng, 1500)
    ec, hc = b.regions["entorhinal"], b.regions["hippocampus"]
    G = ec.grid_rates(GRID_PTS).reshape(41, 41, -1)
    R = hc.place_code(ec.grid_rates(GRID_PTS)).reshape(41, 41, -1)[:, :, :hc.n_recruited]
    pf = np.array([_count_fields(R[:, :, i] * INSIDE) for i in range(R.shape[2])])
    gf = np.array([_count_fields(G[:, :, i] * INSIDE) for i in range(G.shape[2])])
    area = np.array([((R[:, :, i] * INSIDE) > 0).sum() for i in range(R.shape[2])])
    return dict(G=G, R=R, pf=pf, gf=gf, area=area * (2 / 40) ** 2,
                spacings=ec.spacings(), n_mod=ec.n_modules, per=ec.n_phase ** 2)


@finding("V3-05", "V3", "Yer hücreleri: çoğu hücrenin ortamda tek bir ateşleme alanı vardır",
         "O'Keefe & Dostrovsky 1971; Wilson & McNaughton 1993", "ayarlandı")
def f_place_cells():
    r = place_experiment()
    single = np.mean(r["pf"] == 1)
    # the three smallest modules: larger grids have only 1-2 fields in a 2 m pool
    grid_multi = np.mean(r["gf"][: 3 * r["per"]] >= 3)
    ok = single > 0.6 and grid_multi > 0.9
    fig, axes = _fig(n=4, w=2.6, h=2.6)
    order = np.argsort(-r["area"])
    for ax, i in zip(axes[:3], order[[5, len(order) // 2, -5]]):
        ax.imshow(np.where(INSIDE, r["R"][:, :, i], np.nan), origin="lower", cmap="jet")
        ax.set_title(f"yer hücresi {i}", fontsize=9)
        ax.axis("off")
    axes[3].imshow(np.where(INSIDE, r["G"][:, :, 3], np.nan), origin="lower", cmap="jet")
    axes[3].set_title("girdi: grid hücresi", fontsize=9)
    axes[3].axis("off")
    return Result(_status(ok),
                  f"yer hücrelerinin %{100 * single:.0f}'i tek alanlı (ortanca alan "
                  f"{np.median(r['area']):.2f} m²); küçük üç modüldeki grid hücrelerinin "
                  f"%{100 * grid_multi:.0f}'i üç ve daha çok alanlı",
                  "yer hücrelerinin %60'tan fazlası tek alanlı; girdi veren küçük üç "
                  "modüldeki grid hücrelerinin %90'dan fazlası çok alanlı (büyük "
                  "modüllerin aralığı havuzdan geniş)", fig,
                  note="Ateşleme eşiği tek alan ile alan genişliği dengelensin diye "
                       "seçildi (ayarlandı). Tek alan, farklı aralıklı grid modüllerinin "
                       "yalnızca bir noktada üst üste binmesinden doğuyor (Solstad ve "
                       "ark. 2006).")


@finding("V3-06", "V3", "Grid hücreleri: altıgen düzende çok alan, modüller arası aralık oranı ~1,4",
         "Hafting ve ark. 2005; Stensola ve ark. 2012", "tasarımla")
def f_grid_cells():
    r = place_experiment()
    s = r["spacings"]
    ratio = np.mean(s[1:] / s[:-1])
    G = r["G"][:, :, 0]
    ac = _autocorr(G)
    ok = 1.3 <= ratio <= 1.5 and np.mean(r["gf"][: r["per"]] >= 6) > 0.9
    fig, axes = _fig(n=2, w=3.2, h=3.0)
    axes[0].imshow(np.where(INSIDE, G, np.nan), origin="lower", cmap="jet")
    axes[0].set_title("grid hücresi (en küçük modül)", fontsize=9)
    axes[0].axis("off")
    axes[1].imshow(ac, origin="lower", cmap="jet")
    axes[1].set_title("öz-ilinti: altıgen düzen", fontsize=9)
    axes[1].axis("off")
    return Result(_status(ok),
                  f"modül aralıkları {', '.join(f'{x:.2f}' for x in s)} m (oran {ratio:.2f})",
                  "ardışık modül aralıkları oranı 1,3-1,5; en küçük modülde hücrelerin "
                  "%90'ından fazlası 6+ alanlı", fig,
                  note="Grid deseni yapı gereği üç düzlem dalgasının toplamı olarak "
                       "yazıldı; nasıl ortaya çıktığı sivri nöron aşamasına (V6) kaldı.")


def _autocorr(m):
    m = m - m.mean()
    f = np.fft.fft2(m, s=(2 * m.shape[0], 2 * m.shape[1]))
    ac = np.fft.fftshift(np.real(np.fft.ifft2(f * np.conj(f))))
    return ac / ac.max()


@lru_cache(maxsize=None)
def watermaze_experiment():
    out = {}
    for name, hc in (("normal", None), ("hipokampus lezyonu", LESION)):
        L, Q, paths = [], [], []
        for s in range(N_NAV):
            b = build_latest(seed=s, hippocampus=hc)
            rng = np.random.default_rng(500 + s)
            wm.explore(b, rng, 1500)
            L.append(wm.train(b, rng))
            q, path = wm.probe(b, rng)
            Q.append(q), paths.append(path)
        out[name] = (np.array(L), np.array(Q), paths)
    return out


def _wm_fig(res):
    fig, axes = _fig(n=3, w=3.2, h=3.0)
    for name, color in (("normal", "k"), ("hipokampus lezyonu", "tab:red")):
        L = res[name][0].reshape(N_NAV, 5, 4).mean(2)
        axes[0].plot(range(1, 6), L.mean(0), "o-", color=color, label=name)
    axes[0].set_xlabel("gün")
    axes[0].set_ylabel("platformu bulma süresi (s)")
    axes[0].legend(fontsize=7)
    for ax, name in zip(axes[1:], ("normal", "hipokampus lezyonu")):
        path = res[name][2][0]
        ax.add_patch(__import__("matplotlib").patches.Circle((0, 0), 1, fill=False))
        ax.add_patch(__import__("matplotlib").patches.Circle(tuple(wm.PLATFORM), wm.PLAT_R,
                                                             fill=False, ls="--"))
        ax.plot(path[:, 0], path[:, 1], lw=0.8)
        ax.set_xlim(-1.05, 1.05)
        ax.set_ylim(-1.05, 1.05)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"sınama yüzüşü: {name}", fontsize=8)
    return fig


@finding("V3-07", "V3", "Su labirentinde gizli platformun yerini öğrenme",
         "Morris 1984", "ayarlandı")
def f_watermaze():
    res = watermaze_experiment()
    L, Q, _ = res["normal"]
    d = L.reshape(N_NAV, 5, 4).mean(2).mean(0)
    target = Q[:, 0].mean()
    ok = d[-1] < 0.6 * d[0] and target > 0.35
    partial = d[-1] < 0.8 * d[0] and target > 0.35
    return Result(_status(ok, partial),
                  f"bulma süresi 1. gün {d[0]:.0f} s, 5. gün {d[-1]:.0f} s; sınamada "
                  f"hedef çeyrekte %{100 * target:.0f}",
                  "5. gün süre 1. günün %60'ından az; sınamada hedef çeyrekte "
                  "%35'ten fazla (şans %25). Yön doğru ama süre %80'in altında kalırsa "
                  "KISMEN", _wm_fig(res),
                  note="Yer hücreleri striatumdaki eleştirmen ve yön seçiciye girdi "
                       "veriyor; dopamin hatası ikisini de eğitiyor (Foster, Morris & "
                       "Dayan 2000). Yön öğrenme hızı bu göreve göre seçildi.")


@finding("V3-08", "V3", "Hipokampus lezyonu su labirentinde yer öğrenmeyi bozar",
         "Morris ve ark. 1982", "kendiliğinden")
def f_watermaze_lesion():
    res = watermaze_experiment()
    Ln, Qn, _ = res["normal"]
    Ll, Ql, _ = res["hipokampus lezyonu"]
    dn = Ln.reshape(N_NAV, 5, 4).mean(2).mean(0)
    dl = Ll.reshape(N_NAV, 5, 4).mean(2).mean(0)
    ok = dl[-1] > 1.5 * dn[-1] and Ql[:, 0].mean() < 0.35
    return Result(_status(ok),
                  f"5. gün: lezyonlu {dl[-1]:.0f} s, normal {dn[-1]:.0f} s; sınamada "
                  f"hedef çeyrekte lezyonlu %{100 * Ql[:, 0].mean():.0f}",
                  "lezyonlunun 5. gün süresi normalin 1,5 katından fazla; hedef "
                  "çeyrek tercihi yok (< %35)", _wm_fig(res))


# ----------------------------------------------------------------------
# Declarative memory over days of simulated life
# ----------------------------------------------------------------------
PRE_DAYS = 8                       # ordinary life before the experiment
DELAYS = (0.33, 1.0, 8.8, 24.0, 48.0, 144.0, 744.0)   # Ebbinghaus's delays (h)
N_ITEMS = 20
ENC = 1.0                          # encoding strength of a studied list
STUDY_REPS = 2
RELEARN = 0.1                      # strength of the single relearning pass


def _life(seed, start=9.0, **kw):
    b = build_latest(seed=seed, **kw)
    rng = np.random.default_rng(1000 + seed)
    life = mm.Life(b, rng)
    life.advance(24 * PRE_DAYS)
    life.advance_to(start)
    return b, rng, life


@lru_cache(maxsize=None)
def forgetting_experiment():
    """Ebbinghaus: learn a list, test at growing delays; at the end
    relearn the old list once and a new list once (savings)."""
    R, S, old, new = [], [], [], []
    for s in range(N_MEM):
        b, rng, life = _life(s)
        P = mm.make_pairs(rng, N_ITEMS)
        st = ENC * life.strengths(N_ITEMS)
        for _ in range(STUDY_REPS):
            life.study(P, st)
        el, r, src = 0.0, [], []
        for d in DELAYS:
            life.advance(d - el)
            el = d
            a, so = life.test(P)
            r.append(a), src.append(so)
        R.append(r), S.append(src)
        life.advance_to(10.0)
        Q = mm.make_pairs(rng, N_ITEMS)
        weak = RELEARN * life.strengths(N_ITEMS)
        life.study(P, weak)
        life.study(Q, weak)
        life.advance(0.33)
        old.append(life.test(P)[0]), new.append(life.test(Q)[0])
    return np.array(R), np.array(S), np.array(old), np.array(new)


def _power(t, a, b):
    return a * t ** (-b)


def _expo(t, a, b):
    return a * np.exp(-b * t)


def _r2(y, f):
    return 1 - np.sum((y - f) ** 2) / np.sum((y - y.mean()) ** 2)


@finding("V3-04", "V3", "Unutma eğrisi: hızlı başlayıp yavaşlayan unutma (kuvvet yasası)",
         "Ebbinghaus 1885; Wixted & Ebbesen 1991; Murre & Dros 2015", "ayarlandı")
def f_forgetting():
    R, S, _, _ = forgetting_experiment()
    y, t = R.mean(0), np.array(DELAYS)
    pp, _ = curve_fit(_power, t, y, p0=(0.8, 0.3), maxfev=20000)
    pe, _ = curve_fit(_expo, t, y, p0=(0.8, 0.01), maxfev=20000)
    r2p, r2e = _r2(y, _power(t, *pp)), _r2(y, _expo(t, *pe))
    mono = np.all(np.diff(y[1:]) <= 0.02)
    first_day = (y[0] - y[3]) / max(y[0] - y[-1], 1e-9)
    falls = mono and y[-1] < 0.5 * y[0] and y[-1] > 0
    ok = falls and r2p > r2e
    fig, ax = _fig()
    ax.semilogx(t, y, "ko-", label="model")
    tt = np.logspace(np.log10(0.3), np.log10(800), 100)
    ax.semilogx(tt, _power(tt, *pp), color="tab:blue", label=f"kuvvet R²={r2p:.2f}")
    ax.semilogx(tt, _expo(tt, *pe), color="tab:red", ls="--", label=f"üstel R²={r2e:.2f}")
    ax.semilogx(t, (1 - S.mean(0)) * y, "s:", color="0.5",
                label="neokorteksten hatırlanan")
    ax.set_xlabel("öğrenmeden sonra süre (saat, log)")
    ax.set_ylabel("doğru hatırlanan oran")
    ax.legend(fontsize=7)
    ax.set_title("Unutma eğrisi (20 kelime çifti)")
    return Result(_status(ok, partial=falls),
                  "hatırlama: " + ", ".join(f"{d:g} sa {v:.2f}" for d, v in zip(DELAYS, y))
                  + f"; kuvvet R²={r2p:.2f}, üstel R²={r2e:.2f}; kaybın %{100 * first_day:.0f}'i "
                    "ilk gün",
                  "eğri sürekli düşer, kuvvet yasası üstelden iyi uyar, 31 günde ilk "
                  "değerin yarısının altına iner ama sıfıra inmez; biçim tutmazsa KISMEN",
                  fig,
                  note="Hipokampustaki izler her yeni deneyimle silikleşir (palimpsest); "
                       "uykuda yeniden oynatılanlar yavaş öğrenen neokortekse geçer. "
                       "Ebbinghaus'un kendi değerleri (tasarruf ölçüsü) burada doğrudan "
                       "karşılaştırılmadı; yalnızca eğrinin biçimi hedeflendi. Silinme ve "
                       "oynatma hızları bu eğri için seçildi.")


@finding("V3-11", "V3", "Unutulmuş bir listeyi yeniden öğrenmek yeni bir listeden kolaydır",
         "Ebbinghaus 1885; Nelson 1978", "kendiliğinden")
def f_relearning():
    _, _, old, new = forgetting_experiment()
    n = len(old) * N_ITEMS
    pbar = (old.mean() + new.mean()) / 2
    se = np.sqrt(2 * pbar * (1 - pbar) / n)
    ok = old.mean() - new.mean() > 2 * se
    partial = old.mean() > new.mean()
    fig, ax = _fig()
    ax.bar([0, 1], [old.mean(), new.mean()], color=["tab:blue", "0.6"])
    ax.set_xticks([0, 1], ["31 gün önce öğrenilmiş liste", "yeni liste"])
    ax.set_ylabel("tek zayıf tekrardan sonra hatırlama")
    ax.set_title("Yeniden öğrenmede tasarruf")
    return Result(_status(ok, partial),
                  f"tek zayıf tekrardan sonra: eski liste {old.mean():.2f}, yeni liste "
                  f"{new.mean():.2f}",
                  f"eski liste yeni listeden iki standart hatadan ({2 * se:.2f}) fazla daha iyi; "
                  "fark küçükse KISMEN",
                  fig,
                  note="Hatırlanamayan bilgi de neokorteksteki zayıf izlerde kalır; "
                       "küçük bir tekrar onları eşiğin üstüne çıkarır.")


@lru_cache(maxsize=None)
def learning_curve_experiment(n_rep=6):
    curves = []
    for s in range(N_MEM):
        b = build_latest(seed=s)
        rng = np.random.default_rng(2000 + s)
        life = mm.Life(b, rng)
        life.advance(48)
        life.advance_to(10.0)
        P = mm.make_pairs(rng, N_ITEMS)
        st = 0.15 * life.strengths(N_ITEMS)
        c = []
        for _ in range(n_rep):
            life.study(P, st)
            c.append(life.test(P)[0])
        curves.append(c)
    return np.array(curves)


@finding("V3-10", "V3", "Öğrenme eğrisi: tekrarla artan, giderek yavaşlayan kazanç",
         "Ebbinghaus 1885; Newell & Rosenbloom 1981", "kendiliğinden")
def f_learning_curve():
    C = learning_curve_experiment().mean(0)
    gains = np.diff(np.concatenate([[0.0], C]))
    ok = np.all(np.diff(C) >= -0.02) and C[-1] > C[0] + 0.3 and gains[1] > gains[-1]
    fig, ax = _fig()
    ax.plot(range(1, len(C) + 1), C, "ko-")
    ax.set_xlabel("tekrar sayısı")
    ax.set_ylabel("doğru hatırlanan oran")
    ax.set_ylim(0, 1)
    ax.set_title("Öğrenme eğrisi (zayıf dikkatle çalışılan liste)")
    return Result(_status(ok),
                  "tekrar başına hatırlama: " + ", ".join(f"{v:.2f}" for v in C),
                  "eğri düşmeden artar, son değer ilkinden en az 0,3 yüksek, kazanç "
                  "sonlara doğru küçülür", fig)


@lru_cache(maxsize=None)
def sleep_wake_experiment():
    out = {}
    for name, start in (("uyku", 22.8), ("uyanıklık", 7.0)):
        r = []
        for s in range(N_MEM):
            b, rng, life = _life(s, start=start)
            P = mm.make_pairs(rng, N_ITEMS)
            life.study(P, life.strengths(N_ITEMS))
            life.advance(8.0)
            r.append(life.test(P)[0])
        out[name] = np.array(r)
    return out


@finding("V3-12", "V3", "Öğrendikten sonra uyumak, aynı süre uyanık kalmaktan daha iyi korur",
         "Jenkins & Dallenbach 1924; Gais, Lucas & Born 2006", "kendiliğinden")
def f_sleep_wake():
    res = sleep_wake_experiment()
    sl, wk = res["uyku"].mean(), res["uyanıklık"].mean()
    ok = sl > wk + 0.05
    fig, ax = _fig()
    ax.bar([0, 1], [sl, wk], color=["tab:purple", "tab:orange"])
    ax.set_xticks([0, 1], ["8 saat uyku", "8 saat uyanıklık"])
    ax.set_ylabel("8 saat sonra hatırlama")
    ax.set_title("Uyku ve unutma")
    return Result(_status(ok), f"uyku sonrası {sl:.2f}, uyanıklık sonrası {wk:.2f}",
                  "uyku sonrası en az 0,05 daha iyi", fig,
                  note="Modelde fark iki yoldan geliyor: uykuda yeni deneyim kaydedilmez "
                       "(araya girme yok) ve yeniden oynatma neokortekse aktarır.")


@lru_cache(maxsize=None)
def ribot_experiment():
    ages = (("7 gün", 168.0), ("1 gün", 24.0), ("1 saat", 1.0))
    intact, lesion = [], []
    for s in range(N_MEM):
        b, rng, life = _life(s)
        lists = {}
        t = 0.0
        for name, age in ages:
            life.advance(168.0 - age - t)
            t = 168.0 - age
            lists[name] = mm.make_pairs(rng, N_ITEMS)
            st = life.strengths(N_ITEMS)
            life.study(lists[name], st)
            life.study(lists[name], st)
        life.advance(168.0 - t)
        intact.append([life.test(lists[n])[0] for n, _ in ages])
        b.regions["hippocampus"].lesion = True
        lesion.append([life.test(lists[n])[0] for n, _ in ages])
    return [n for n, _ in ages], np.array(intact), np.array(lesion)


@finding("V3-13", "V3", "Hipokampus hasarında eski anılar yenilerden iyi korunur (Ribot gradyanı)",
         "Ribot 1881; Scoville & Milner 1957; Squire & Alvarez 1995", "kendiliğinden")
def f_ribot():
    names, it, le = ribot_experiment()
    li, ll = it.mean(0), le.mean(0)
    ok = ll[0] > ll[2] + 0.05 and ll[2] < 0.1
    fig, ax = _fig()
    x = np.arange(len(names))
    ax.bar(x - 0.2, li, 0.4, color="0.6", label="sağlam")
    ax.bar(x + 0.2, ll, 0.4, color="tab:red", label="hipokampus hasarlı (testte)")
    ax.set_xticks(x, [f"{n} önce öğrenilmiş" for n in names], fontsize=8)
    ax.set_ylabel("hatırlama")
    ax.legend()
    ax.set_title("Geriye dönük bellek yitimi")
    return Result(_status(ok),
                  "hasarlı: " + ", ".join(f"{n} {v:.2f}" for n, v in zip(names, ll)) +
                  "; sağlam: " + ", ".join(f"{n} {v:.2f}" for n, v in zip(names, li)),
                  "hasarlıda 7 gün önceki liste 1 saat öncekinden en az 0,05 iyi; 1 saat "
                  "önceki neredeyse tamamen kayıp (< 0,1)", fig,
                  note="İnsanda gradyan yıllara yayılır; burada aktarım hızlı ayarlandığı "
                       "için günler içinde görünüyor. Zaman ölçeği tutturulmadı.")


@lru_cache(maxsize=None)
def amnesia_experiment():
    out = {}
    for name, hc in (("sağlam", None), ("hipokampus hasarlı", LESION)):
        mem, band = [], []
        for s in range(N_MEM):
            b = build_latest(seed=s, hippocampus=hc)
            rng = np.random.default_rng(3000 + s)
            life = mm.Life(b, rng)
            life.advance(24)
            life.advance_to(10.0)
            P = mm.make_pairs(rng, N_ITEMS)
            st = life.strengths(N_ITEMS)
            life.study(P, st)
            life.study(P, st)
            life.advance(0.33)
            mem.append(life.test(P)[0])
            b2 = build_latest(seed=s, hippocampus=hc)
            c, _ = ch.bandit(b2, rng)
            band.append(np.mean(c[80:100] == 0))
        out[name] = (np.array(mem), np.array(band))
    return out


@finding("V3-14", "V3", "Hipokampus hasarında yeni olay öğrenilemez, alışkanlık öğrenmesi sürer",
         "Scoville & Milner 1957; Knowlton, Mangels & Squire 1996", "kendiliğinden")
def f_amnesia():
    res = amnesia_experiment()
    mi, bi = (v.mean() for v in res["sağlam"])
    ml, bl = (v.mean() for v in res["hipokampus hasarlı"])
    ok = ml < 0.1 and mi > 0.6 and bl > 0.75 and abs(bl - bi) < 0.1
    fig, ax = _fig()
    x = np.arange(2)
    ax.bar(x - 0.2, [mi, bi], 0.4, color="0.6", label="sağlam")
    ax.bar(x + 0.2, [ml, bl], 0.4, color="tab:red", label="hipokampus hasarlı")
    ax.set_xticks(x, ["20 dk sonra kelime çifti", "ödüllü seçimde iyi seçenek"])
    ax.legend()
    ax.set_title("Olay belleği ile alışkanlık öğrenmesinin ayrışması")
    return Result(_status(ok),
                  f"kelime çifti: sağlam {mi:.2f}, hasarlı {ml:.2f}; iyi seçenek: sağlam "
                  f"%{100 * bi:.0f}, hasarlı %{100 * bl:.0f}",
                  "hasarlıda yeni çift hatırlama < 0,1; seçim öğrenmesi %75 üstü ve "
                  "sağlamdan farkı 10 puandan az", fig,
                  note="Knowlton ve ark. olasılıksal sınıflama görevini kullandı; burada "
                       "aynı striatum yolunu ölçen iki seçenekli ödül görevi kullanıldı.")


@lru_cache(maxsize=None)
def spacing_experiment():
    out = {}
    for name, gap in (("toplu", 0.0), ("aralıklı (1 gün)", 24.0)):
        r = []
        for s in range(N_MEM):
            b, rng, life = _life(s)
            P = mm.make_pairs(rng, N_ITEMS)
            st = life.strengths(N_ITEMS)
            life.study(P, st)
            life.advance(gap)
            life.study(P, st)
            life.advance(144.0)
            r.append(life.test(P)[0])
        out[name] = np.array(r)
    return out


@finding("V3-15", "V3", "Aralıklı tekrar, toplu tekrardan daha kalıcıdır",
         "Ebbinghaus 1885; Cepeda ve ark. 2006", "kendiliğinden")
def f_spacing():
    res = spacing_experiment()
    m, sp = res["toplu"].mean(), res["aralıklı (1 gün)"].mean()
    ok = sp > m + 0.05
    fig, ax = _fig()
    ax.bar([0, 1], [m, sp], color=["0.6", "tab:green"])
    ax.set_xticks([0, 1], ["iki tekrar art arda", "iki tekrar arasında 1 gün"])
    ax.set_ylabel("son tekrardan 6 gün sonra hatırlama")
    ax.set_title("Aralıklı tekrar etkisi")
    return Result(_status(ok), f"toplu {m:.2f}, aralıklı {sp:.2f}",
                  "aralıklı tekrar en az 0,05 daha iyi", fig)


@lru_cache(maxsize=None)
def physostigmine_experiment():
    out = {}
    for name, ach in (("plasebo", 0.0), ("fizostigmin (uykuda ACh yüksek)", 0.8)):
        morning, week = [], []
        for s in range(N_MEM):
            b, rng, life = _life(s, start=22.5)
            P = mm.make_pairs(rng, N_ITEMS)
            st = life.strengths(N_ITEMS)
            life.study(P, st)
            life.study(P, st)
            life.night_ach = ach
            life.advance_to(7.0)
            life.night_ach = 0.0
            morning.append(life.test(P)[0])
            life.advance(144.0)
            week.append(life.test(P)[0])
        out[name] = (np.array(morning), np.array(week))
    return out


@finding("V3-16", "V3", "Uykuda asetilkolin yükselirse olay belleğinin pekişmesi bozulur",
         "Gais & Born 2004; Hasselmo 1999", "kendiliğinden")
def f_physostigmine():
    res = physostigmine_experiment()
    pm, pw = (v.mean() for v in res["plasebo"])
    fm, fw = (v.mean() for v in res["fizostigmin (uykuda ACh yüksek)"])
    morning_ok = pm > fm + 0.05
    week_ok = pw > fw + 0.05
    fig, ax = _fig()
    x = np.arange(2)
    ax.bar(x - 0.2, [pm, pw], 0.4, color="0.6", label="plasebo")
    ax.bar(x + 0.2, [fm, fw], 0.4, color="tab:purple", label="fizostigmin")
    ax.set_xticks(x, ["ertesi sabah", "6 gün sonra"])
    ax.set_ylabel("hatırlama")
    ax.legend()
    ax.set_title("Uykuda asetilkolin ve pekişme")
    return Result(_status(morning_ok, partial=week_ok),
                  f"ertesi sabah: plasebo {pm:.2f}, fizostigmin {fm:.2f}; 6 gün sonra: "
                  f"plasebo {pw:.2f}, fizostigmin {fw:.2f}",
                  "ertesi sabah plasebo en az 0,05 daha iyi (Gais & Born'un ölçtüğü an); "
                  "yalnızca 6 gün sonra fark varsa KISMEN", fig,
                  note="Asetilkolin hem yeniden oynatma olaylarını (keskin dalga) hem CA3 "
                       "geri beslemesini bastırıyor. Modelde ertesi sabah hatırlama hâlâ "
                       "hipokampustan geldiği için oynatma kaybı ancak hipokampus izi "
                       "silindikten sonra görünüyor.")
