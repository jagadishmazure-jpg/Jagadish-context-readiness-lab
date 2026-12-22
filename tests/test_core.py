import pytest
from ctxready.core import Source, assess, dimensions, estate_report, flags
from ctxready.data import northharvest_sources, demo

def good(**kw):
    base = dict(name="crm", records=1000, expected_records=1000,
                updated_days_ago=1,
                populated=dict(name=1000, email=1000, address=1000, status=1000),
                conflicts=0, linked=1000)
    base.update(kw); return Source(**base)

def test_perfect_source_is_ready():
    r = assess(good()); assert r.verdict == "READY" and r.overall >= 0.98

def test_stale_source_flagged_and_penalised():
    r = assess(good(updated_days_ago=80))
    assert any("STALE" in f for f in r.flags) and r.weakest == "freshness"

def test_siloed_source_flagged():
    r = assess(good(linked=200))
    assert any("SILOED" in f for f in r.flags) and r.verdict == "NOT_READY"

def test_conflicting_source_flagged():
    r = assess(good(conflicts=300))
    assert any("CONFLICTING" in f for f in r.flags) and r.weakest == "consistency"

def test_fresh_but_conflicting_is_not_ready():
    # The core lesson: one bad dimension sinks the verdict.
    assert assess(good(updated_days_ago=0, conflicts=500)).verdict == "NOT_READY"

def test_empty_source_scores_zero():
    r = assess(Source("empty", 0, 100, 5, {}))
    assert r.overall == 0.0 and any("EMPTY" in f for f in r.flags)

def test_completeness_counts_required_fields_only():
    d = dimensions(good(populated=dict(name=1000, email=0, address=0, status=0)))
    assert d["completeness"] == pytest.approx(0.25)

def test_coverage_capped_at_one():
    assert dimensions(good(records=2000, linked=2000))["coverage"] == 1.0

def test_conditional_band():
    r = assess(good(linked=650)); assert r.verdict == "CONDITIONAL"

def test_estate_overall_is_worst_source_not_average():
    rep = estate_report([good(), good(name="bad", linked=100)])
    assert rep["blocking_source"] == "bad" and rep["overall"] == pytest.approx(0.1)

def test_estate_rejects_empty_input():
    with pytest.raises(ValueError): estate_report([])

def test_invalid_counts_rejected():
    with pytest.raises(ValueError): good(conflicts=2000)
    with pytest.raises(ValueError): good(linked=-1) if False else Source("x", 10, 10, -1, {})

def test_northharvest_fixture_shape():
    srcs = northharvest_sources(); assert len(srcs) == 5
    by = {s.name: assess(s) for s in srcs}
    assert by["crm"].verdict == "READY"
    assert by["support-desk"].verdict == "NOT_READY"

def test_demo_runs_and_names_blocker():
    out = demo(); assert "NorthHarvest" in out and "blocked by" in out
