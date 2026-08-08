import json
from pathlib import Path
from datetime import datetime, timezone


class SourceReputationStore:

    def __init__(
        self,
        path="memory/source_reputation.json",
    ):
        self.path = Path(path)

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.data = self._load()

    def _load(self):
        if not self.path.exists():
            return {}

        try:
            with self.path.open(
                "r",
                encoding="utf-8",
            ) as f:
                data = json.load(f)

            if isinstance(data, dict):
                return data

        except (
            json.JSONDecodeError,
            OSError,
        ):
            pass

        return {}

    def save(self):
        temp_path = self.path.with_suffix(
            ".tmp"
        )

        with temp_path.open(
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(
                self.data,
                f,
                indent=2,
                sort_keys=True,
            )

        temp_path.replace(
            self.path
        )

    def record_outcome(
        self,
        source,
        verified,
    ):
        source = str(
            source or "unknown"
        ).strip()

        if source not in self.data:
            self.data[source] = {
                "verified": 0,
                "unverified": 0,
                "total": 0,
                "first_seen": (
                    datetime.now(
                        timezone.utc
                    ).isoformat()
                ),
                "last_seen": (
                    datetime.now(
                        timezone.utc
                    ).isoformat()
                ),
            }

        record = self.data[source]

        if verified:
            record["verified"] += 1
        else:
            record["unverified"] += 1

        record["total"] += 1

        record["last_seen"] = (
            datetime.now(
                timezone.utc
            ).isoformat()
        )

        self.save()

        return record

    def get(self, source):
        source = str(
            source or "unknown"
        ).strip()

        return self.data.get(
            source,
            {
                "verified": 0,
                "unverified": 0,
                "total": 0,
            },
        )

    def all(self):
        return dict(self.data)

    def status(self):
        return {
            "status": "ready",
            "tracked_sources": len(
                self.data
            ),
            "path": str(self.path),
        }
