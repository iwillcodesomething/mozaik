from .registry import FINDINGS, Finding, Result

__all__ = ["FINDINGS", "Finding", "Result", "load_all"]


def load_all():
    """Import every version's findings so they register themselves."""
    from . import findings_v1  # noqa: F401
    from . import findings_v2  # noqa: F401
    from . import findings_v3  # noqa: F401
    from . import findings_v4  # noqa: F401
    return FINDINGS
