"""Tests for cache admission policy."""

from datetime import UTC, datetime
from typing import cast
from zoneinfo import ZoneInfo

from amfv_verifier import CacheEntry, CacheQuery, cache_admission_violations, is_cache_entry_admissible


def _time(day: int) -> datetime:
    return datetime.fromtimestamp(day, tz=UTC)


def test_cache_admission_accepts_exact_fresh_entry() -> None:
    """Exact identity, evidence, trace, and validity admit a cache entry."""
    entry = CacheEntry("claim", "scope", _time(10), _time(20), ("e1",), ("t1",))
    assert is_cache_entry_admissible(entry, CacheQuery("claim", "scope", _time(15)))


# lean-spec-test: AMFV.Verification.CacheAdmission.admissible_rejects_stale_entry
def test_cache_admission_rejects_stale_and_incomplete_entries() -> None:
    """Stale and missing-validity entries fail closed."""
    stale = CacheEntry("claim", "scope", _time(10), _time(20), ("e1",), ("t1",))
    assert cache_admission_violations(stale, CacheQuery("claim", "scope", _time(21))) == ("stale_entry",)

    incomplete = CacheEntry("claim", "scope", None, None, (), ())
    assert cache_admission_violations(incomplete, CacheQuery("claim", "scope", _time(15))) == (
        "empty_evidence",
        "empty_trace",
        "missing_validity",
    )


def test_cache_admission_orders_dst_fold_instants_in_utc() -> None:
    """Repeated wall-clock times are compared as instants, not local labels."""
    pacific = ZoneInfo("America/Los_Angeles")
    earlier = datetime(2025, 11, 2, 1, 30, tzinfo=pacific, fold=0)
    later = datetime(2025, 11, 2, 1, 30, tzinfo=pacific, fold=1)
    entry = CacheEntry("claim", "scope", later, later, ("e1",), ("t1",))

    assert cache_admission_violations(entry, CacheQuery("claim", "scope", earlier)) == ("verified_in_future",)


def test_cache_admission_rejects_empty_query_identity() -> None:
    """Empty query keys are invalid in addition to failing exact identity."""
    entry = CacheEntry("claim", "scope", _time(10), _time(20), ("e1",), ("t1",))
    assert cache_admission_violations(entry, CacheQuery("", "", _time(15)))[:2] == (
        "invalid_claim_key",
        "invalid_scope_key",
    )


def test_cache_admission_rejects_string_collections() -> None:
    """Strings cannot impersonate evidence and trace collections."""
    entry = CacheEntry(
        "claim",
        "scope",
        _time(10),
        _time(20),
        cast(tuple[str, ...], "evidence"),
        cast(tuple[str, ...], "trace"),
    )
    assert cache_admission_violations(entry, CacheQuery("claim", "scope", _time(15)))[:2] == (
        "invalid_evidence_collection",
        "invalid_trace_collection",
    )
