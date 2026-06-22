"""WO-021 — AI validation and FDA CDS governance controls."""
from dataclasses import dataclass

CDS_DISCLAIMER = (
    "Clinical decision support for healthcare professional use only. "
    "Not intended to replace independent clinical judgment. "
    "See docs/compliance/fda-cds-exemption.md for regulatory classification."
)

MIN_CONFIDENCE = 0.50
REQUIRED_EVIDENCE_LEVELS = {"1", "2", "3"}


@dataclass
class GovernanceIssue:
    code: str
    message: str


def validate_recommendation(recommendations) -> tuple[bool, list[GovernanceIssue]]:
    """Validate treatment recommendations against governance rules."""
    issues: list[GovernanceIssue] = []

    for i, rec in enumerate(recommendations):
        if rec.confidence < MIN_CONFIDENCE:
            issues.append(GovernanceIssue(
                code="LOW_CONFIDENCE",
                message=f"Recommendation {i}: confidence {rec.confidence} below minimum {MIN_CONFIDENCE}",
            ))
        if rec.evidenceLevel not in REQUIRED_EVIDENCE_LEVELS:
            issues.append(GovernanceIssue(
                code="INVALID_EVIDENCE",
                message=f"Recommendation {i}: evidence level '{rec.evidenceLevel}' not permitted",
            ))
        if not rec.rationale or len(rec.rationale) < 10:
            issues.append(GovernanceIssue(
                code="MISSING_RATIONALE",
                message=f"Recommendation {i}: clinical rationale required",
            ))

    return len(issues) == 0, issues


def is_cds_exempt() -> bool:
    """POTB CDS meets FDA exemption criteria: HCP-facing, transparent rationale, independent review."""
    return True
