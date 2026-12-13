from .v1 import build_v1, v1_connectome
from .v2 import build_v2, v2_connectome
from .v3 import build_v3, v3_connectome

# The newest circuit. Every finding, old or new, is tested on this one, so
# adding a region re-tests the whole system.
build_latest = build_v3
latest_connectome = v3_connectome

__all__ = ["build_v1", "v1_connectome", "build_v2", "v2_connectome",
           "build_v3", "v3_connectome", "build_latest", "latest_connectome"]
