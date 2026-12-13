import numpy as np

from mozaik.core import NeuromodulatorField
from mozaik.regions import EntorhinalCortex, Hippocampus
from mozaik.tasks.memory import make_pairs


def test_one_shot_storage_and_cued_recall():
    hc, f = Hippocampus(), NeuromodulatorField()
    P = make_pairs(np.random.default_rng(0), 10)
    hc.step({"pattern": P, "encode": 1.0}, f, 0.1)
    cue = P.copy()
    cue[:, 400:] = 0
    out = hc.step({"cue": cue}, f, 0.1)
    overlap = (out["recalled"][:, 400:] * P[:, 400:]).sum(1) / hc.mem_k
    assert overlap.mean() > 0.95 and out["recall_conf"].mean() > 0.9


def test_place_field_forms_where_the_animal_is():
    ec, hc, f = EntorhinalCortex(), Hippocampus(), NeuromodulatorField()
    hc.step({"grid": ec.grid_rates(np.array([0.3, -0.2]))}, f, 0.1)
    assert hc.n_recruited == 1
    here = hc.place_code(ec.grid_rates(np.array([0.3, -0.2])))
    far = hc.place_code(ec.grid_rates(np.array([-0.6, 0.5])))
    assert here[0] > 0.9 and far[0] == 0


def test_persistent_omissions_start_a_new_situation():
    hc, f = Hippocampus(), NeuromodulatorField()
    csc = np.zeros(hc.csc_size)
    csc[0] = 1
    for _ in range(2):                    # one omission is not enough, two are
        hc.reset()
        hc.step({"features": csc}, f, 0.1)
        f.release("dopamine", -0.3)      # omission dip, delta = -1
        f.update(0.1)
        hc.learn(f, 0.1)
        f.reset()
    hc.reset()
    assert len(hc.protos) == 2


def test_lesion_passes_plain_cue_features_only():
    hc, f = Hippocampus(lesion=True), NeuromodulatorField()
    csc = np.zeros(hc.csc_size)
    csc[3] = 1
    out = hc.step({"features": csc}, f, 0.1)
    assert out["features"][3] == 1 and out["features"][hc.csc_size:].sum() == 0


def test_bla_modulation_raises_replay_priority_of_those_episodes():
    hc, f = Hippocampus(), NeuromodulatorField()
    P = make_pairs(np.random.default_rng(1), 4)
    hc.step({"pattern": P, "encode": 1.0}, f, 0.1)
    before = hc.tags[-4:].copy()
    hc.step({"modulation": np.array([1.0, 0.0, 1.0, 0.0])}, f, 0.1)
    after = hc.tags[-4:]
    assert after[0] > 2 * before[0] and after[2] > 2 * before[2]
    assert np.allclose(after[[1, 3]], before[[1, 3]])


def test_cortisol_drives_brake_on_hpa():
    hc, f = Hippocampus(), NeuromodulatorField()
    lo = hc.step({"cortisol": 0.2}, f, 0.1)["hpa_inhibition"]
    hi = hc.step({"cortisol": 2.0}, f, 0.1)["hpa_inhibition"]
    assert 0 < lo < hi < hc.hpa_gain
