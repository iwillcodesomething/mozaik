"""Language D2 (KARARLAR #102): word-object mapping from co-occurrence."""
import numpy as np

from mozaik.bio import dil_anlam as A


def test_heard_word_drives_its_object_after_learning():
    r = A.cross_situational(0, "yapay", n_pairs=4, per_scene=2, reps=6)
    assert r["correct"] >= 0.75 and r["diff"] > 0


def test_object_codes_do_not_depend_on_language():
    net = A.build(0)
    a = net.ear_o.code("nesne:3")
    assert np.array_equal(a, A.build(1).ear_o.code("nesne:3")) and len(a) == A.PO["k_o"]
    assert A.words("tr", 6) != A.words("en", 6) and len(A.pseudo_words(18)) == 18


def test_object_layer_in_the_brain_changes_nothing_else():
    from mozaik.bio import skeleton as S, tasks as T
    traces = []
    try:
        for on in (False, True):
            S.DIL_OBJ_ON = on
            sk = S.build_skeleton(seed=0, scale=1.0)
            traces.append(np.concatenate(T.pavlov(sk, n_trials=3).traces))
        assert "DIL_OBJ" in sk.net.pops and hasattr(sk.net, "ear_o")
    finally:
        S.DIL_OBJ_ON = True
    assert np.array_equal(traces[0], traces[1])
