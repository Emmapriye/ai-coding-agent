from dataclasses import dataclass
from typing import Any


@dataclass
class OutcomeResult:
    success: bool
    score: float
    reason: str
    evidence: dict[str, Any]


class OutcomeVerifier:

    def verify(
        self,
        expected: dict[str, Any],
        actual: dict[str, Any],
    ) -> OutcomeResult:

        if not expected:
            return OutcomeResult(
                success=False,
                score=0.0,
                reason="No expected outcome was defined.",
                evidence={},
            )

        if not actual:
            return OutcomeResult(
                success=False,
                score=0.0,
                reason="No actual outcome was observed.",
                evidence={},
            )

        matched = 0
        total = len(expected)

        for key, expected_value in expected.items():

            if key not in actual:
                continue

            if actual[key] == expected_value:
                matched += 1

        score = matched / total if total else 0.0

        success = score >= 0.7

        if success:
            reason = "Observed outcome sufficiently matched expectations."
        else:
            reason = "Observed outcome did not sufficiently match expectations."

        return OutcomeResult(
            success=success,
            score=round(score, 3),
            reason=reason,
            evidence={
                "expected": expected,
                "actual": actual,
                "matched": matched,
                "total": total,
            },
        )
