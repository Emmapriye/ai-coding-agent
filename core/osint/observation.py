from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import uuid


@dataclass
class Observation:
    observation_id: str
    source_identity_key: str
    source_name: str
    source_type: str
    claim: str
    url: str
    observed_at: str
    collected_at: str
    content_hash: str
    verification_status: str
    verification_confidence: float
    source_reliability: float
    corroboration: float
    conflict_status: str
    fusion_confidence: float

    def to_dict(self):
        return asdict(self)


def create_observation(
    source_identity_key,
    source_name,
    source_type,
    claim,
    url="",
    verification_status="unknown",
    verification_confidence=0.0,
    source_reliability=0.0,
    corroboration=0.0,
    conflict_status="unknown",
    fusion_confidence=0.0,
):
    now = datetime.now(
        timezone.utc
    ).isoformat()

    content_hash = hashlib.sha256(
        str(claim).strip().lower().encode(
            "utf-8"
        )
    ).hexdigest()

    return Observation(
        observation_id=str(
            uuid.uuid4()
        ),
        source_identity_key=(
            source_identity_key
        ),
        source_name=source_name,
        source_type=source_type,
        claim=claim,
        url=url,
        observed_at=now,
        collected_at=now,
        content_hash=content_hash,
        verification_status=(
            verification_status
        ),
        verification_confidence=float(
            verification_confidence
        ),
        source_reliability=float(
            source_reliability
        ),
        corroboration=float(
            corroboration
        ),
        conflict_status=conflict_status,
        fusion_confidence=float(
            fusion_confidence
        ),
    )
