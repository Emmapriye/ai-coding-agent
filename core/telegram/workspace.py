from __future__ import annotations

import json
import shutil
import uuid
import zipfile
from pathlib import Path


class ProjectWorkspace:
    """
    Manage isolated project workspaces for Telegram uploads.

    This component is intentionally read-only with respect to the
    uploaded project contents after extraction. It does not execute
    uploaded files.
    """

    DEFAULT_ROOT = (
        Path("~/Projects/ai/memory/telegram_projects")
        .expanduser()
        .resolve()
    )

    MAX_ARCHIVE_BYTES = 50 * 1024 * 1024
    MAX_EXTRACTED_BYTES = 200 * 1024 * 1024
    MAX_FILES = 5000

    def __init__(
        self,
        root: str | Path | None = None,
    ):
        self.root = (
            Path(root).expanduser().resolve()
            if root
            else self.DEFAULT_ROOT
        )

        self.root.mkdir(
            parents=True,
            exist_ok=True,
        )

    def _safe_workspace(self, workspace_id: str) -> Path:
        path = (
            self.root / workspace_id
        ).resolve()

        try:
            path.relative_to(self.root)
        except ValueError as exc:
            raise ValueError(
                "Invalid workspace path"
            ) from exc

        return path

    def create(self) -> dict:
        workspace_id = uuid.uuid4().hex

        workspace = self._safe_workspace(
            workspace_id
        )

        source = workspace / "source"
        source.mkdir(
            parents=True,
            exist_ok=False,
        )

        return {
            "id": workspace_id,
            "path": str(workspace),
            "source": str(source),
        }

    def validate_archive(
        self,
        archive: str | Path,
    ) -> dict:
        archive = Path(archive).expanduser().resolve()

        if not archive.is_file():
            raise ValueError(
                "Archive does not exist"
            )

        size = archive.stat().st_size

        if size > self.MAX_ARCHIVE_BYTES:
            raise ValueError(
                "Archive exceeds the 50 MB limit"
            )

        if not zipfile.is_zipfile(archive):
            raise ValueError(
                "Only ZIP project archives are supported"
            )

        with zipfile.ZipFile(archive) as zf:
            members = zf.infolist()

            if len(members) > self.MAX_FILES:
                raise ValueError(
                    "Archive contains too many files"
                )

            extracted_size = 0

            for member in members:
                name = member.filename

                if not name:
                    continue

                candidate = (
                    Path("/safe-root")
                    / name
                ).resolve()

                try:
                    candidate.relative_to(
                        Path("/safe-root")
                    )
                except ValueError as exc:
                    raise ValueError(
                        "Archive contains an unsafe path"
                    ) from exc

                extracted_size += member.file_size

                if (
                    extracted_size
                    > self.MAX_EXTRACTED_BYTES
                ):
                    raise ValueError(
                        "Extracted project exceeds "
                        "the 200 MB limit"
                    )

        return {
            "archive": str(archive),
            "archive_bytes": size,
            "files": len(members),
            "extracted_bytes": extracted_size,
        }

    def extract(
        self,
        archive: str | Path,
    ) -> dict:
        archive = (
            Path(archive)
            .expanduser()
            .resolve()
        )

        validation = self.validate_archive(
            archive
        )

        workspace = self.create()

        source = Path(
            workspace["source"]
        ).resolve()

        with zipfile.ZipFile(archive) as zf:
            for member in zf.infolist():
                if member.is_dir():
                    continue

                target = (
                    source / member.filename
                ).resolve()

                try:
                    target.relative_to(source)
                except ValueError as exc:
                    shutil.rmtree(
                        workspace["path"],
                        ignore_errors=True,
                    )
                    raise ValueError(
                        "Archive contains an unsafe path"
                    ) from exc

            zf.extractall(source)

        manifest = {
            "workspace_id": workspace["id"],
            "archive": archive.name,
            "archive_bytes": validation[
                "archive_bytes"
            ],
            "file_count": validation[
                "files"
            ],
            "extracted_bytes": validation[
                "extracted_bytes"
            ],
        }

        manifest_path = (
            Path(workspace["path"])
            / "manifest.json"
        )

        manifest_path.write_text(
            json.dumps(
                manifest,
                indent=2,
            ),
            encoding="utf-8",
        )

        return {
            **workspace,
            "manifest": manifest,
        }

    def inventory(
        self,
        workspace_id: str,
        max_files: int = 1000,
    ) -> list[str]:
        workspace = self._safe_workspace(
            workspace_id
        )

        source = (
            workspace / "source"
        ).resolve()

        if not source.is_dir():
            raise ValueError(
                "Workspace source does not exist"
            )

        files = []

        for path in source.rglob("*"):
            if not path.is_file():
                continue

            try:
                relative = path.relative_to(
                    source
                )
            except ValueError:
                continue

            files.append(
                str(relative)
            )

            if len(files) >= max_files:
                break

        return sorted(files)
