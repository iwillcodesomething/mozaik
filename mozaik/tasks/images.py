"""Visual stimuli drawn on the fly (no image data sets are needed).

Images are float arrays in [0, 1] with 0.5 as the grey background, the way
stimuli are specified in physiology papers (luminance contrast around a
mean). Everything is drawn analytically with supersampling, so edges are
anti-aliased and positions and sizes can be set to a fraction of a pixel.
"""
from __future__ import annotations

import numpy as np

SS = 4  # supersampling factor for shapes


def _grid(size, ss=1):
    n = size * ss
    c = (np.arange(n) + 0.5) / ss - size / 2
    return np.meshgrid(c, c)  # x (columns), y (rows); origin at image centre


def grating(size=48, theta=0.0, wavelength=6.0, contrast=1.0, radius=None,
            phase=0.0, center=(0.0, 0.0), soft=1.0):
    """Sinusoidal grating; theta is the orientation of the bars in degrees
    (0 = vertical bars), inside a circular aperture of the given radius."""
    x, y = _grid(size)
    x, y = x - center[0], y - center[1]
    th = np.deg2rad(theta)
    u = x * np.cos(th) + y * np.sin(th)
    img = 0.5 * contrast * np.cos(2 * np.pi * u / wavelength + phase)
    if radius is not None:
        r = np.hypot(x, y)
        img *= np.clip((radius - r) / soft + 0.5, 0, 1)
    return 0.5 + img


def plaid(size=48, theta=0.0, contrast=0.5, mask_contrast=0.5, **kw):
    """Test grating plus an orthogonal mask grating (cross-orientation)."""
    a = grating(size, theta, contrast=contrast, **kw) - 0.5
    b = grating(size, theta + 90, contrast=mask_contrast, **kw) - 0.5
    return np.clip(0.5 + a + b, 0, 1)


def spot(size=48, center=(0.0, 0.0), radius=2.0, contrast=1.0):
    x, y = _grid(size, SS)
    m = (np.hypot(x - center[0], y - center[1]) <= radius).astype(float)
    m = m.reshape(size, SS, size, SS).mean(axis=(1, 3))
    return 0.5 + 0.5 * contrast * m


def bar(size=48, center=(0.0, 0.0), length=9.0, width=3.0, theta=0.0,
        polarity=1.0, contrast=0.8):
    """A bar; theta 0 = vertical; polarity +1 light, -1 dark."""
    x, y = _grid(size, SS)
    x, y = x - center[0], y - center[1]
    th = np.deg2rad(theta)
    u = x * np.cos(th) + y * np.sin(th)        # across the bar
    v = -x * np.sin(th) + y * np.cos(th)       # along the bar
    m = ((np.abs(u) <= width / 2) & (np.abs(v) <= length / 2)).astype(float)
    m = m.reshape(size, SS, size, SS).mean(axis=(1, 3))
    return m * polarity * 0.5 * contrast


SHAPES = ("daire", "kare", "üçgen", "artı", "elmas", "halka")


def shape_mask(name, size=48, center=(0.0, 0.0), scale=9.0, rot=0.0):
    x, y = _grid(size, SS)
    x, y = x - center[0], y - center[1]
    r = np.deg2rad(rot)
    xr = x * np.cos(r) + y * np.sin(r)
    yr = -x * np.sin(r) + y * np.cos(r)
    s = scale
    if name == "daire":
        m = np.hypot(xr, yr) <= s
    elif name == "halka":
        d = np.hypot(xr, yr)
        m = (d <= s) & (d >= 0.55 * s)
    elif name == "kare":
        m = (np.abs(xr) <= 0.85 * s) & (np.abs(yr) <= 0.85 * s)
    elif name == "elmas":
        m = np.abs(xr) + np.abs(yr) <= 1.2 * s
    elif name == "artı":
        w = 0.35 * s
        m = ((np.abs(xr) <= w) & (np.abs(yr) <= s)) | \
            ((np.abs(yr) <= w) & (np.abs(xr) <= s))
    elif name == "üçgen":
        # equilateral, apex up
        h = 1.5 * s
        yy = yr + h / 3
        m = (yy >= 0) & (yy <= h) & (np.abs(xr) <= (h - yy) / np.sqrt(3))
    else:
        raise ValueError(name)
    return m.astype(float).reshape(size, SS, size, SS).mean(axis=(1, 3))


def shape(name, size=48, center=(0.0, 0.0), scale=9.0, rot=0.0,
          contrast=0.8, noise=0.0, rng=None):
    img = 0.5 + 0.5 * contrast * shape_mask(name, size, center, scale, rot)
    if noise > 0:
        rng = rng or np.random.default_rng(0)
        img = img + rng.normal(0, noise, img.shape)
    return np.clip(img, 0, 1)


def random_shape(rng, name, size=48, jitter=5.0, scale=(7.5, 10.5),
                 rot=10.0, contrast=0.8, noise=0.0, center=(0.0, 0.0)):
    c = (center[0] + rng.uniform(-jitter, jitter),
         center[1] + rng.uniform(-jitter, jitter))
    return shape(name, size, c, rng.uniform(*scale), rng.uniform(-rot, rot),
                 contrast, noise, rng)


def search_display(rng, n_items, kind, present, size=64, cell=16):
    """Bars on a jittered grid (Treisman & Gelade 1980 with luminance
    polarity in place of colour).

    kind 'feature': target vertical among horizontal bars (all dark).
    kind 'conjunction': target dark vertical among light vertical and dark
    horizontal bars. Returns (image, item centres, target index or -1)."""
    n_cells = size // cell
    cells = rng.choice(n_cells * n_cells, n_items, replace=False)
    centres = []
    for c in cells:
        r, q = divmod(int(c), n_cells)
        centres.append(((q + 0.5) * cell - size / 2 + rng.uniform(-2, 2),
                        (r + 0.5) * cell - size / 2 + rng.uniform(-2, 2)))
    target = int(rng.integers(n_items)) if present else -1
    img = np.zeros((size, size))
    for i, c in enumerate(centres):
        if i == target:
            th, pol = 0.0, -1.0
        elif kind == "feature":
            th, pol = 90.0, -1.0
        else:
            th, pol = (0.0, 1.0) if i % 2 == 0 else (90.0, -1.0)
        img += bar(size, c, theta=th, polarity=pol)
    return np.clip(0.5 + img, 0, 1), np.array(centres), target
