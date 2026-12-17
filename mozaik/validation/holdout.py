"""Held-out check for tuned parameters (Ekrem's rule, 2026-12-12).

A parameter chosen to hit one result is tuned on the *tuning group*: the
simulated subjects (random seeds) the finding normally runs on. It is then
checked on a *separate group* that was never used while tuning: the same
experiment with every random seed shifted by ``TEST_OFFSET``. New seeds
mean new simulated people, new random trial orders and new noise.

What this guards against: a value that only works for the particular
subjects and noise it was fitted on. What it does not guard against: a
value that only works for this task design. That needs task variants and
is noted as open in docs/KARARLAR.md.
"""
from __future__ import annotations

import contextlib
from dataclasses import dataclass
from typing import Tuple

import numpy as np

TEST_OFFSET = 1_000_003   # added to every integer seed in the separate group


@dataclass(frozen=True)
class Tuned:
    parameter: str
    value: str
    where: str
    findings: Tuple[str, ...]
    when: str


# Every parameter so far that was set to hit a particular result.
TUNED = (
    Tuned("da_learning_gain", "1,5", "striatum", ("V1-14",), "V1"),
    Tuned("habit_trials", "120", "striatum", ("V1-15",), "V1"),
    Tuned("limbic_rate_mean", "0,05/gün", "striatum", ("V1-19",), "V1"),
    Tuned("stop_ramp", "5,5/s", "pfc (rIFG)", ("V1-22",), "V1"),
    Tuned("utility_gain, max_utility_drive", "3; 1,0", "locus_coeruleus", ("V1-12", "V1-15"), "V2"),
    Tuned("ne_opt", "1,4", "pfc", ("V2-08",), "V2"),
    Tuned("stres düzeyi (görev)", "1,0", "tasks/choice", ("V2-04",), "V2"),
    Tuned("detect_threshold, signal_gain", "5; 2,5 (kabaca sıçan verisi)", "pfc, sensory",
          ("V2-09", "V2-10", "V2-11"), "V2"),
    Tuned("place_threshold, n_modules", "0,35; 6", "hippocampus, entorhinal", ("V3-05",), "V3"),
    Tuned("alpha_nav", "5", "striatum", ("V3-07",), "V3"),
    Tuned("eps_h, cascade, replay_salience, n_replay, bg_sd", "0,015; 1/10/100 sa; 1; 340; 0,5",
          "hippocampus, tasks/memory", ("V3-04",), "V3"),
    Tuned("alpha_fear, alpha_short, context_gain; alpha_ext", "0,2; 0,15; 0,2; 0,05",
          "amygdala; vmpfc", ("V4-01",), "V4"),
    Tuned("mod_gain, capture_late", "6; 0", "hippocampus", ("V4-13",), "V4"),
    Tuned("att_bias, att_gain; control_gain, control_memory; fl_drive, fl_noise, fl_focus_tau",
          "0,5; 2; 30; 0; 6; 1,0; 0,15 s", "pfc; acc; striatum",
          ("V4-17", "V4-18", "V4-19"), "V4"),
    Tuned("fb_pvn, fb_pit", "0,85; 0,5", "hypothalamus", ("V4-22",), "V4"),
    Tuned("hpa_gain", "0,6", "hippocampus", ("V4-23",), "V4"),
)


