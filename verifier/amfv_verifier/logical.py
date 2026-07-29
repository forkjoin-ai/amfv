"""Python mirror of the development-only Lean logical evaluator."""

from __future__ import annotations

import math
from collections.abc import Mapping
from datetime import UTC, datetime

from amfv_verifier.cache import CacheEntry, CacheQuery, cache_admission_violations
from amfv_verifier.evaluation import EvaluationCase, evaluation_violations
from amfv_verifier.receipt import Verdict, VerificationReceipt, verification_violations

SCHEMA_VERSION = "amfv.logic.v1"
MAX_LOGICAL_TIME = 253_402_300_799


def _nat(record: Mapping[str, object], name: str) -> int:
    value = record.get(name)
    if isinstance(value, bool):
        raise ValueError(name)
    if isinstance(value, int) and value >= 0:
        return value
    if isinstance(value, float) and math.isfinite(value) and value >= 0 and value.is_integer():
        return int(value)
    raise ValueError(name)


def _nat_ids(record: Mapping[str, object], name: str) -> tuple[str, ...]:
    value = record.get(name)
    if not isinstance(value, list):
        raise ValueError(name)
    return tuple(str(_nat({"value": item}, "value")) for item in value)


def _bool(record: Mapping[str, object], name: str) -> bool:
    value = record.get(name)
    if not isinstance(value, bool):
        raise ValueError(name)
    return value


def _logical_time(value: int) -> datetime:
    if value > MAX_LOGICAL_TIME:
        raise ValueError("logical timestamp exceeds the supported UTC range")
    return datetime.fromtimestamp(value, tz=UTC)


def evaluate_logical_record(record: Mapping[str, object]) -> dict[str, object]:
    """Evaluate one ``amfv.logic.v1`` structural record."""
    if not isinstance(record, Mapping):
        return {"valid": False, "violations": ["invalid_input"]}
    try:
        if record.get("schema") != SCHEMA_VERSION:
            raise ValueError("schema")
        kind = record.get("kind")
        if kind == "verifier_receipt":
            known = _nat_ids(record, "known_evidence")
            receipt = VerificationReceipt(
                verdict=Verdict(record.get("verdict")),
                supporting=_nat_ids(record, "supporting"),
                contradicting=_nat_ids(record, "contradicting"),
                missing_context=_bool(record, "missing_context"),
            )
            violations = verification_violations(receipt, known_evidence=known)
        elif kind == "cache_admission":
            entry = CacheEntry(
                claim_key=str(_nat(record, "entry_claim_key")),
                scope_key=str(_nat(record, "entry_scope_key")),
                verified_at=_logical_time(_nat(record, "verified_at")),
                valid_until=_logical_time(_nat(record, "valid_until")),
                evidence_ids=("evidence",) if _nat(record, "evidence_count") else (),
                trace_ids=("trace",) if _nat(record, "trace_count") else (),
            )
            query = CacheQuery(
                claim_key=str(_nat(record, "query_claim_key")),
                scope_key=str(_nat(record, "query_scope_key")),
                as_of=_logical_time(_nat(record, "as_of")),
            )
            violations = cache_admission_violations(entry, query)
        elif kind == "evaluation_case":
            violations = evaluation_violations(
                EvaluationCase(
                    retrieval_hit=_bool(record, "retrieval_hit"),
                    verdict_match=_bool(record, "verdict_match"),
                    score_pass=_bool(record, "score_pass"),
                )
            )
        else:
            raise ValueError("kind")
    except (OverflowError, OSError, TypeError, ValueError):
        violations = ("invalid_input",)
    return {"valid": not violations, "violations": list(violations)}


__all__ = ["SCHEMA_VERSION", "evaluate_logical_record"]
