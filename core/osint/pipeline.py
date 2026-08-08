from core.osint.collector import OSINTCollector
from core.osint.source_intelligence import SourceIntelligence
from core.osint.verification import OSINTVerifier
from core.osint.knowledge import KnowledgeStore


class OSINTPipeline:

    def __init__(
        self,
        collector=None,
        source_intelligence=None,
        verifier=None,
        knowledge=None,
    ):
        self.collector = (
            collector or OSINTCollector()
        )

        self.source_intelligence = (
            source_intelligence
            or SourceIntelligence()
        )

        self.verifier = (
            verifier or OSINTVerifier()
        )

        self.knowledge = (
            knowledge or KnowledgeStore.load()
        )

    def process(
        self,
        topic,
        title,
        content,
        source,
        source_type="public_web",
        reliability=0.5,
        recency=0.5,
        corroboration=0.0,
        evidence_quality=0.5,
        supporting_sources=0,
        contradicting_sources=0,
        source_confidences=None,
        metadata=None,
    ):

        # 1. Collect
        record = self.collector.collect(
            topic=topic,
            title=title,
            content=content,
            source=source,
            source_type=source_type,
            metadata=metadata,
        )

        # 2. Assess source
        assessment = self.source_intelligence.assess(
            source=source,
            source_type=source_type,
            reliability=reliability,
            recency=recency,
            corroboration=corroboration,
            evidence_quality=evidence_quality,
        )

        # 3. Verify claim
        verification = self.verifier.verify(
            claim=content,
            supporting_sources=supporting_sources,
            contradicting_sources=contradicting_sources,
            source_confidences=(
                source_confidences or []
            ),
        )

        # 4. Calculate storage confidence
        final_confidence = round(
            (
                assessment["confidence"] * 0.50
                + verification["confidence"] * 0.50
            ),
            4,
        )

        should_store = (
            final_confidence >= 0.65
            and verification["status"]
            not in {
                "contradicted",
                "insufficient_evidence",
            }
        )

        stored = None

        # 5. Store verified knowledge
        if should_store:
            stored = self.knowledge.add(
                topic=topic,
                claim=content,
                source=source,
                source_type=source_type,
                confidence=final_confidence,
                verified=(
                    verification["status"]
                    in {
                        "supported",
                        "strongly_supported",
                    }
                ),
            )

        return {
            "record": record,
            "source_assessment": assessment,
            "verification": verification,
            "final_confidence": final_confidence,
            "should_store": should_store,
            "stored": stored,
        }

    def status(self):
        return {
            "collector": self.collector.status(),
            "knowledge": self.knowledge.status(),
        }
