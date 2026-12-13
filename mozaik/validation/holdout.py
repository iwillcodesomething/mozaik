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