# Biological layer (mozaik/bio): values chosen while making its findings pass.
# They are checked by running mozaik.bio.bulgular with --ayri-grup (seeds
# shifted by TEST_OFFSET), never used while tuning.
BIO_TUNED = (
    Tuned("EMP_LR, EMP_NOC_S1_W, EMP_NOC_AFF_W", "2e-5; 0,08; 0,06 (1e-4; 0,25; 0,15 ve 0,04 denendi; KARARLAR #105)",
          "bio/skeleton (empati: STS -> insula / singulat öğrenmesi, ağrı yolu)", ("E2-01", "E2-02", "E2-03"), "bio"),
    Tuned("LH_DA_W", "0,15", "bio/skeleton (LH -> VTA_DA)", ("V1-01", "V1-02"), "bio"),
    Tuned("EXP_LR, EXP_W0, EXP_WMAX", "2e-5; 0,004; 0,3 (0,2 idi; KARARLAR #98)", "bio/skeleton (HPC zaman -> VTA_GABA ve EP_hb)",
          ("V1-02", "V1-03", "V1-04"), "bio"),
    Tuned("VTA_GABA -> VTA_DA w, LH -> VTA_GABA w", "0,2; 0,005", "bio/skeleton", ("V1-02", "V1-04"), "bio"),
    Tuned("DA_DEADZONE, DA_DEADZONE_DIP, DA_TAU_DIP, DA_DIP_GAIN", "0,5; 0,3; 300 ms; 3",
          "bio/skeleton (dopamin okuması)", ("V1-04", "V1-09", "V1-11", "V1-12"), "bio"),
    Tuned("STR_TAU_ELIG, STR_CTX_W, ACT_EFF, lr_dorsal", "500 ms; 0,02; 6; 1e-5",
          "bio/skeleton, bio/tasks (striatum)", ("V1-09", "V1-11", "V1-12"), "bio"),
    Tuned("NE_TAU_LEVEL, NE_DEADZONE, SHOCK_LC", "200 ms; 6; 1,5", "bio/skeleton (LC -> amigdala)",
          ("V4-01a",), "bio"),
    Tuned("EXT_LR_DA, EXT_WMAX, EXT_RELAX", "1e-4; 0,15; 60 s",
          "bio/skeleton (ses -> IL -> ITC -| CeA, dopaminle açılan öğrenme; KARARLAR #88)", ("V4-01b",), "bio"),
    Tuned("SHOCK_LHB", "3", "bio/skeleton (şok -> lateral habenula -> dopamin düşüşü)", ("V4-01a", "V4-01b"), "bio"),
    Tuned("ARKY_BIAS, ARKY_IN_W, ARKY_OUT_W", "-4; 0,03; 0,1", "bio/skeleton (STN -> GPe arkipallidal -| striatum)",
          ("V1-20", "V1-22"), "bio"),
    Tuned("STOP_W, AUD_IFG_W", "0,2; 0,1", "bio/skeleton (işitsel korteks -> sağ IFG -> STN)", ("V1-22",), "bio"),
    Tuned("RESP_THETA", "10 sivri/nöron", "bio/tasks (tepki eşiği)", ("V1-21", "V1-22"), "bio"),
    Tuned("HB_EP_W, HB_LH_EP_W, HB_VS_EP_W, HB_EP_BIAS, HB_LHB_SHIFT", "0,2; 0,15 (GABA-B); 3,2; 20; -4,26",
          "bio/skeleton (değer ve ödül -| EP/GPh -> lateral habenula; KARARLAR #97)", ("E1-01", "E1-02"), "bio"),
    Tuned("DA_DEADZONE_ACT", "1,5", "bio/skeleton (eylem kanallarının dopamin okuması; KARARLAR #106)",
          ("V1-09", "V1-10", "V1-12", "V1-13", "V1-20"), "bio"),
    Tuned("CHAN_HOMEO, CHAN_HOMEO_MS, CHAN_HOMEO_GAIN", "3 tur; 1500 ms; 0,35",
          "bio/skeleton (eylem kanallarının homeostatik dengesi; KARARLAR #106)",
          ("V1-09", "V1-10", "V1-12", "V1-13", "V1-20"), "bio"),
    Tuned("EMP_LHB_W (vicdan bağı), EMP_LHB_SHIFT_PER_W", "0,06; -20",
          "bio/skeleton (ön singulat -> lateral habenula; KARARLAR #107)",
          ("E3-01", "E3-02", "E3-03"), "bio"),
    Tuned("FEAR_LHB_W0, FEAR_LHB_WMAX, FEAR_LHB_LR", "0; 0,08; 2e-5",
          "bio/skeleton (şoku haber veren ses -> lateral habenula; KARARLAR #108)", ("V4-01a", "V4-01b"), "bio"),
    # Language track D1: one setting for every language (no language-specific values).
    Tuned("dil.P: drive, drive_s, bias_a, bias_s, onset_ms, s_from",
          "25; 14; -3; -1; 8 ms; 12 ms", "bio/dil (işitme korteksi ve STG sürüşü)",
          ("D1-01", "D1-02", "D1-03", "D1-04", "D1-05"), "bio"),
    Tuned("dil.P: lr, w0, wmax, inh_w, ff_w, het, tri_g",
          "3e-4; 0,003; 1; 0,08; 0,03; 0,5; 0,5", "bio/dil (STG -> A1 öğrenmesi, ketleme)",
          ("D1-01", "D1-02", "D1-03", "D1-04", "D1-05"), "bio"),
    # Stage track: the only value so far that belongs to one developmental stage.
    Tuned("ERGEN_SONME", "0,02 (0; 0,02; 0,03; 0,05; 0,1; 0,5; 1 taranmıştır; KARARLAR #125)",
          "bio/evreler (ergen evresinde sönme yolunun öğrenme hızı)", ("Y1-02",), "bio"),
    Tuned("VICDAN_5HT_LR", "2e-5 (1e-5; 2e-5; 4e-5; 1,5e-4 taranmıştır; KARARLAR #128)",
          "bio/skeleton (serotoninle öğrenen kortikostriatal kümenin öğrenme hızı)",
          ("E3-01", "E3-02"), "bio"),
)


def bio_tuned_ids() -> set:
    return {fid for t in BIO_TUNED for fid in t.findings}


def tuned_ids() -> set:
    return {fid for t in TUNED for fid in t.findings}


def _clear_caches():
    from . import findings_v1, findings_v2, findings_v3, findings_v4
    for mod in (findings_v1, findings_v2, findings_v3, findings_v4):
        for obj in vars(mod).values():
            if callable(getattr(obj, "cache_clear", None)):
                obj.cache_clear()


@contextlib.contextmanager
def separate_group():
    """Run everything inside with all integer seeds shifted."""
    orig = np.random.default_rng

    def shifted(seed=None, *a, **k):
        if isinstance(seed, (int, np.integer)) and not isinstance(seed, bool):
            seed = int(seed) + TEST_OFFSET
        return orig(seed, *a, **k)

    _clear_caches()
    np.random.default_rng = shifted
    try:
        yield
    finally:
        np.random.default_rng = orig
        _clear_caches()
