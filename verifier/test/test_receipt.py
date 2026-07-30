"""Tests for structural verifier receipt validation."""

import pytest

from amfv_verifier import Verdict, VerificationValidationError, validate_verification


def test_validate_verification_accepts_witnessed_strong_support() -> None:
    """A strong verdict with known supporting evidence is accepted."""
    receipt = validate_verification(
        {
            "verdict": "strongly_supported",
            "supporting": ["e1"],
            "contradicting": [],
            "missing_context": False,
        },
        known_evidence={"e1"},
    )
    assert receipt.verdict is Verdict.STRONGLY_SUPPORTED


def test_validate_verification_requires_explicit_uncertainty_and_directional_evidence() -> None:
    """Omitted uncertainty and unsupported directional verdicts fail closed."""
    with pytest.raises(VerificationValidationError, match="invalid_missing_context"):
        validate_verification(
            {"verdict": "strongly_supported", "supporting": ["e1"], "contradicting": []},
            known_evidence={"e1"},
        )
    with pytest.raises(VerificationValidationError, match="invalid_known_evidence_collection"):
        validate_verification(
            {
                "verdict": "weakly_supported",
                "supporting": ["e"],
                "contradicting": [],
                "missing_context": False,
            },
            known_evidence="e1",
        )
    with pytest.raises(VerificationValidationError, match="directional_verdict_without_witness"):
        validate_verification(
            {
                "verdict": "weakly_supported",
                "supporting": [],
                "contradicting": [],
                "missing_context": False,
            },
            known_evidence={"e1"},
        )


# lean-spec-test: AMFV.Verification.Receipt.known_counterexamples_invalid
def test_validate_verification_rejects_adversarial_receipts() -> None:
    """Unknown, overlapping, duplicate, and unwitnessed evidence is rejected."""
    payloads = [
        {
            "verdict": "strongly_supported",
            "supporting": ["unknown"],
            "contradicting": [],
            "missing_context": False,
        },
        {
            "verdict": "unclear",
            "supporting": ["e1"],
            "contradicting": ["e1"],
            "missing_context": False,
        },
        {
            "verdict": "weakly_supported",
            "supporting": ["e1", "e1"],
            "contradicting": [],
            "missing_context": False,
        },
        {
            "verdict": "strongly_supported",
            "supporting": [],
            "contradicting": [],
            "missing_context": True,
        },
    ]
    for payload in payloads:
        with pytest.raises(VerificationValidationError):
            validate_verification(payload, known_evidence={"e1"})
