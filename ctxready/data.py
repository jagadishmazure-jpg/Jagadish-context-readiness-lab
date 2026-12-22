"""Fictional NorthHarvest source systems."""
from .core import Source, assess, estate_report

def northharvest_sources():
    full = lambda n, **kw: dict(name=n, email=n, address=n, status=n, **kw)
    return [
        Source("crm", 980, 1000, 1, full(960), conflicts=20, linked=940),
        Source("orders-erp", 1000, 1000, 2, full(990), conflicts=30, linked=970),
        Source("support-desk", 640, 1000, 45,
               dict(name=640, email=500, address=200, status=640),
               conflicts=90, linked=210),
        Source("web-signups", 1200, 1000, 0,
               dict(name=1200, email=1180, address=300, status=1200),
               conflicts=240, linked=360),
        Source("legacy-spreadsheet", 0, 1000, 400, {}, conflicts=0, linked=0),
    ]

def demo() -> str:
    lines = ["NorthHarvest context-readiness report", "=" * 44]
    for src in northharvest_sources():
        r = assess(src)
        lines.append(f"{r.source:<20} {r.verdict:<12} weakest={r.weakest} "
                     f"({r.overall:.2f})")
        for f in r.flags:
            lines.append(f"    ! {f}")
    rep = estate_report(northharvest_sources()[:4])
    lines.append(f"Estate (excl. empty legacy): {rep['verdict']}, blocked by "
                 f"{rep['blocking_source']} / {rep['weakest_dimension']}, "
                 f"{rep['ready_count']} source(s) READY")
    lines.append("Lesson: fresh + complete is not enough if data is "
                 "siloed or conflicting.")
    return "\n".join(lines)
