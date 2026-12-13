"""Anatomical wiring layer.

A Pathway connects an output port of one region to an input port of another.
Each pathway records its transmitter and an anatomical reference so the
wiring diagram can be audited. In V8 the hand-set ``weight`` values will be
replaced by strengths taken from public connectivity atlases.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class Pathway:
    source: str        # "region.port"
    target: str        # "region.port"
    transmitter: str   # glutamate, GABA, dopamine, ...
    weight: float = 1.0
    reference: str = ""

    @property
    def src_region(self) -> str:
        return self.source.split(".")[0]

    @property
    def src_port(self) -> str:
        return self.source.split(".")[1]

    @property
    def dst_region(self) -> str:
        return self.target.split(".")[0]

    @property
    def dst_port(self) -> str:
        return self.target.split(".")[1]


@dataclass
class Connectome:
    pathways: List[Pathway] = field(default_factory=list)

    def add(self, *pathways: Pathway) -> "Connectome":
        self.pathways.extend(pathways)
        return self

    def into(self, region: str) -> List[Pathway]:
        return [p for p in self.pathways if p.dst_region == region]

    def plan(self, region: str) -> list:
        """Pathways into ``region`` as (src_region, src_port, dst_port,
        weight) tuples, cached: the brain reads them every time step. The
        cache is rebuilt whenever the pathway list changes."""
        key = (id(self.pathways), len(self.pathways))
        cache = self.__dict__.setdefault("_plan_cache", {})
        if cache.get("_key") != key:
            cache.clear()
            cache["_key"] = key
        if region not in cache:
            cache[region] = [(p.src_region, p.src_port, p.dst_port, p.weight)
                             for p in self.into(region)]
        return cache[region]

    def as_markdown(self) -> str:
        rows = ["| Kaynak | Hedef | İleti | Ağırlık | Kaynakça |",
                "|---|---|---|---|---|"]
        for p in self.pathways:
            rows.append(f"| {p.source} | {p.target} | {p.transmitter} | "
                        f"{p.weight:g} | {p.reference} |")
        return "\n".join(rows)
