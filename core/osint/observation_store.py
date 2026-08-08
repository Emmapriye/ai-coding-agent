import json
from pathlib import Path


class ObservationStore:

    def __init__(
        self,
        path="memory/observations.json",
    ):
        self.path = Path(path)

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.data = self._load()

    def _load(self):
        if not self.path.exists():
            return []

        try:
            with self.path.open(
                "r",
                encoding="utf-8",
            ) as f:
                data = json.load(f)

            if isinstance(data, list):
                return data

        except (
            json.JSONDecodeError,
            OSError,
        ):
            pass

        return []

    def save(self):
        temp = self.path.with_suffix(
            ".tmp"
        )

        with temp.open(
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(
                self.data,
                f,
                indent=2,
                sort_keys=True,
            )

        temp.replace(
            self.path
        )

    def add(self, observation):
        if hasattr(
            observation,
            "to_dict",
        ):
            observation = observation.to_dict()

        identity_key = str(
            observation.get(
                "source_identity_key",
                "",
            )
        ).strip()

        content_hash = str(
            observation.get(
                "content_hash",
                "",
            )
        ).strip()

        # -----------------------------------------
        # Detect duplicate observations
        # -----------------------------------------
        for existing in self.data:

            same_identity = (
                existing.get(
                    "source_identity_key",
                    "",
                )
                == identity_key
            )

            same_content = (
                existing.get(
                    "content_hash",
                    "",
                )
                == content_hash
            )

            if (
                identity_key
                and content_hash
                and same_identity
                and same_content
            ):
                return {
                    "stored": False,
                    "duplicate": True,
                    "observation": existing,
                }

        # -----------------------------------------
        # Store new observation
        # -----------------------------------------
        self.data.append(observation)
        self.save()

        return {
            "stored": True,
            "duplicate": False,
            "observation": observation,
        }

    def get(self, observation_id):
        for observation in self.data:
            if (
                observation.get(
                    "observation_id"
                )
                == observation_id
            ):
                return observation

        return None

    def all(self):
        return list(self.data)

    def count(self):
        return len(self.data)

    def status(self):
        return {
            "status": "ready",
            "observations": len(
                self.data
            ),
            "path": str(self.path),
        }
