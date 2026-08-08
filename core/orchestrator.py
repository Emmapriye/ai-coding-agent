from dataclasses import dataclass
from typing import Any


@dataclass
class CognitivePlan:
    objective: str
    iq: dict[str, Any]
    smartness: dict[str, Any]
    strategic: dict[str, Any]
    tactical: dict[str, Any]
    osint_context: dict[str, Any] | None = None
    decision: dict[str, Any] | None = None


class CognitiveOrchestrator:

    def __init__(
        self,
        iq,
        smartness,
        strategic,
        tactical,
        reasoning,
        critic,
        learning=None,
        feedback=None,
        adaptive_learning=None,
        performance=None,
        osint_context=None,
    ):
        self.iq = iq
        self.smartness = smartness
        self.strategic = strategic
        self.tactical = tactical
        self.reasoning = reasoning
        self.critic = critic
        self.learning = learning
        self.feedback = feedback
        self.adaptive_learning = adaptive_learning
        self.performance = performance
        self.osint_context = osint_context

    def analyze(
        self,
        objective: str,
        options: list[str],
    ):

        iq_state = {
            "iq": round(
                self.iq.state.iq,
                2,
            ),
            "level": self.iq.intelligence_level(),
            "experience": round(
                self.iq.state.experience,
                2,
            ),
        }

        # ---------------------------------------------
        # OSINT CONTEXT
        # ---------------------------------------------

        osint_result = None

        if self.osint_context is not None:
            osint_result = self.osint_context.build(
                objective
            )

        # ---------------------------------------------
        # SMARTNESS
        # ---------------------------------------------

        smartness_result = self.smartness.choose_strategy(
            objective
        )

        # ---------------------------------------------
        # STRATEGIC ANALYSIS
        # ---------------------------------------------

        strategic_result = self.strategic.formulate(
            objective
        )

        # ---------------------------------------------
        # TACTICAL ANALYSIS
        # ---------------------------------------------

        tactical_result = self.tactical.plan(
            objective
        )

        # ---------------------------------------------
        # REASONING
        # ---------------------------------------------

        decisions = self.reasoning.rank(
            options,
            objective,
        )

        if not decisions:
            raise ValueError(
                "Reasoning engine returned no decisions."
            )

        best = decisions[0]

        # ---------------------------------------------
        # CRITIC
        # ---------------------------------------------

        critique = self.critic.review(
            best,
            decisions,
        )

        decision = {
            "selected": best,
            "critique": critique,
        }

        return CognitivePlan(
            objective=objective,
            iq=iq_state,
            smartness=smartness_result,
            strategic=strategic_result,
            tactical=tactical_result,
            osint_context=osint_result,
            decision=decision,
        )

    def learn_from_outcome(
        self,
        plan: CognitivePlan,
        success: bool,
        actual: str,
        verified: bool = False,
    ):

        adaptive_result = None

        # ---------------------------------------------
        # ADAPTIVE LEARNING
        # ---------------------------------------------

        if self.adaptive_learning is not None:

            signal = self.adaptive_learning.analyze(
                plan=plan,
                success=success,
                actual=actual,
                verified=verified,
            )

            adaptive_result = self.adaptive_learning.apply(
                signal=signal,
                iq=self.iq,
                smartness=self.smartness,
                strategic=self.strategic,
                tactical=self.tactical,
            )

        # ---------------------------------------------
        # EXISTING LEARNING
        # ---------------------------------------------

        learning_result = None

        if self.learning is not None:

            selected = plan.decision["selected"]

            category = "precision"

            if selected["perspective"] > max(
                selected["ambition"],
                selected["precision"],
            ):
                category = "perspective"

            elif selected["ambition"] > max(
                selected["perspective"],
                selected["precision"],
            ):
                category = "ambition"

            learning_result = self.learning.learn(
                {"category": category},
                actual,
                success,
            )

        # ---------------------------------------------
        # FEEDBACK
        # ---------------------------------------------

        feedback_result = None

        if self.feedback is not None:

            selected = plan.decision["selected"]

            feedback_result = self.feedback.evaluate(
                decision=selected["option"],
                expected=(
                    "The selected action should "
                    "improve the AI system."
                ),
                actual=actual,
                success=success,
            )

        # ---------------------------------------------
        # PERFORMANCE
        # ---------------------------------------------

        performance_result = None

        if self.performance is not None:

            performance_result = self.performance.record(
                success=success,
                verified=verified,
                improvement=(
                    adaptive_result is not None
                    and adaptive_result.get(
                        "signal",
                        {},
                    ).get(
                        "improvement",
                        False,
                    )
                ),
            )

        return {
            "adaptive_learning": adaptive_result,
            "learning": learning_result,
            "feedback": feedback_result,
            "performance": performance_result,
        }

    def summary(
        self,
        plan: CognitivePlan,
    ):

        decision = plan.decision["selected"]

        result = {
            "iq": plan.iq,
            "smartness_focus": (
                plan.smartness["smartness_focus"]
            ),
            "strategic_focus": (
                plan.strategic["strategic_focus"]
            ),
            "tactical_focus": (
                plan.tactical["tactical_focus"]
            ),
            "selected_action": (
                decision["option"]
            ),
            "score": decision["score"],
            "approved": (
                plan.decision["critique"]["approved"]
            ),
        }

        # ---------------------------------------------
        # OSINT SUMMARY
        # ---------------------------------------------

        if plan.osint_context is not None:

            result["osint"] = {
                "evidence_count": (
                    plan.osint_context.get(
                        "evidence_count",
                        0,
                    )
                ),
                "average_confidence": (
                    plan.osint_context.get(
                        "average_confidence",
                        0.0,
                    )
                ),
                "high_confidence_count": (
                    plan.osint_context.get(
                        "high_confidence_count",
                        0,
                    )
                ),
            }

        # ---------------------------------------------
        # PERFORMANCE SUMMARY
        # ---------------------------------------------

        if self.performance is not None:

            result["performance"] = {
                "score": self.performance.score(),
                "status": self.performance.status(),
            }

        return result
