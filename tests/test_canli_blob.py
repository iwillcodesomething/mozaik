"""The live page's compact form: what Python packs, the page has to unpack.

The page reads the blob as four arrays in a row, so a wrong width in one of
them silently shifts everything after it. This test unpacks the blob the same
way the page does and compares it with the network it was made from.
"""
import base64
import gzip

import numpy as np

from mozaik.bio.canli.__main__ import _net_dict
from mozaik.bio.skeleton import build_skeleton


def _unpack(d):
    """The same four reads as page.html, in the same order."""
    raw = gzip.decompress(base64.b64decode(d["blob"]))
    s, n = d["S"], d["N"]
    pw = 2 if d.get("enc", 2) >= 3 else 1
    o = 0
    step = np.frombuffer(raw, "<u2", count=s, offset=o); o += 2 * s
    q = np.frombuffer(raw, "<u1", count=s, offset=o); o += s
    proj = np.frombuffer(raw, f"<u{pw}", count=s, offset=o); o += pw * s
    ptr = np.frombuffer(raw, "<u4", count=n + 1, offset=o); o += 4 * (n + 1)
    assert o == len(raw), (o, len(raw))
    return step, q, proj, ptr


def test_blob_ag_ile_ayni():
    net = build_skeleton(seed=0, scale=1.0).net
    d = _net_dict(net)
    step, q, proj, ptr = _unpack(d)

    assert (proj == net.sproj).all()
    assert (ptr == net.pre_ptr).all()

    # the page rebuilds each presynaptic neuron's targets from ascending steps
    post = np.zeros(d["S"], np.int64)
    for i in range(net.N):
        p = 0
        for k in range(ptr[i], ptr[i + 1]):
            p = step[k] if k == ptr[i] else p + step[k]
            post[k] = p
    assert (post == net.spost).all()

    # one byte per weight: w * (0.75 + 0.5 q/255), under 0.1 % of the weight
    wp = np.array([pr.w for pr in net.projs])[net.sproj]
    w = wp * (0.75 + 0.5 * q / 255)
    assert np.abs(w - net.sw).max() < 1e-3 * wp.max()


def test_projeksiyon_indisinin_genisligi():
    """Below 256 projections one byte, above it two (enc 3)."""
    net = build_skeleton(seed=0, scale=1.0).net
    d = _net_dict(net)
    wide = len(net.projs) >= 256
    assert d["enc"] == (3 if wide else 2)
    _, _, proj, _ = _unpack(d)
    assert proj.max() < len(net.projs)
