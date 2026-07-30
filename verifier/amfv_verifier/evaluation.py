"""Logical success criteria for AMFV evaluation cases."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationCase:
    """The three independent checks for one evaluation case."""

    retrieval_hit: bool
    verdict_match: bool
    score_pass: bool


# lean-spec: AMFV.Verification.Evaluation.three_factor_gate_rejects_wrong_verdict
def case_passes(result: EvaluationCase) -> bool:
    """Require retrieval, verdict, and score checks to all pass."""
    return result.retrieval_hit is True and result.verdict_match is True and result.score_pass is True


def evaluation_violations(result: EvaluationCase) -> tuple[str, ...]:
    """Return stable reasons an evaluation case failed."""
    violations: list[str] = []
    if not isinstance(result.retrieval_hit, bool):
        violations.append("invalid_retrieval_hit")
    elif not result.retrieval_hit:
        violations.append("retrieval_miss")
    if not isinstance(result.verdict_match, bool):
        violations.append("invalid_verdict_match")
    elif not result.verdict_match:
        violations.append("verdict_mismatch")
    if not isinstance(result.score_pass, bool):
        violations.append("invalid_score_pass")
    elif not result.score_pass:
        violations.append("score_failure")
    return tuple(violations)


__all__ = ["EvaluationCase", "case_passes", "evaluation_violations"]
