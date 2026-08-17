from __future__ import annotations

import asyncio
import os
import shutil
import tempfile
import zipfile
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from core.coding_agent.agent import CodingAgent


TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")


PROJECT_ROOT = Path(
    os.path.expanduser("~/Projects/ai")
).resolve()

UPLOAD_ROOT = PROJECT_ROOT / "telegram_projects"

MAX_UPLOAD_MB = 50
MAX_FILES = 5000
MAX_UNCOMPRESSED_MB = 200


agent = CodingAgent(
    project_root=str(PROJECT_ROOT),
    model="gpt-oss:120b-cloud",
)


def safe_project_name(name: str) -> str:
    """
    Convert a Telegram filename into a safe local directory name.
    """

    name = Path(name).name

    cleaned = "".join(
        character
        if character.isalnum() or character in "._-"
        else "_"
        for character in name
    )

    return cleaned[:80] or "uploaded_project"


def safe_extract_zip(
    archive: Path,
    destination: Path,
) -> tuple[int, int]:
    """
    Extract a ZIP without allowing path traversal.

    Returns:
        (file_count, total_uncompressed_bytes)
    """

    destination = destination.resolve()

    file_count = 0
    total_size = 0

    with zipfile.ZipFile(archive) as zf:

        for info in zf.infolist():

            if info.is_dir():
                continue

            file_count += 1

            if file_count > MAX_FILES:
                raise ValueError(
                    f"ZIP contains more than {MAX_FILES} files."
                )

            total_size += info.file_size

            if (
                total_size
                > MAX_UNCOMPRESSED_MB * 1024 * 1024
            ):
                raise ValueError(
                    "ZIP expands beyond the allowed size."
                )

            member = Path(info.filename)

            if member.is_absolute():
                raise ValueError(
                    "ZIP contains an absolute path."
                )

            target = (
                destination / member
            ).resolve()

            try:
                target.relative_to(destination)
            except ValueError:
                raise ValueError(
                    "ZIP contains an unsafe path."
                )

        for info in zf.infolist():

            if info.is_dir():
                continue

            target = (
                destination
                / Path(info.filename)
            ).resolve()

            target.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            with zf.open(info) as source:
                with target.open("wb") as output:
                    shutil.copyfileobj(
                        source,
                        output,
                    )

    return file_count, total_size


def project_summary(root: Path) -> dict:
    """
    Read-only project inventory.
    """

    files = []

    for path in root.rglob("*"):

        if not path.is_file():
            continue

        try:
            relative = path.relative_to(root)
        except ValueError:
            continue

        files.append(str(relative))

        if len(files) >= MAX_FILES:
            break

    return {
        "root": str(root),
        "files": len(files),
        "sample": sorted(files)[:50],
    }


async def send_long_message(
    update: Update,
    text: str,
):
    """
    Telegram has message-size limits.
    """

    if not text:
        text = "No response."

    for index in range(
        0,
        len(text),
        3800,
    ):
        await update.message.reply_text(
            text[index:index + 3800]
        )


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    await update.message.reply_text(
        "🧠 AI Coding Agent is online.\n\n"

        "Commands:\n"
        "/status - agent status\n"
        "/ask <question> - ask about the current project\n"
        "/analyze <task> - analyze the current project\n"
        "/project - upload a project ZIP\n"
        "/project_status - show uploaded project\n\n"

        "You can also send me a ZIP directly.\n\n"

        "🔒 Uploaded projects are analyzed read-only. "
        "Project code is not executed."
    )


