class Critic:
    def review(self, decision: dict, alternatives: list[dict]):
        warnings = []

        if decision["risk"] > 1.0:
            warnings.append(
                "Decision carries elevated risk."
            )

        if len(alternatives) > 1:
            second = alternatives[1]

            if (
                decision["score"] - second["score"]
                < 0.5
            ):
                warnings.append(
                    "Decision margin is small; "
                    "consider additional evidence."
                )

        if decision["precision"] < 1.5:
            warnings.append(
                "Precision is relatively low."
            )

        return {
            "approved": len(warnings) == 0,
            "warnings": warnings,
        }
