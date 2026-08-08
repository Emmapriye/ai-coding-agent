from core.osint.query import OSINTQueryEngine
from core.osint.research import OSINTResearchEngine
from core.osint.sources.manager import SourceAdapterManager
from core.osint.knowledge import KnowledgeStore
from core.osint.source_intelligence import SourceIntelligence
from core.osint.verification import OSINTVerifier
from core.osint.evidence import EvidenceProcessor
from core.osint.evidence_store import EvidenceStore
from core.osint.corroboration import CorroborationEngine
from core.osint.conflict import ConflictAnalyzer
from core.osint.source_reliability import SourceReliabilityEngine
from core.osint.observation import create_observation
from core.osint.observation_store import ObservationStore
from core.osint.source_identity import SourceIdentityResolver
from core.osint.fusion import IntelligenceFusionEngine
from core.osint.change_detection import ChangeDetectionEngine
from core.osint.alerts import AlertEngine
from core.osint.alert_triage import AlertTriageEngine
from core.osint.change_detection import ChangeDetectionEngine
from core.osint.alerts import AlertEngine


class OSINTCoordinator:

    def __init__(
        self,
        query_engine=None,
        research_engine=None,
        source_manager=None,
        knowledge=None,
        source_intelligence=None,
        verifier=None,
        evidence_processor=None,
        evidence_store=None,
        corroboration=None,
        conflict=None,
        fusion=None,
        source_reliability=None,
        source_identity=None,
        observation_store=None,
        change_detection=None,
        alert_engine=None,
    ):
        self.query_engine = (
            query_engine or OSINTQueryEngine()
        )

        self.research_engine = (
            research_engine or OSINTResearchEngine()
        )

        self.source_manager = (
            source_manager or SourceAdapterManager()
        )

        self.knowledge = (
            knowledge or KnowledgeStore.load()
        )

        self.source_intelligence = (
            source_intelligence
            or SourceIntelligence()
        )

        self.verifier = (
            verifier or OSINTVerifier()
        )

        self.evidence_processor = (
            evidence_processor
            or EvidenceProcessor()
        )

        self.evidence_store = (
            evidence_store
            or EvidenceStore.load()
        )

        self.corroboration = (
            corroboration
            or CorroborationEngine()
        )

        self.observation_store = (
            observation_store
            or ObservationStore()
        )

        self.change_detection = (
            change_detection
            or ChangeDetectionEngine(
                self.observation_store
            )
        )

        self.alert_engine = (
            alert_engine
            or AlertEngine()
        )

        self.alert_triage = (
            AlertTriageEngine()
        )

        self.conflict = (
            conflict
            or ConflictAnalyzer()
        )

        self.fusion = (
            fusion
            or IntelligenceFusionEngine()
        )

        self.source_reliability = (
            source_reliability
            or SourceReliabilityEngine()
        )

        self.source_identity = (
            source_identity
            or SourceIdentityResolver()
        )

    @staticmethod
    def _claim_key(content):
        return " ".join(
            str(content).strip().lower().split()
        )

    def investigate(
        self,
        objective,
        max_queries=5,
    ):
        # -------------------------------------------------
        # 1. Extract research concepts
        # -------------------------------------------------

        keywords = self.query_engine.extract(
            objective
        )

        # -------------------------------------------------
        # 2. Generate prioritized research tasks
        # -------------------------------------------------

        research_tasks = self.research_engine.generate(
            objective=objective,
            keywords=keywords,
        )

        research_tasks = research_tasks[:max_queries]

        results = []

        total_evidence = 0
        stored_evidence = 0
        duplicate_evidence = 0

        # -------------------------------------------------
        # 3. Execute each research task
        # -------------------------------------------------

        for task in research_tasks:

            query = task["query"]

            collected = (
                self.source_manager.collect_all(
                    query
                )
            )

            # ---------------------------------------------
            # Flatten successful source results
            # ---------------------------------------------

            source_items = []

            for adapter_name, adapter_result in (
                collected.items()
            ):

                if not adapter_result.get(
                    "success",
                    False,
                ):
                    continue

                for item in adapter_result.get(
                    "results",
                    [],
                ):

                    source_items.append({
                        "adapter": adapter_name,
                        "item": item,
                    })

            # ---------------------------------------------
            # Group sources by normalized claim
            # ---------------------------------------------

            claim_groups = {}

            for entry in source_items:

                item = entry["item"]

                claim = item.get(
                    "content",
                    "",
                )

                claim_key = self._claim_key(
                    claim
                )

                if not claim_key:
                    continue

                claim_groups.setdefault(
                    claim_key,
                    []
                ).append(entry)

            processed_sources = {}

            # -------------------------------------------------
            # 4. Analyze each claim as a group
            # -------------------------------------------------

            for claim_key, entries in (
                claim_groups.items()
            ):

                corroboration_sources = []

                for entry in entries:

                    item = entry["item"]

                    source = item.get(
                        "source",
                        "unknown",
                    )

                    source_type = item.get(
                        "source_type",
                        "unknown",
                    )

                    # -----------------------------------------
                    # Source reliability assessment
                    # -----------------------------------------
                    reliability_assessment = (
                        self.source_reliability.assess(
                            source=source,
                            source_type=source_type,
                            recency=0.5,
                            evidence_quality=0.5,
                            corroboration=0.0,
                        )
                    )

                    # Use the reliability engine as the
                    # baseline source-quality assessment.
                    assessment = (
                        self.source_intelligence.assess(
                            source=source,
                            source_type=source_type,
                            reliability=(
                                reliability_assessment[
                                    "reliability"
                                ]
                            ),
                            recency=(
                                reliability_assessment[
                                    "recency"
                                ]
                            ),
                            corroboration=0.0,
                            evidence_quality=(
                                reliability_assessment[
                                    "evidence_quality"
                                ]
                            ),
                        )
                    )

                    corroboration_sources.append({
                        "source": source,
                        "confidence": (
                            reliability_assessment[
                                "confidence"
                            ]
                        ),
                        "supports": item.get(
                            "metadata",
                            {}
                        ).get(
                            "supports",
                            True,
                        ),
                    })

                claim = entries[0]["item"].get(
                    "content",
                    "",
                )

                # -----------------------------------------
                # 5. Corroboration
                # -----------------------------------------

                corroboration = (
                    self.corroboration.assess(
                        claim=claim,
                        sources=corroboration_sources,
                    )
                )

                # -----------------------------------------
                # 6. Conflict analysis
                # -----------------------------------------

                conflict = (
                    self.conflict.analyze(
                        claim=claim,
                        sources=corroboration_sources,
                    )
                )

                # -----------------------------------------
                # 7. Verification using the complete
                #    source group
                # -----------------------------------------

                supporting = (
                    corroboration[
                        "supporting_sources"
                    ]
                )

                contradicting = (
                    corroboration[
                        "contradicting_sources"
                    ]
                )

                source_confidences = [
                    item["confidence"]
                    for item in corroboration_sources
                ]

                verification = (
                    self.verifier.verify(
                        claim=claim,
                        supporting_sources=supporting,
                        contradicting_sources=contradicting,
                        source_confidences=(
                            source_confidences
                        ),
                    )
                )

                # -----------------------------------------
                # 8. Fuse all intelligence signals
                # -----------------------------------------

                fusion = self.fusion.fuse(
                    claim=claim,
                    sources=corroboration_sources,
                    corroboration=corroboration,
                    verification=verification,
                    conflict=conflict,
                )

                # -----------------------------------------
                # 8. Process each source using the group
                #    verification result
                # -----------------------------------------

                for entry in entries:

                    adapter_name = entry["adapter"]
                    item = entry["item"]

                    source = item.get(
                        "source",
                        "unknown",
                    )

                    url = item.get(
                        "url",
                        "",
                    )

                    source_type = item.get(
                        "source_type",
                        "unknown",
                    )

                    # -----------------------------------------
                    # Resolve canonical source identity
                    # -----------------------------------------
                    identity_result = (
                        self.source_identity.identify(
                            source=source,
                            url=url,
                            source_type=source_type,
                        )
                    )

                    source_identity = (
                        identity_result["identity"]
                    )

                    canonical_source = (
                        source_identity["canonical_name"]
                    )

                    identity_key = (
                        source_identity["identity_key"]
                    )

                    reliability_assessment = (
                        self.source_reliability.assess(
                            source=source,
                            source_type=source_type,
                            recency=0.5,
                            evidence_quality=(
                                verification[
                                    "confidence"
                                ]
                            ),
                            corroboration=(
                                corroboration[
                                    "corroboration"
                                ]
                            ),
                        )
                    )

                    source_assessment = (
                        self.source_intelligence.assess(
                            source=source,
                            source_type=source_type,
                            reliability=(
                                reliability_assessment[
                                    "reliability"
                                ]
                            ),
                            recency=(
                                reliability_assessment[
                                    "recency"
                                ]
                            ),
                            corroboration=(
                                corroboration[
                                    "corroboration"
                                ]
                            ),
                            evidence_quality=(
                                verification[
                                    "confidence"
                                ]
                            ),
                        )
                    )

                    # -------------------------------------
                    # Conflict takes precedence.
                    # -------------------------------------

                    verified = (
                        fusion["disposition"]
                        == "accept"
                        and fusion["final_confidence"]
                        >= 0.80
                    )

                    # -------------------------------------
                    # Update historical source reputation
                    # -------------------------------------
                    self.source_reliability.record_outcome(
                        source=identity_key,
                        verified=verified,
                    )

                    # -------------------------------------
                    # Persist intelligence observation
                    # -------------------------------------
                    observation = create_observation(
                        source_identity_key=identity_key,
                        source_name=canonical_source,
                        source_type=source_type,
                        claim=claim,
                        url=url,
                        verification_status=(
                            "verified"
                            if verified
                            else "unverified"
                        ),
                        verification_confidence=(
                            verification[
                                "confidence"
                            ]
                        ),
                        source_reliability=(
                            reliability_assessment[
                                "reliability"
                            ]
                        ),
                        corroboration=(
                            corroboration[
                                "corroboration"
                            ]
                        ),
                        conflict_status=(
                            conflict.get(
                                "status",
                                "unknown",
                            )
                        ),
                        fusion_confidence=(
                            fusion[
                                "final_confidence"
                            ]
                        ),
                    )

                    observation_storage = (
                        self.observation_store.add(
                            observation
                        )
                    )

                    # -------------------------------------
                    # Detect intelligence changes
                    # -------------------------------------
                    change_event = None
                    alert_result = None
                    triage_result = None

                    if observation_storage.get(
                        "stored",
                        False,
                    ):
                        change_event = (
                            self.change_detection.detect_observation_change(
                                observation.to_dict()
                            )
                        )

                        # ---------------------------------
                        # Generate persistent alert
                        # ---------------------------------
                        if change_event:
                            alert_result = (
                                self.alert_engine.process(
                                    change_event
                                )
                            )

                            # ---------------------------------
                            # Triage intelligence alert
                            # ---------------------------------
                            triage_result = (
                                self.alert_triage.triage(
                                    change_event
                                )
                            )

                    evidence = (
                        self.evidence_processor.assess(
                            claim=claim,
                            source=source,
                            url=url,
                            source_type=source_type,
                            source_confidence=(
                                source_assessment[
                                    "confidence"
                                ]
                            ),
                            verification_confidence=(
                                verification[
                                    "confidence"
                                ]
                            ),
                            verified=verified,
                        )
                    )

                    total_evidence += 1

                    storage_result = None

                    if (
                        self.evidence_processor
                        .should_store(evidence)
                    ):

                        storage_result = (
                            self.evidence_store.add(
                                evidence
                            )
                        )

                        if storage_result.get(
                            "stored",
                            False,
                        ):
                            stored_evidence += 1

                        if storage_result.get(
                            "duplicate",
                            False,
                        ):
                            duplicate_evidence += 1

                    processed_sources.setdefault(
                        adapter_name,
                        {
                            "success": True,
                            "results": [],
                        },
                    )

                    processed_sources[
                        adapter_name
                    ]["results"].append({
                        "source": item,
                        "source_identity": {
                            "matched": identity_result[
                                "matched"
                            ],
                            "identity_key": identity_key,
                            "canonical_name": (
                                source_identity[
                                    "canonical_name"
                                ]
                            ),
                            "source_type": (
                                source_identity[
                                    "source_type"
                                ]
                            ),
                            "domain": (
                                source_identity.get(
                                    "domain",
                                    ""
                                )
                            ),
                            "aliases": list(
                                source_identity.get(
                                    "aliases",
                                    []
                                )
                            ),
                            "observations": (
                                source_identity.get(
                                    "observations",
                                    0
                                )
                            ),
                        },
                        "source_assessment": (
                            source_assessment
                        ),
                        "corroboration": (
                            corroboration
                        ),
                        "conflict": conflict,
                        "verification": verification,
                        "fusion": fusion,
                        "evidence": evidence,
                        "storage": storage_result,
                        "observation": observation_storage,
                        "change": change_event,
                        "alert": alert_result,
                        "triage": triage_result,
                    })

            results.append({
                "query": query,
                "research_task": task,
                "sources": processed_sources,
            })

        return {
            "objective": objective,
            "keywords": keywords,
            "tasks": research_tasks,
            "results": results,
            "evidence": {
                "total_processed": total_evidence,
                "stored": stored_evidence,
                "duplicates": duplicate_evidence,
            },
            "status": self.status(),
        }

    def status(self):
        return {
            "knowledge": self.knowledge.status(),
            "evidence": self.evidence_store.status(),
            "source_intelligence": "ready",
            "source_reliability": (
                self.source_reliability.status()
            ),
            "verification": "ready",
            "corroboration": "ready",
            "observation_store": (
                self.observation_store.status()
            ),
            "change_detection": (
                self.change_detection.status()
            ),
            "alerts": (
                self.alert_engine.status()
            ),
            "alert_triage": (
                self.alert_triage.status()
            ),
            "status": "ready",
        }