async def status(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    result = await asyncio.to_thread(
        agent.status
    )

    await update.message.reply_text(
        str(result)
    )


async def project_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    await update.message.reply_text(
        "📦 Send me your project as a ZIP file.\n\n"
        f"Maximum upload: {MAX_UPLOAD_MB} MB\n"
        f"Maximum files: {MAX_FILES}\n"
        f"Maximum extracted size: "
        f"{MAX_UNCOMPRESSED_MB} MB\n\n"
        "The project will be indexed and analyzed "
        "without executing its code."
    )


async def project_status(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    summary = project_summary(
        PROJECT_ROOT
        / "telegram_projects"
    ) if (
        PROJECT_ROOT / "telegram_projects"
    ).exists() else {
        "files": 0,
        "sample": [],
    }

    await update.message.reply_text(
        "📁 Telegram project storage\n\n"
        f"Files indexed: {summary['files']}\n\n"
        + "\n".join(
            summary["sample"][:20]
        )
    )


async def receive_document(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    document = update.message.document

    if document is None:
        return

    filename = (
        document.file_name
        or "uploaded_project"
    )

    if not filename.lower().endswith(".zip"):
        await update.message.reply_text(
            "❌ For project uploads, send a .zip file."
        )
        return

    file_size = document.file_size or 0

    if file_size > MAX_UPLOAD_MB * 1024 * 1024:
        await update.message.reply_text(
            f"❌ File is too large.\n"
            f"Maximum: {MAX_UPLOAD_MB} MB."
        )
        return

    UPLOAD_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    project_name = safe_project_name(
        Path(filename).stem
    )

    project_dir = (
        UPLOAD_ROOT / project_name
    )

    if project_dir.exists():
        shutil.rmtree(project_dir)

    project_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    archive_path = (
        UPLOAD_ROOT
        / f"{project_name}.zip"
    )

    await update.message.reply_text(
        "📥 Project received.\n"
        "Downloading and inspecting safely..."
    )

    try:

        telegram_file = await context.bot.get_file(
            document.file_id
        )

        await telegram_file.download_to_drive(
            custom_path=str(archive_path)
        )

        file_count, total_size = (
            safe_extract_zip(
                archive_path,
                project_dir,
            )
        )

        archive_path.unlink(
            missing_ok=True
        )

        summary = project_summary(
            project_dir
        )

        context.user_data[
            "project_root"
        ] = str(project_dir)

        context.user_data[
            "project_name"
        ] = project_name

        context.user_data[
            "project_files"
        ] = summary["files"]

        await update.message.reply_text(
            "✅ PROJECT LOADED\n\n"
            f"Name: {project_name}\n"
            f"Files: {file_count}\n"
            f"Extracted: "
            f"{round(total_size / 1024 / 1024, 2)} MB\n\n"
            "🔒 Code was NOT executed.\n\n"
            "Now send:\n"
            "/analyze <your task>"
        )

    except Exception as error:

        archive_path.unlink(
            missing_ok=True
        )

        if project_dir.exists():
            shutil.rmtree(
                project_dir,
                ignore_errors=True,
            )

        await update.message.reply_text(
            "❌ Project upload failed:\n\n"
            + str(error)
        )


async def ask(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    if not context.args:

        await update.message.reply_text(
            "Usage:\n"
            "/ask <question>"
        )

        return

    question = " ".join(
        context.args
    )

    await update.message.reply_text(
        "🧠 Thinking with Ollama Cloud..."
    )

    project_root = context.user_data.get(
        "project_root"
    )

    if project_root:
        local_agent = CodingAgent(
            project_root=project_root,
            model="gpt-oss:120b-cloud",
        )
    else:
        local_agent = agent

    result = await asyncio.to_thread(
        local_agent.analyze,
        question,
    )

    if not result.get("success"):

        await update.message.reply_text(
            "❌ AI request failed:\n\n"
            + str(result.get("error"))
        )

        return

    await send_long_message(
        update,
        result.get(
            "content",
            "No response.",
        ),
    )


async def analyze(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    if not context.args:

        await update.message.reply_text(
            "Usage:\n"
            "/analyze <task>"
        )

        return

    task = " ".join(
        context.args
    )

    await update.message.reply_text(
        "🔎 Analyzing project..."
    )

    project_root = context.user_data.get(
        "project_root"
    )

    if project_root:

        local_agent = CodingAgent(
            project_root=project_root,
            model="gpt-oss:120b-cloud",
        )

    else:

        local_agent = agent

    result = await asyncio.to_thread(
        local_agent.analyze,
        task,
    )

    if not result.get("success"):

        await update.message.reply_text(
            "❌ Analysis failed:\n\n"
            + str(result.get("error"))
        )

        return

    await send_long_message(
        update,
        result.get(
            "content",
            "No analysis returned.",
        ),
    )


def main():

    application = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler(
            "start",
            start,
        )
    )

    application.add_handler(
        CommandHandler(
            "status",
            status,
        )
    )

    application.add_handler(
        CommandHandler(
            "project",
            project_command,
        )
    )

    application.add_handler(
        CommandHandler(
            "project_status",
            project_status,
        )
    )

    application.add_handler(
        CommandHandler(
            "ask",
            ask,
        )
    )

    application.add_handler(
        CommandHandler(
            "analyze",
            analyze,
        )
    )

    application.add_handler(
        MessageHandler(
            filters.Document.ALL,
            receive_document,
        )
    )

    print(
        "✓ Telegram Coding Agent started"
    )

    application.run_polling()


if __name__ == "__main__":
    main()
