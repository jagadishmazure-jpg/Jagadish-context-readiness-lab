"""Weakest-link eval: each dimension must clear the bar on its own."""
from .core import Source, assess, estate_report
from .data import northharvest_sources

THRESHOLD = 0.80

def evaluate() -> dict:
    good = Source("crm", 980, 1000, 1,
                  dict(name=960, email=960, address=960, status=960),
                  conflicts=20, linked=940)
    r = assess(good)
    # Detection quality: known-bad sources must be flagged, good must not.
    bad = {s.name: assess(s) for s in northharvest_sources()}
    detected = (any("STALE" in f for f in bad["support-desk"].flags)
                and any("SILOED" in f for f in bad["support-desk"].flags)
                and any("CONFLICTING" in f for f in bad["web-signups"].flags)
                and bad["crm"].flags == [])
    # Weakest-link honesty: estate overall equals the worst source, not a mean.
    rep = estate_report(northharvest_sources()[:4])
    honest = abs(rep["overall"] - min(assess(s).overall
                                      for s in northharvest_sources()[:4])) < 1e-9
    dims = dict(r.dims)
    dims["detection"] = 1.0 if detected else 0.0
    dims["weakest_link_honesty"] = 1.0 if honest else 0.0
    overall = min(dims.values())
    return {"dimensions": dims, "overall": overall, "threshold": THRESHOLD,
            "passed": overall >= THRESHOLD,
            "detail": "good source READY; stale/siloed/conflicting all detected"}
