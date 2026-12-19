import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Run from the project folder, because the scripts use relative paths
project_dir = Path(__file__).parent

log_dir = project_dir / "logs"
log_dir.mkdir(exist_ok=True)

steps = [
    "main.py",
    "load_duckdb.py",
    "run_staging.py",
    "run_mart.py",
    "check_mart.py",
    "run_analytics.py",
]

with open(log_dir / "pipeline.log", "a", encoding="utf-8") as log:
    log.write(f"===== Pipeline start: {datetime.now()} =====\n")

    for step in steps:
        log.write(f"--- {step}\n")
        log.flush()

        # sys.executable = the same python that started this runner
        result = subprocess.run(
            [sys.executable, step],
            cwd=project_dir,
            stdout=log,
            stderr=subprocess.STDOUT,
        )

        # Stop at the first step that fails
        if result.returncode != 0:
            log.write(f"===== FAILED at {step} (exit code {result.returncode}) =====\n")
            sys.exit(1)

    log.write(f"===== Pipeline done: {datetime.now()} =====\n")