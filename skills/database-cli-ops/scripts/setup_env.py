#!/usr/bin/env python3
"""Prepare or discover a Python runtime for database operation scripts."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_BASE = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "database-cli-ops"
DEFAULT_VENV = DEFAULT_BASE / "venv"
DEPENDENCIES = {
    "mysql": [("pymysql", "PyMySQL")],
    "oceanbase-mysql": [("pymysql", "PyMySQL")],
    "oceanbase-oracle": [("jaydebeapi", "JayDeBeApi"), ("jpype", "JPype1")],
    "all": [("pymysql", "PyMySQL"), ("jaydebeapi", "JayDeBeApi"), ("jpype", "JPype1")],
}


def has_module(python: str, module: str) -> bool:
    code = f"import importlib.util; raise SystemExit(0 if importlib.util.find_spec({module!r}) else 1)"
    return subprocess.run([python, "-c", code], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def missing_for(python: str, engine: str) -> list[tuple[str, str]]:
    return [(module, package) for module, package in DEPENDENCIES[engine] if not has_module(python, module)]


def run(cmd: list[str]) -> None:
    print("+ " + " ".join(cmd), file=sys.stderr)
    subprocess.run(cmd, check=True, stdout=sys.stderr, stderr=sys.stderr)


def create_or_update_venv(venv: Path, packages: list[str], python: str) -> str:
    if not (venv / "bin/python").exists():
        venv.parent.mkdir(parents=True, exist_ok=True)
        run([python, "-m", "venv", str(venv)])
    venv_python = str(venv / "bin/python")
    if packages:
        run([venv_python, "-m", "pip", "install", *packages])
    return venv_python


def java_available() -> bool:
    return subprocess.run(["java", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Discover or prepare Python dependencies for database-cli-ops.")
    parser.add_argument("--engine", choices=sorted(DEPENDENCIES), default="all")
    parser.add_argument("--python", default=sys.executable, help="Python to check first and use for venv creation.")
    parser.add_argument("--venv", default=str(DEFAULT_VENV), help="Fallback venv path.")
    parser.add_argument("--force-venv", action="store_true", help="Always use/create the fallback venv even if current Python is ready.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    requested = DEPENDENCIES[args.engine]
    packages = [package for _module, package in requested]
    current_missing = missing_for(args.python, args.engine)
    if not args.force_venv and not current_missing:
        result = {"python": args.python, "source": "existing", "missing": [], "java_available": java_available()}
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else result["python"])
        return 0

    venv = Path(args.venv).expanduser()
    venv_python = create_or_update_venv(venv, packages, args.python)
    remaining = missing_for(venv_python, args.engine)
    result = {
        "python": venv_python,
        "source": "venv",
        "venv": str(venv),
        "missing": [package for _module, package in remaining],
        "java_available": java_available(),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else result["python"])
    return 1 if remaining else 0


if __name__ == "__main__":
    raise SystemExit(main())
