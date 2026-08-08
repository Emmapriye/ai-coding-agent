from dataclasses import dataclass
from typing import Any


@dataclass
class LearningSignal:
    success: bool
    verified: bool
    improvement: bool
    mistake: bool
    confidence: float
    capability: str
    reason: str


class AdaptiveLearningEngine:

    def analyze(
        self,
        plan,
        success: bool,
        actual: str,
        verified: bool = False,
    ) -> LearningSignal:

        if not success:
            return LearningSignal(
                success=False,
                verified=verified,
                improvement=False,
                mistake=True,
                confidence=1.0,
                capability="adaptability",
                reason=(
                    "The outcome failed. The system should "
                    "identify the failure and adapt."
                ),
            )

        smartness = plan.smartness
        strategic = plan.strategic
        tactical = plan.tactical

        candidates = {
            "smartness": max(
                smartness["capability_scores"].values()
            ),
            "strategic": max(
                strategic["capability_scores"].values()
            ),
            "tactical": max(
                tactical["capability_scores"].values()
            ),
        }

        capability = max(
            candidates,
            key=candidates.get,
        )

        improvement = verified

        return LearningSignal(
            success=True,
            verified=verified,
            improvement=improvement,
            mistake=False,
            confidence=1.0 if verified else 0.7,
            capability=capability,
            reason=(
                f"Successful outcome attributed primarily "
                f"to {capability}."
            ),
        )

    def apply(
        self,
        signal: LearningSignal,
        iq=None,
        smartness=None,
        strategic=None,
        tactical=None,
    ):

        results: dict[str, Any] = {
            "signal": {
                "success": signal.success,
                "verified": signal.verified,
                "improvement": signal.improvement,
                "mistake": signal.mistake,
                "confidence": signal.confidence,
                "capability": signal.capability,
            }
        }

        # ---------------------------------------------
        # IQ / EXPERIENCE LEARNING
        # ---------------------------------------------

        if iq is not None:
            results["iq"] = iq.record_cycle(
                success=signal.success,
                verified=signal.verified,
                mistake=signal.mistake,
                improvement=signal.improvement,
            )

        # ---------------------------------------------
        # SMARTNESS LEARNING
        # ---------------------------------------------

        if signal.capability == "smartness":
            if smartness is not None:
                status = smartness.status()

                capability = max(
                    status,
                    key=status.get,
                )

                results["smartness"] = smartness.learn(
                    capability,
                    signal.success,
                )

        # ---------------------------------------------
        # STRATEGIC LEARNING
        # ---------------------------------------------

        elif signal.capability == "strategic":
            if strategic is not None:
                status = strategic.status()

                capability = max(
                    status,
                    key=status.get,
                )

                results["strategic"] = strategic.learn(
                    capability,
                    signal.success,
                )

        # ---------------------------------------------
        # TACTICAL LEARNING
        # ---------------------------------------------

        elif signal.capability == "tactical":
            if tactical is not None:
                status = tactical.status()

                capability = max(
                    status,
                    key=status.get,
                )

                results["tactical"] = tactical.learn(
                    capability,
                    signal.success,
                )

        results["reason"] = signal.reason

        return results
