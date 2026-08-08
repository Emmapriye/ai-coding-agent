import os
import asyncio

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from core.coding_agent.agent import CodingAgent


TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    raise RuntimeError(
        "TELEGRAM_BOT_TOKEN is not set"
    )


agent = CodingAgent()


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    await update.message.reply_text(
        "AI Coding Agent is online.\n\n"
        "Commands:\n"
        "/status - check agent status\n"
        "/ask <question> - ask the AI\n"
        "/analyze <task> - analyze the project"
    )


async def status(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    result = agent.status()

    await update.message.reply_text(
        str(result)
    )


async def ask(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    if not context.args:
        await update.message.reply_text(
            "Usage:\n/ask <question>"
        )
        return

    question = " ".join(context.args)

    await update.message.reply_text(
        "Thinking with Ollama Cloud..."
    )

    result = await asyncio.to_thread(
       agent.analyze_codebase,
       task=question,
       keywords=["core", "osint"],
       max_files=5,
       max_chars=15000,
    )

    if not result.get("success"):
        await update.message.reply_text(
            "AI request failed:\n\n"
            + str(result.get("error"))
        )
        return

    content = result.get(
        "content",
        "No response.",
    )

    for i in range(0, len(content), 3800):
        await update.message.reply_text(
            content[i:i + 3800]
        )


async def analyze(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    if not context.args:
        await update.message.reply_text(
            "Usage:\n/analyze <task>"
        )
        return

    task = " ".join(context.args)

    await update.message.reply_text(
        "Analyzing project..."
    )

    result = agent.analyze_codebase(
        task=task,
        keywords=[
            "osint",
            "pipeline",
            "evidence",
            "corroboration",
            "fusion",
            "alerts",
        ],
        max_files=10,
        max_chars=30000,
    )

    if not result.get("success"):
        await update.message.reply_text(
            "Analysis failed:\n\n"
            + str(result.get("error"))
        )
        return

    content = result.get(
        "content",
        "No analysis returned.",
    )

    for i in range(0, len(content), 3800):
        await update.message.reply_text(
            content[i:i + 3800]
        )


def main():
    application = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("status", status)
    )

    application.add_handler(
        CommandHandler("ask", ask)
    )

    application.add_handler(
        CommandHandler("analyze", analyze)
    )

    print(
        "✓ Telegram Coding Agent started"
    )

    application.run_polling()


if __name__ == "__main__":
    main()
