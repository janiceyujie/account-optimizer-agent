"""Claude Code PostToolUse hook: auto-fix and format a Python file after Claude edits it.

Reads the hook event JSON from stdin. Only acts on .py files under backend/.
Never blocks the edit: lint errors that ruff cannot fix are left for CI and `ruff check`.
"""

import json
import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return
    file_path = event.get("tool_input", {}).get("file_path", "")
    if not file_path.endswith(".py"):
        return

    project_dir = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
    backend = project_dir / "backend"
    path = Path(file_path).resolve()
    if not path.is_relative_to(backend) or not path.exists():
        return

    for args in (["check", "--fix", "--quiet"], ["format", "--quiet"]):
        subprocess.run(
            ["uv", "run", "--project", str(backend), "ruff", *args, str(path)],
            cwd=backend,
            check=False,
        )


if __name__ == "__main__":
    main()
