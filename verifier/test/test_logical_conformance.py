"""Cross-language conformance tests over the shared logical fixture corpus."""

import json
from pathlib import Path

from amfv_verifier import evaluate_logical_record

FIXTURES = Path(__file__).resolve().parents[2] / "formal" / "fixtures" / "logical-eval.jsonl"


def test_python_runtime_matches_shared_logical_fixtures() -> None:
    """Python returns the same stable results expected from the Lean oracle."""
    for line in FIXTURES.read_text().splitlines():
        record = json.loads(line)
        expected = {
            "valid": record.pop("expected_valid"),
            "violations": record.pop("expected_violations"),
        }
        assert evaluate_logical_record(record) == expected


def test_python_runtime_rejects_non_object_json() -> None:
    """Non-object JSON values fail closed instead of raising."""
    assert evaluate_logical_record([]) == {"valid": False, "violations": ["invalid_input"]}
