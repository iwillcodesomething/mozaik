"""Registry of known findings the whole system must reproduce.

Status values (Turkish, shown in reports):
    GEÇTİ      reproduced, criterion met
    KISMEN     direction right, criterion not fully met
    KALDI      tested, not reproduced
    DENENMEDİ  listed target for a later version, no test yet

How a passing result came about (``how``):
    kendiliğinden  emerges from the mechanism; nothing tuned for this test
    ayarlandı      parameters were set to hit this target
    tasarımla      built into the mechanism by construction
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

GECTI, KISMEN, KALDI, DENENMEDI = "GEÇTİ", "KISMEN", "KALDI", "DENENMEDİ"


@dataclass
class Result:
    status: str
    measured: str
    criterion: str
    figure: Optional[object] = None  # matplotlib Figure
    note: str = ""


@dataclass
class Finding:
    id: str
    version: str
    title: str
    source: str
    how: str = ""
    fn: Optional[Callable[[], Result]] = None
    planned_criterion: str = ""


FINDINGS: List[Finding] = []


def finding(id, version, title, source, how):
    def deco(fn):
        FINDINGS.append(Finding(id, version, title, source, how, fn))
        return fn
    return deco


def future(id, version, title, source, criterion=""):
    FINDINGS.append(Finding(id, version, title, source, "",
                            None, criterion))
