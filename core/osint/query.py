import re


class OSINTQueryEngine:

    STOPWORDS = {
        "the", "a", "an", "and", "or", "to",
        "of", "in", "on", "for", "with", "while",
        "is", "are", "be", "this", "that",
        "it", "as", "by", "from", "into", "than",
        "system", "improve", "improving",
    }

    CONCEPTS = {
        "artificial intelligence": [
            "AI architecture",
            "AI systems",
            "machine intelligence",
        ],
        "adaptive learning": [
            "adaptive learning",
            "continual learning",
            "AI self-improvement",
        ],
        "risk": [
            "AI risk management",
            "risk assessment",
            "AI safety",
        ],
        "resources": [
            "AI resource optimization",
            "computational efficiency",
        ],
        "uncertainty": [
            "uncertainty management",
            "AI decision uncertainty",
        ],
        "long term growth": [
            "long-term AI development",
            "AI scalability",
            "AI system evolution",
        ],
        "performance": [
            "AI performance evaluation",
            "model evaluation",
        ],
        "verification": [
            "information verification",
            "evidence validation",
        ],
    }

    def extract(self, objective):

        text = " ".join(
            objective.lower().split()
        )

        queries = []

        # Match known multi-word concepts first.
        for concept, expansions in self.CONCEPTS.items():

            if concept in text:
                queries.extend(expansions)

        # Extract meaningful individual terms only
        # when they are not already represented.
        words = re.findall(
            r"[a-zA-Z][a-zA-Z-]{3,}",
            text,
        )

        for word in words:

            if word in self.STOPWORDS:
                continue

            if word in {
                "long",
                "term",
                "limited",
                "managing",
                "intelligently",
            }:
                continue

            candidate = word.replace("-", " ")

            if candidate not in queries:
                queries.append(candidate)

        # Remove duplicates while preserving order.
        unique = []

        for query in queries:
            query = query.strip()

            if query and query not in unique:
                unique.append(query)

        return unique

    def status(self):
        return {
            "status": "ready",
            "concepts": len(self.CONCEPTS),
            "stopwords": len(self.STOPWORDS),
        }
