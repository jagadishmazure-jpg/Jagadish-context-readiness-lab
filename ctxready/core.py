"""Context readiness: is this data fit to hand to an agent?

Five dimensions per source system, each 0..1:
  freshness    - how recently the source was updated (stale check)
  completeness - share of required fields actually populated
  consistency  - 1 - conflict rate vs other sources (conflicting check)
  connectivity - share of records linked to a shared key (silo check)
  coverage     - share of the expected entity population present

Overall readiness is the WEAKEST LINK (minimum dimension), because an
agent grounded on fresh, complete, but mutually conflicting data is
still grounded on wrong answers.
"""
from __future__ import annotations
from dataclasses import dataclass, field

REQUIRED_FIELDS = ("name", "email", "address", "status")
STALE_DAYS = 30
SILO_LINK_FLOOR = 0.50
CONFLICT_CEILING = 0.10

@dataclass
class Source:
    name: str
    records: int
    expected_records: int
    updated_days_ago: float
    populated: dict          # field -> count populated
    conflicts: int = 0       # records disagreeing with another source
    linked: int = 0          # records carrying a shared cross-system key

    def __post_init__(self):
        if self.records < 0 or self.expected_records <= 0:
            raise ValueError("record counts must be non-negative / positive")
        if self.conflicts > self.records or self.linked > self.records:
            raise ValueError("conflicts/linked cannot exceed records")
        if self.updated_days_ago < 0:
            raise ValueError("updated_days_ago cannot be negative")

def _clamp(x): return max(0.0, min(1.0, x))

def dimensions(src: Source) -> dict:
    if src.records == 0:
        return dict(freshness=0.0, completeness=0.0, consistency=0.0,
                    connectivity=0.0, coverage=0.0)
    freshness = _clamp(1.0 - src.updated_days_ago / (STALE_DAYS * 3))
    completeness = _clamp(sum(min(src.populated.get(f, 0), src.records)
                              for f in REQUIRED_FIELDS)
                          / (len(REQUIRED_FIELDS) * src.records))
    consistency = _clamp(1.0 - src.conflicts / src.records)
    connectivity = _clamp(src.linked / src.records)
    coverage = _clamp(src.records / src.expected_records)
    return dict(freshness=freshness, completeness=completeness,
                consistency=consistency, connectivity=connectivity,
                coverage=coverage)

def flags(src: Source) -> list:
    """Named failure modes a steward can act on."""
    out = []
    if src.updated_days_ago > STALE_DAYS:
        out.append(f"STALE: not updated in {src.updated_days_ago:g} days")
    if src.records and src.linked / src.records < SILO_LINK_FLOOR:
        out.append("SILOED: under half of records carry a shared key")
    if src.records and src.conflicts / src.records > CONFLICT_CEILING:
        out.append("CONFLICTING: over 10% of records disagree with another source")
    if src.records == 0:
        out.append("EMPTY: source contributes no records")
    return out

@dataclass
class Readiness:
    source: str
    dims: dict
    overall: float          # weakest link
    weakest: str
    verdict: str            # READY / CONDITIONAL / NOT_READY
    flags: list = field(default_factory=list)

def assess(src: Source) -> Readiness:
    dims = dimensions(src)
    weakest = min(dims, key=dims.get)
    overall = dims[weakest]
    verdict = ("READY" if overall >= 0.80 else
               "CONDITIONAL" if overall >= 0.55 else "NOT_READY")
    return Readiness(src.name, dims, overall, weakest, verdict, flags(src))

def estate_report(sources) -> dict:
    """Whole-estate view: the estate is only as ready as its worst source
    that an agent would actually read."""
    if not sources:
        raise ValueError("no sources supplied")
    results = [assess(s) for s in sources]
    worst = min(results, key=lambda r: r.overall)
    return {"sources": results, "overall": worst.overall,
            "blocking_source": worst.source, "weakest_dimension": worst.weakest,
            "verdict": worst.verdict,
            "ready_count": sum(r.verdict == "READY" for r in results)}
