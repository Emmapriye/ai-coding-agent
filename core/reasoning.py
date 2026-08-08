from dataclasses import dataclass
import re


@dataclass
class ReasoningEngine:
    perspective: float = 1.0
    ambition: float = 1.0
    precision: float = 1.0

    def _signals(self, option: str):
        text = option.lower()

        perspective = 0.0
        ambition = 0.0
        precision = 0.0
        risk = 0.0

        perspective_words = {
            "research": 1.2,
            "investigate": 1.3,
            "discover": 1.1,
            "understand": 1.0,
            "analyze": 1.2,
        }

        ambition_words = {
            "build": 1.2,
            "create": 1.1,
            "execute": 1.0,
            "improve": 1.0,
            "expand": 1.1,
        }

        precision_words = {
            "test": 1.3,
            "validate": 1.4,
            "verify": 1.4,
            "measure": 1.2,
            "audit": 1.3,
        }

        risk_words = {
            "delete": 1.5,
            "deploy": 0.8,
            "change": 0.5,
            "unknown": 0.8,
        }

        for word, value in perspective_words.items():
            if re.search(rf"\b{word}\b", text):
                perspective += value

        for word, value in ambition_words.items():
            if re.search(rf"\b{word}\b", text):
                ambition += value

        for word, value in precision_words.items():
            if re.search(rf"\b{word}\b", text):
                precision += value

        for word, value in risk_words.items():
            if re.search(rf"\b{word}\b", text):
                risk += value

        return perspective, ambition, precision, risk

    def score(self, option: str, context: str = ""):
        p, a, pr, risk = self._signals(option)

        perspective_score = self.perspective + p
        ambition_score = self.ambition + a
        precision_score = self.precision + pr

        base_score = (
            perspective_score * 1.20
            + ambition_score * 1.00
            + precision_score * 1.30
        )

        final_score = base_score - (risk * 0.50)

        return {
            "option": option,
            "perspective": round(perspective_score, 2),
            "ambition": round(ambition_score, 2),
            "precision": round(precision_score, 2),
            "risk": round(risk, 2),
            "score": round(final_score, 2),
            "context": context,
        }

    def rank(self, options, context=""):
        results = [
            self.score(option, context)
            for option in options
        ]

        return sorted(
            results,
            key=lambda item: item["score"],
            reverse=True,
        )
