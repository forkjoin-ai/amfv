"""Tests for three-factor evaluation success."""

from typing import cast

from amfv_verifier import EvaluationCase, case_passes


# lean-spec-test: AMFV.Verification.Evaluation.three_factor_gate_rejects_wrong_verdict
def test_case_pass_requires_verdict_match() -> None:
    """Retrieval and score cannot hide a wrong verdict."""
    assert not case_passes(EvaluationCase(retrieval_hit=True, verdict_match=False, score_pass=True))
    assert case_passes(EvaluationCase(retrieval_hit=True, verdict_match=True, score_pass=True))


def test_case_pass_rejects_truthy_non_booleans() -> None:
    """Untrusted truthy values cannot impersonate completed checks."""
    result = EvaluationCase(
        retrieval_hit=cast(bool, "yes"),
        verdict_match=cast(bool, "yes"),
        score_pass=cast(bool, "yes"),
    )
    assert not case_passes(result)
