import re
from urllib.parse import urlparse


class SourceIdentityResolver:

    def __init__(self):
        self.aliases = {}
        self.identities = {}

    @staticmethod
    def normalize_name(name):
        name = str(name or "").strip().lower()

        name = re.sub(
            r"\s+",
            " ",
            name,
        )

        name = re.sub(
            r"[^a-z0-9 ._-]",
            "",
            name,
        )

        return name.strip()

    @staticmethod
    def normalize_domain(url):
        if not url:
            return ""

        try:
            parsed = urlparse(
                str(url).strip()
            )

            domain = (
                parsed.netloc
                or parsed.path
            ).lower()

            domain = domain.split("@")[-1]
            domain = domain.split(":")[0]

            if domain.startswith("www."):
                domain = domain[4:]

            return domain

        except Exception:
            return ""

    def _identity_key(
        self,
        source,
        url="",
    ):
        domain = self.normalize_domain(url)

        if domain:
            return f"domain:{domain}"

        name = self.normalize_name(
            source
        )

        if name:
            return f"name:{name}"

        return "unknown"

    def register(
        self,
        source,
        url="",
        source_type="unknown",
    ):
        source = str(
            source or "unknown"
        ).strip()

        key = self._identity_key(
            source,
            url,
        )

        normalized_name = (
            self.normalize_name(source)
        )

        domain = self.normalize_domain(
            url
        )

        if key not in self.identities:
            self.identities[key] = {
                "identity_key": key,
                "canonical_name": source,
                "source_type": source_type,
                "domain": domain,
                "aliases": [],
                "urls": [],
                "observations": 0,
            }

        identity = self.identities[key]

        if normalized_name:
            aliases = identity["aliases"]

            if normalized_name not in aliases:
                aliases.append(
                    normalized_name
                )

        if url:
            urls = identity["urls"]

            if url not in urls:
                urls.append(url)

        identity["observations"] += 1

        self.aliases[normalized_name] = key

        return dict(identity)

    def resolve(
        self,
        source,
        url="",
    ):
        normalized_name = (
            self.normalize_name(source)
        )

        domain = self.normalize_domain(
            url
        )

        # Domain is stronger than display name.
        if domain:
            domain_key = (
                f"domain:{domain}"
            )

            if domain_key in self.identities:
                return dict(
                    self.identities[
                        domain_key
                    ]
                )

        if normalized_name:
            key = self.aliases.get(
                normalized_name
            )

            if key and key in self.identities:
                return dict(
                    self.identities[key]
                )

        return None

    def identify(
        self,
        source,
        url="",
        source_type="unknown",
    ):
        existing = self.resolve(
            source,
            url,
        )

        if existing:
            identity = self.identities[
                existing["identity_key"]
            ]

            normalized_name = (
                self.normalize_name(source)
            )

            if normalized_name:
                if normalized_name not in identity["aliases"]:
                    identity["aliases"].append(
                        normalized_name
                    )

                self.aliases[
                    normalized_name
                ] = identity["identity_key"]

            if url:
                if url not in identity["urls"]:
                    identity["urls"].append(url)

            identity["observations"] += 1

            return {
                "matched": True,
                "identity": dict(identity),
            }

        identity = self.register(
            source=source,
            url=url,
            source_type=source_type,
        )

        return {
            "matched": False,
            "identity": identity,
        }

    def status(self):
        return {
            "status": "ready",
            "identities": len(
                self.identities
            ),
            "aliases": len(
                self.aliases
            ),
        }
