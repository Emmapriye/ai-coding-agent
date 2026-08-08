from __future__ import annotations

from pathlib import Path
from typing import Any


class ProjectInspector:
    """
    Read-only project inspector.

    Gives the coding intelligence a safe view of the project
    without allowing it to modify files.
    """

    DEFAULT_IGNORED = {
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        "node_modules",
    }

    IGNORED_SUFFIXES = {
        ".backup",
        ".current_broken",
    }

    def __init__(
        self,
        project_root: str = ".",
        ignored: set[str] | None = None,
    ):
        self.root = Path(project_root).expanduser().resolve()
        self.ignored = ignored or self.DEFAULT_IGNORED

    def _safe_relative(self, path: Path) -> str:
        return str(path.relative_to(self.root))

    def _is_ignored(self, path: Path) -> bool:
        """Return True when a file or directory should be hidden."""
        if path.name in self.ignored:
            return True

        if ".backup" in path.name:
            return True

        if ".before_" in path.name:
            return True

        if any(
            path.name.endswith(suffix)
            for suffix in self.IGNORED_SUFFIXES
        ):
            return True

        return any(
            part in self.ignored
            for part in path.parts
        )

    def tree(self, max_depth: int = 4) -> list[str]:
        """Return a safe, bounded project tree."""

        results = []

        def walk(directory: Path, depth: int):
            if depth > max_depth:
                return

            try:
                entries = sorted(
                    directory.iterdir(),
                    key=lambda p: (not p.is_dir(), p.name.lower()),
                )
            except (PermissionError, OSError):
                return

            for entry in entries:
                if self._is_ignored(entry):
                    continue

                relative = self._safe_relative(entry)

                if entry.is_dir():
                    results.append(f"[DIR]  {relative}/")
                    walk(entry, depth + 1)
                else:
                    results.append(f"[FILE] {relative}")

        walk(self.root, 0)

        return results

    def files(self) -> list[str]:
        """Return project files excluding ignored directories."""

        results = []

        for path in self.root.rglob("*"):
            if not path.is_file():
                continue

            if self._is_ignored(path):
                continue

            results.append(self._safe_relative(path))

        return sorted(results)

    def read_file(
        self,
        relative_path: str,
        max_bytes: int = 100_000,
    ) -> str:
        """
        Read one project file.

        Access is restricted to the project root.
        """

        target = (self.root / relative_path).resolve()

        try:
            target.relative_to(self.root)
        except ValueError:
            raise ValueError(
                "Access denied: file is outside the project."
            )

        if not target.is_file():
            raise FileNotFoundError(relative_path)

        if target.stat().st_size > max_bytes:
            raise ValueError(
                f"File is too large to inspect "
                f"(limit={max_bytes} bytes)."
            )

        return target.read_text(
            encoding="utf-8",
            errors="replace",
        )

    def summary(self) -> dict[str, Any]:
        """Return a compact project overview."""

        project_files = self.files()

        extensions: dict[str, int] = {}

        for filename in project_files:
            suffix = Path(filename).suffix.lower()

            if not suffix:
                suffix = "[no extension]"

            extensions[suffix] = (
                extensions.get(suffix, 0) + 1
            )

        return {
            "project_root": str(self.root),
            "file_count": len(project_files),
            "extensions": dict(
                sorted(
                    extensions.items(),
                    key=lambda item: item[0],
                )
            ),
            "tree": self.tree(),
        }

    def inspect(self) -> dict[str, Any]:
        """Complete read-only inspection."""

        return {
            "status": "inspected",
            "summary": self.summary(),
        }
