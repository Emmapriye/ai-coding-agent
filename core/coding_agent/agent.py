from __future__ import annotations

from typing import Any

from core.coding_agent.inspector import ProjectInspector
from core.llm.ollama_client import OllamaClient


class CodingAgent:
    """
    Read-only coding intelligence.

    Responsibilities:
    - Inspect the project
    - Select relevant files
    - Read verified source
    - Build source bundles
    - Send focused coding tasks to the LLM
    - Return analysis

    This version does NOT modify files.
    """

    def __init__(
        self,
        project_root: str = "~/Projects/ai",
        model: str | None = "gpt-oss:120b-cloud",
    ):
        self.inspector = ProjectInspector(project_root)
        self.llm = OllamaClient(model=model)

    def status(self) -> dict[str, Any]:
        """Return the status of the coding intelligence."""

        llm_status = self.llm.status()
        project = self.inspector.inspect()

        return {
            "agent": "ready",
            "llm": llm_status,
            "project": {
                "root": project["summary"]["project_root"],
                "files": project["summary"]["file_count"],
            },
        }

    def build_context(self) -> str:
        """Build a compact description of the project."""

        result = self.inspector.inspect()
        summary = result["summary"]

        lines = [
            "PROJECT ROOT:",
            summary["project_root"],
            "",
            f"ACTIVE FILE COUNT: {summary['file_count']}",
            "",
            "FILE TYPES:",
        ]

        for extension, count in summary["extensions"].items():
            lines.append(f"- {extension}: {count}")

        lines.extend([
            "",
            "PROJECT TREE:",
        ])

        lines.extend(summary["tree"])

        return "\n".join(lines)

    def find_relevant_files(
        self,
        keywords: list[str],
        max_files: int = 20,
    ) -> list[str]:
        """
        Find verified project files whose paths match keywords.

        Deterministic and read-only.
        """

        files = self.inspector.files()

        normalized = [
            keyword.lower().strip()
            for keyword in keywords
            if keyword and keyword.strip()
        ]

        if not normalized:
            return []

        scored = []

        for file_path in files:
            path_lower = file_path.lower()

            score = sum(
                1
                for keyword in normalized
                if keyword in path_lower
            )

            if score:
                scored.append((score, file_path))

        scored.sort(
            key=lambda item: (
                -item[0],
                item[1],
            )
        )

        return [
            file_path
            for _, file_path in scored[:max_files]
        ]

    def find_local_dependencies(
        self,
        file_paths: list[str],
        max_files: int = 20,
    ) -> list[str]:
        """
        Resolve local Python imports from verified project files.

        Only files that exist inside the project inventory are returned.
        This method is deterministic, read-only, and does not execute
        imported modules.
        """

        import ast
        from pathlib import Path

        discovered = set()

        project_root = Path(
            self.inspector.project_root
        ).resolve()

        for file_path in file_paths:
            try:
                source = self.inspector.read_file(file_path)
                tree = ast.parse(source, filename=file_path)
            except Exception:
                continue

            current = Path(file_path)

            for node in ast.walk(tree):
                module = None

                if isinstance(node, ast.ImportFrom):
                    if node.level:
                        continue

                    module = node.module

                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        module_name = alias.name

                        candidate = (
                            project_root
                            / Path(
                                module_name.replace(".", "/")
                                + ".py"
                            )
                        )

                        if candidate.exists():
                            discovered.add(
                                str(
                                    candidate.relative_to(
                                        project_root
                                    )
                                )
                            )

                        package_init = (
                            project_root
                            / Path(
                                module_name.replace(".", "/")
                            )
                            / "__init__.py"
                        )

                        if package_init.exists():
                            discovered.add(
                                str(
                                    package_init.relative_to(
                                        project_root
                                    )
                                )
                            )

                    continue

                if not module:
                    continue

                candidate = (
                    project_root
                    / Path(
                        module.replace(".", "/")
                        + ".py"
                    )
                )

                if candidate.exists():
                    discovered.add(
                        str(
                            candidate.relative_to(
                                project_root
                            )
                        )
                    )

                package_init = (
                    project_root
                    / Path(
                        module.replace(".", "/")
                    )
                    / "__init__.py"
                )

                if package_init.exists():
                    discovered.add(
                        str(
                            package_init.relative_to(
                                project_root
                            )
                        )
                    )

        return sorted(discovered)[:max_files]

    def inspect_files(
        self,
        file_paths: list[str],
    ) -> dict[str, Any]:
        """
        Read verified source files.

        No files are modified.
        """

        results = []
        successful = []

        for file_path in file_paths:
            try:
                content = self.inspector.read_file(file_path)

                results.append({
                    "path": file_path,
                    "success": True,
                    "content": content,
                })

                successful.append(file_path)

            except Exception as error:
                results.append({
                    "path": file_path,
                    "success": False,
                    "error": str(error),
                })

        return {
            "success": True,
            "files": results,
            "successful_files": successful,
        }

    def build_source_bundle(
        self,
        file_paths: list[str],
        max_files: int = 20,
    ) -> dict[str, Any]:
        """
        Build a verified source bundle for LLM analysis.

        No files are modified.
        """

        selected = sorted(
            set(file_paths)
        )[:max_files]

        inspection = self.inspect_files(selected)

        successful = [
            item
            for item in inspection["files"]
            if item["success"]
        ]

        failed = [
            item
            for item in inspection["files"]
            if not item["success"]
        ]

        sections = []

        for item in successful:
            sections.append(
                "\n".join([
                    "=" * 70,
                    f"VERIFIED SOURCE: {item['path']}",
                    "=" * 70,
                    item["content"],
                ])
            )

        source = "\n\n".join(sections)

        return {
            "success": bool(successful),
            "source": source,
            "successful_files": [
                item["path"]
                for item in successful
            ],
            "failed_files": failed,
            "file_count": len(successful),
        }

    def analyze(self, task: str) -> dict[str, Any]:
        """
        Analyze the project using inventory context.

        No files are modified.
        """

        if not task or not task.strip():
            return {
                "success": False,
                "content": "",
                "model": None,
                "error": "Task cannot be empty.",
            }

        context = self.build_context()

        prompt = f"""
You are the coding intelligence for this project.

You are currently in READ-ONLY ANALYSIS MODE.

You must NOT claim that you modified, created, deleted,
or executed any files.

PROJECT CONTEXT
===============

{context}

CODING TASK
===========

{task}

INSTRUCTIONS
============

1. Understand the requested task.
2. Identify relevant files from the supplied project inventory.
3. Explain the architecture using only verified information.
4. Clearly distinguish facts from assumptions.
5. Identify dependencies where visible.
6. Identify risks or possible breaking changes.
7. Give a concrete implementation plan.
8. Do not modify files.
9. Do not invent files that are not in the supplied inventory.

Return your answer with these sections:

ANALYSIS
RELEVANT FILES
ARCHITECTURE
RISKS
IMPLEMENTATION PLAN
NEXT ACTION
""".strip()

        result = self.llm.chat(prompt)

        if not result.get("success"):
            return {
                "success": False,
                "content": "",
                "model": result.get("model"),
                "error": result.get(
                    "error",
                    "Unknown LLM error.",
                ),
            }

        return {
            "success": True,
            "content": result.get("content", ""),
            "model": result.get("model"),
            "thinking": result.get("thinking", ""),
        }

    def analyze_codebase(
        self,
        task: str,
        keywords: list[str],
        max_files: int = 8,
        max_chars: int = 30000,
    ) -> dict[str, Any]:
        """
        Analyze actual source code selected from the project.

        This method is strictly read-only.
        """

        if not task or not task.strip():
            return {
                "success": False,
                "error": "Task cannot be empty.",
            }

        selected = self.find_relevant_files(
            keywords=keywords,
            max_files=max_files,
        )

        if not selected:
            return {
                "success": False,
                "error": "No relevant files found.",
                "selected_files": [],
            }

        bundle = self.build_source_bundle(
            selected,
            max_files=max_files,
        )

        if not bundle["success"]:
            return {
                "success": False,
                "error": "Unable to build source bundle.",
                "selected_files": selected,
                "failed_files": bundle.get(
                    "failed_files",
                    [],
                ),
            }

        source = bundle["source"]

        if len(source) > max_chars:
            source = source[:max_chars]
            source += (
                "\n\n[ SOURCE TRUNCATED FOR ANALYSIS ]"
            )

        prompt = f"""
You are the read-only coding intelligence for this project.

You must analyze the ACTUAL SOURCE CODE provided below.

Do not invent files, functions, classes, dependencies,
or behavior that cannot be supported by the supplied source.

Do not claim to have modified or executed anything.

TASK
====
{task}

VERIFIED SOURCE FILES
=====================
{", ".join(bundle["successful_files"])}

SOURCE
======
{source}

Return exactly these sections:

ANALYSIS
--------
Explain what the current implementation actually does.

RELEVANT FILES
--------------
List the files that matter most and explain why.

DATA FLOW
---------
Explain how data moves between the relevant components.

DEPENDENCIES
------------
Identify imports and component relationships visible in the source.

RISKS
-----
Identify concrete risks supported by the source.

IMPLEMENTATION PLAN
-------------------
Give a read-only implementation plan. Do not modify files.
""".strip()

        result = self.llm.chat(prompt)

        if not result.get("success"):
            return {
                "success": False,
                "content": "",
                "model": result.get("model"),
                "error": result.get(
                    "error",
                    "Unknown LLM error.",
                ),
                "selected_files": bundle[
                    "successful_files"
                ],
                "source_chars": len(source),
            }

        return {
            "success": True,
            "content": result.get("content", ""),
            "model": result.get("model"),
            "thinking": result.get("thinking", ""),
            "selected_files": bundle[
                "successful_files"
            ],
            "failed_files": bundle[
                "failed_files"
            ],
            "source_chars": len(source),
        }
