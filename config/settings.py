from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

PROJECT_NAME = "AI Intelligence System"
VERSION = "0.1.0"

PERSPECTIVENESS = 1.0
AMBITION = 1.0
PRECISION = 1.0

MEMORY_DIR = BASE_DIR / "memory"
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

for directory in [MEMORY_DIR, DATA_DIR, LOG_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
