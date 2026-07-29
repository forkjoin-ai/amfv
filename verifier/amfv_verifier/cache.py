"""Fail-closed admission policy for cached verification receipts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class CacheEntry:
    """A cached verification result and its reuse boundary."""

    claim_key: str
    scope_key: str
    verified_at: datetime | None
    valid_until: datetime | None
    evidence_ids: tuple[str, ...]
    trace_ids: tuple[str, ...]


@dataclass(frozen=True)
class CacheQuery:
    """The exact claim, scope, and time requested from the cache."""

    claim_key: str
    scope_key: str
    as_of: datetime


def _is_aware(value: object) -> bool:
    return isinstance(value, datetime) and value.tzinfo is not None and value.utcoffset() is not None


def _utc(value: datetime) -> datetime:
    return value.astimezone(UTC)


# lean-spec: AMFV.Verification.CacheAdmission.admissible_rejects_stale_entry
def cache_admission_violations(entry: CacheEntry, query: CacheQuery) -> tuple[str, ...]:
    """Return stable reasons that a cache entry cannot be reused."""
    violations: list[str] = []
    if (
        not isinstance(entry.claim_key, str)
        or not entry.claim_key
        or not isinstance(query.claim_key, str)
        or not query.claim_key
    ):
        violations.append("invalid_claim_key")
    if (
        not isinstance(entry.scope_key, str)
        or not entry.scope_key
        or not isinstance(query.scope_key, str)
        or not query.scope_key
    ):
        violations.append("invalid_scope_key")
    if entry.claim_key != query.claim_key:
        violations.append("claim_mismatch")
    if entry.scope_key != query.scope_key:
        violations.append("scope_mismatch")
    if not isinstance(entry.evidence_ids, tuple):
        violations.append("invalid_evidence_collection")
    elif not entry.evidence_ids:
        violations.append("empty_evidence")
    elif any(not isinstance(identifier, str) or not identifier for identifier in entry.evidence_ids):
        violations.append("invalid_evidence_id")
    if not isinstance(entry.trace_ids, tuple):
        violations.append("invalid_trace_collection")
    elif not entry.trace_ids:
        violations.append("empty_trace")
    elif any(not isinstance(identifier, str) or not identifier for identifier in entry.trace_ids):
        violations.append("invalid_trace_id")
    if entry.verified_at is None or entry.valid_until is None:
        violations.append("missing_validity")
        return tuple(violations)
    if not all(_is_aware(value) for value in (entry.verified_at, entry.valid_until, query.as_of)):
        violations.append("naive_timestamp")
        return tuple(violations)
    try:
        verified_at = _utc(entry.verified_at)
        valid_until = _utc(entry.valid_until)
        as_of = _utc(query.as_of)
    except (OverflowError, OSError, ValueError):
        violations.append("timestamp_out_of_range")
        return tuple(violations)
    if verified_at > valid_until:
        violations.append("invalid_validity_interval")
    if verified_at > as_of:
        violations.append("verified_in_future")
    if as_of > valid_until:
        violations.append("stale_entry")
    return tuple(violations)


def is_cache_entry_admissible(entry: CacheEntry, query: CacheQuery) -> bool:
    """Return whether an entry may be reused for an exact cache query."""
    return not cache_admission_violations(entry, query)


__all__ = [
    "CacheEntry",
    "CacheQuery",
    "cache_admission_violations",
    "is_cache_entry_admissible",
]
