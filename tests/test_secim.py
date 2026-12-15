"""Synthetic consumer task (KARARLAR #95): forced trials sample both options."""
from mozaik.bio import skeleton as S, tasks as T


def test_forced_trials_sample_both_options():
    sk = S.build_skeleton(seed=2)
    r = T.secim(sk, [{"miktar": 2.0}, {"miktar": 1.0, "gecikme_ms": 50}], n_trials=12, zorunlu_her=6)
    forced = [t.choice for t in r.trials if t.m1_counts is None]
    assert sorted(forced[:2]) == [0, 1] and sorted(forced[2:4]) == [0, 1]
    assert len(r.trials) == 12 and all(t.rewarded for t in r.trials)
