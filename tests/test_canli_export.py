"""The live page's network must carry Python's starting weights (KARARLAR #92)."""
import base64
import gzip

import numpy as np

from mozaik.bio.canli.__main__ import export
from mozaik.bio.skeleton import build_skeleton


def _decode_weights(d):
    raw = gzip.decompress(base64.b64decode(d["blob"]))
    S = d["S"]
    q = np.frombuffer(raw, "<u1", S, offset=2 * S).astype(float)
    pj = np.frombuffer(raw, "<u1", S, offset=3 * S).astype(int)
    w = np.array([p["w"] for p in d["projs"]])[pj]
    lo = np.array([p["wlo"] for p in d["projs"]])[pj]
    hi = np.array([p["whi"] for p in d["projs"]])[pj]
    return w * np.exp(lo + (hi - lo) * q / 255)


def test_page_weights_match_python():
    for scale in (1.0, 3.0):
        d = export(0, scale=scale)
        net = build_skeleton(seed=0, scale=scale).net
        rel = np.abs(_decode_weights(d) / net.sw - 1)
        assert rel.max() < 0.03, (scale, rel.max())
