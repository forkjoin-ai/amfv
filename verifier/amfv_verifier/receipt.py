"""Structural validation for medical verification receipts."""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from enum import StrEnum


class Verdict(StrEnum):
    """The five-level AMFV verification verdict."""

    STRONGLY_SUPPORTED = "strongly_supported"
    WEAKLY_SUPPORTED = "weakly_supported"
    UNCLEAR = "unclear"
    WEAKLY_UNSUBSTANTIATED = "weakly_unsubstantiated"
    STRONGLY_UNSUBSTANTIATED = "strongly_unsubstantiated"


@dataclass(frozen=True)
class VerificationReceipt:
    """A verifier verdict with explicit evidence references."""

    verdict: Verdict
    supporting: tuple[str, ...]
    contradicting: tuple[str, ...]
    missing_context: bool = False


class VerificationValidationError(ValueError):
    """Raised when a verification receipt violates structural policy."""

    def __init__(self, violations: Collection[str]) -> None:
        self.violations = tuple(violations)
        super().__init__(", ".join(self.violations))


def _string_tuple(payload: Mapping[str, object], name: str) -> tuple[str, ...]:
    value = payload.get(name)
    if not isinstance(value, list) or any(not isinstance(item, str) or not item for item in value):
        raise VerificationValidationError((f"invalid_{name}",))
    return tuple(value)


# lean-spec: AMFV.Verification.Receipt.known_counterexamples_invalid
def verification_violations(
    receipt: VerificationReceipt,
    *,
    known_evidence: Collection[str],
) -> tuple[str, ...]:
    """Return stable structural violations for a verifier receipt."""
    violations: list[str] = []
    if isinstance(known_evidence, (str, bytes)):
        violations.append("invalid_known_evidence_collection")
        known_items: tuple[object, ...] = ()
    else:
        known_items = tuple(known_evidence)
    if not isinstance(receipt.supporting, tuple) or not isinstance(receipt.contradicting, tuple):
        violations.append("invalid_evidence_collection")
    supporting_items = receipt.supporting if isinstance(receipt.supporting, tuple) else ()
    contradicting_items = receipt.contradicting if isinstance(receipt.contradicting, tuple) else ()
    known = {identifier for identifier in known_items if isinstance(identifier, str)}
    supporting = {identifier for identifier in supporting_items if isinstance(identifier, str)}
    contradicting = {identifier for identifier in contradicting_items if isinstance(identifier, str)}
    if not isinstance(receipt.verdict, Verdict):
        violations.append("invalid_verdict")
    if any(not isinstance(identifier, str) or not identifier for identifier in known_items):
        violations.append("invalid_known_evidence_id")
    if any(not isinstance(identifier, str) or not identifier for identifier in supporting_items + contradicting_items):
        violations.append("invalid_evidence_id")
    if not isinstance(receipt.missing_context, bool):
        violations.append("invalid_missing_context")
    if not supporting.issubset(known) or not contradicting.issubset(known):
        violations.append("unknown_evidence_id")
    if supporting & contradicting:
        violations.append("overlapping_evidence_id")
    if len(supporting_items) != len(supporting) or len(contradicting_items) != len(contradicting):
        violations.append("duplicate_evidence_id")
    if receipt.verdict is Verdict.STRONGLY_SUPPORTED and (
        not supporting_items or contradicting_items or receipt.missing_context
    ):
        violations.append("extreme_verdict_without_witness")
    if receipt.verdict is Verdict.STRONGLY_UNSUBSTANTIATED and (
        not contradicting_items or supporting_items or receipt.missing_context
    ):
        violations.append("extreme_verdict_without_witness")
    if receipt.verdict is Verdict.WEAKLY_SUPPORTED and not supporting_items:
        violations.append("directional_verdict_without_witness")
    if receipt.verdict is Verdict.WEAKLY_UNSUBSTANTIATED and not contradicting_items:
        violations.append("directional_verdict_without_witness")
    return tuple(violations)


def validate_verification(
    payload: Mapping[str, object],
    *,
    known_evidence: Collection[str],
) -> VerificationReceipt:
    """Parse and validate an untrusted verification payload."""
    try:
        verdict = Verdict(payload.get("verdict"))
    except (TypeError, ValueError) as error:
        raise VerificationValidationError(("invalid_verdict",)) from error
    missing_context = payload.get("missing_context")
    if not isinstance(missing_context, bool):
        raise VerificationValidationError(("invalid_missing_context",))
    receipt = VerificationReceipt(
        verdict=verdict,
        supporting=_string_tuple(payload, "supporting"),
        contradicting=_string_tuple(payload, "contradicting"),
        missing_context=missing_context,
    )
    violations = verification_violations(receipt, known_evidence=known_evidence)
    if violations:
        raise VerificationValidationError(violations)
    return receipt


__all__ = [
    "VerificationReceipt",
    "VerificationValidationError",
    "Verdict",
    "validate_verification",
    "verification_violations",
]
