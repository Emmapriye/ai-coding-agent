from pathlib import Path
import zipfile

import pytest

from core.telegram.workspace import ProjectWorkspace


def test_create_workspace(tmp_path):
    manager = ProjectWorkspace(tmp_path)

    result = manager.create()

    assert result["id"]
    assert Path(result["source"]).is_dir()


def test_extract_project(tmp_path):
    archive = tmp_path / "project.zip"

    with zipfile.ZipFile(
        archive,
        "w",
        compression=zipfile.ZIP_DEFLATED,
    ) as zf:
        zf.writestr(
            "app/main.py",
            "print('hello')",
        )
        zf.writestr(
            "README.md",
            "# Test",
        )

    manager = ProjectWorkspace(
        tmp_path / "workspaces"
    )

    result = manager.extract(
        archive
    )

    assert result["manifest"][
        "file_count"
    ] == 2

    files = manager.inventory(
        result["id"]
    )

    assert "app/main.py" in files
    assert "README.md" in files


def test_reject_path_traversal(tmp_path):
    archive = tmp_path / "evil.zip"

    with zipfile.ZipFile(
        archive,
        "w",
    ) as zf:
        zf.writestr(
            "../../outside.txt",
            "danger",
        )

    manager = ProjectWorkspace(
        tmp_path / "workspaces"
    )

    with pytest.raises(ValueError):
        manager.extract(archive)


def test_reject_non_zip(tmp_path):
    archive = tmp_path / "project.txt"
    archive.write_text(
        "not a zip",
        encoding="utf-8",
    )

    manager = ProjectWorkspace(
        tmp_path / "workspaces"
    )

    with pytest.raises(ValueError):
        manager.extract(archive)
