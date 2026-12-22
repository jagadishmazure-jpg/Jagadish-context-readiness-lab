"""Gate tests: the weakest-link rule cannot be bypassed by averaging,
and bad sources cannot slip through unflagged."""
from ctxready.core import Source, assess, estate_report
from ctxready.evals import evaluate

def src(name, **kw):
    base = dict(records=1000, expected_records=1000, updated_days_ago=0,
                populated=dict(name=1000, email=1000, address=1000, status=1000),
                conflicts=0, linked=1000)
    base.update(kw); return Source(name, **base)

def test_eval_gate_passes():
    r = evaluate(); assert r["passed"] and r["overall"] >= r["threshold"]

def test_overall_is_minimum_not_mean():
    r = assess(src("x", linked=600))          # 4 dims ~1.0, one 0.6
    assert r.overall == 0.6                    # mean would be ~0.92

def test_one_bad_source_blocks_whole_estate():
    rep = estate_report([src("a"), src("b"), src("c", conflicts=900)])
    assert rep["verdict"] == "NOT_READY" and rep["ready_count"] == 2

def test_boundary_stale_exactly_at_limit_not_flagged():
    assert assess(src("x", updated_days_ago=30)).flags == []

def test_boundary_silo_exactly_half_not_flagged():
    assert not any("SILOED" in f for f in assess(src("x", linked=500)).flags)

def test_missing_populated_fields_count_as_zero():
    r = assess(src("x", populated={})); assert r.dims["completeness"] == 0.0

def test_absent_source_cannot_be_ready():
    assert assess(Source("ghost", 0, 500, 0, {})).verdict == "NOT_READY"

def test_dimensions_all_within_unit_range():
    for s in [src("a"), src("b", conflicts=1000, linked=0, updated_days_ago=999)]:
        assert all(0.0 <= v <= 1.0 for v in assess(s).dims.values())
