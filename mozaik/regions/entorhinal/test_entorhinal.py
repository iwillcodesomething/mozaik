import numpy as np

from mozaik.regions import EntorhinalCortex


def test_grid_cell_is_periodic_with_its_module_spacing():
    ec = EntorhinalCortex()
    lam = ec.spacings()[0]
    r0 = ec.grid_rates(np.array([0.1, 0.2]))
    # module 0 has orientation 0: a lattice vector of length lam at 30 degrees
    d = lam * np.array([np.cos(np.pi / 6), np.sin(np.pi / 6)])
    shifted = ec.grid_rates(np.array([0.1, 0.2]) + d)
    n = ec.n_phase ** 2
    assert np.allclose(r0[:n], shifted[:n], atol=1e-9)


def test_spacing_ratio():
    s = EntorhinalCortex().spacings()
    assert np.allclose(s[1:] / s[:-1], 1.42)


def test_passes_item_context_and_cue():
    ec = EntorhinalCortex()
    out = ec.step({"item": np.ones(4), "context": np.eye(4)[1], "cue": np.zeros(4)},
                  None, 0.1)
    assert set(out) == {"pattern", "context_code", "cue_code"}
