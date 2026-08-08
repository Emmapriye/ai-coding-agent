from core.osint.sources.retriever import PublicSourceRetriever


class SourceAdapterManager:

    def __init__(self, retriever=None):
        self.retriever = (
            retriever
            or PublicSourceRetriever()
        )

        self.adapters = {}

    def register(
        self,
        name,
        adapter,
    ):
        """
        Register a source adapter.

        An adapter is responsible for obtaining
        information from a permitted public source.
        """

        if not name:
            raise ValueError(
                "Adapter name is required."
            )

        if not callable(adapter):
            raise TypeError(
                "Adapter must be callable."
            )

        self.adapters[name] = adapter

        return {
            "registered": True,
            "name": name,
            "total_adapters": len(
                self.adapters
            ),
        }

    def unregister(self, name):

        removed = (
            self.adapters.pop(
                name,
                None,
            )
            is not None
        )

        return {
            "removed": removed,
            "name": name,
            "total_adapters": len(
                self.adapters
            ),
        }

    def list_adapters(self):

        return sorted(
            self.adapters.keys()
        )

    def collect(
        self,
        adapter_name,
        query,
    ):
        """
        Execute a registered adapter.

        The adapter should return a list of
        normalized public-source records.
        """

        if adapter_name not in self.adapters:
            raise ValueError(
                f"Unknown adapter: "
                f"{adapter_name}"
            )

        adapter = self.adapters[
            adapter_name
        ]

        results = adapter(query)

        if results is None:
            results = []

        if not isinstance(
            results,
            list,
        ):
            raise TypeError(
                "Adapter must return a list."
            )

        normalized = []

        for item in results:

            if not isinstance(
                item,
                dict,
            ):
                continue

            required = {
                "title",
                "content",
                "source",
                "url",
            }

            if not required.issubset(
                item.keys()
            ):
                continue

            result = self.retriever.add_result(
                title=item["title"],
                content=item["content"],
                source=item["source"],
                url=item["url"],
                source_type=item.get(
                    "source_type",
                    "public_web",
                ),
                metadata=item.get(
                    "metadata",
                    {},
                ),
            )

            normalized.append(result)

        return normalized

    def collect_all(
        self,
        query,
    ):
        """
        Run every registered adapter.

        Errors from one adapter are isolated so
        another adapter can still run.
        """

        output = {}

        for name in self.list_adapters():

            try:
                output[name] = {
                    "success": True,
                    "results": self.collect(
                        name,
                        query,
                    ),
                }

            except Exception as exc:

                output[name] = {
                    "success": False,
                    "results": [],
                    "error": str(exc),
                }

        return output

    def status(self):

        return {
            "adapters": self.list_adapters(),
            "adapter_count": len(
                self.adapters
            ),
            "retrieved_results": (
                self.retriever.count()
            ),
            "status": "ready",
        }
