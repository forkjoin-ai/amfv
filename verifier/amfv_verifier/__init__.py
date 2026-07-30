"""Medical fact verification component for AMFV."""

from amfv_verifier.cache import CacheEntry, CacheQuery, cache_admission_violations, is_cache_entry_admissible
from amfv_verifier.evaluation import EvaluationCase, case_passes, evaluation_violations
from amfv_verifier.logical import SCHEMA_VERSION, evaluate_logical_record
from amfv_verifier.receipt import (
    Verdict,
    VerificationReceipt,
    VerificationValidationError,
    validate_verification,
    verification_violations,
)

__all__ = [
    "SCHEMA_VERSION",
    "CacheEntry",
    "CacheQuery",
    "EvaluationCase",
    "VerificationReceipt",
    "VerificationValidationError",
    "Verdict",
    "cache_admission_violations",
    "case_passes",
    "evaluate_logical_record",
    "evaluation_violations",
    "is_cache_entry_admissible",
    "validate_verification",
    "verification_violations",
]
