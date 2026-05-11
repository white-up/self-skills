#!/usr/bin/env python3
"""Manage local database connection profiles in a CSV file."""

from __future__ import annotations

import argparse
import csv
import json
import os
import stat
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_BASE = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "database-cli-ops"
DEFAULT_STORE = DEFAULT_BASE / "connections.csv"
ENGINES = {"mysql", "oceanbase-mysql", "oceanbase-oracle"}
FIELDS = [
    "name",
    "engine",
    "host",
    "port",
    "database_name",
    "username",
    "password",
    "jdbc_url",
    "jdbc_driver",
    "jdbc_jar",
    "connect_args_json",
    "notes",
    "created_at",
    "updated_at",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def store_path() -> Path:
    return Path(os.environ.get("DATABASE_CLI_OPS_CSV", DEFAULT_STORE)).expanduser()


def ensure_store(path: Path | None = None) -> Path:
    path = path or store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    if not path.exists():
        with path.open("w", encoding="utf-8", newline="") as handle:
            csv.DictWriter(handle, fieldnames=FIELDS).writeheader()
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    return path


def read_profiles() -> list[dict[str, str]]:
    path = ensure_store()
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            return []
        rows = []
        for row in reader:
            normalized = {field: row.get(field, "") or "" for field in FIELDS}
            if not normalized["connect_args_json"]:
                normalized["connect_args_json"] = row.get("extra_args_json", "") or "{}"
            rows.append(normalized)
        return rows


def write_profiles(rows: list[dict[str, str]]) -> None:
    path = ensure_store()
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        with temp_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            for row in sorted(rows, key=lambda item: item["name"]):
                writer.writerow({field: row.get(field, "") for field in FIELDS})
        os.chmod(temp_path, stat.S_IRUSR | stat.S_IWUSR)
        os.replace(temp_path, path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def find_profile(rows: list[dict[str, str]], name: str) -> dict[str, str] | None:
    return next((row for row in rows if row["name"] == name), None)


def validate_engine(engine: str) -> str:
    value = engine.lower().strip()
    if value not in ENGINES:
        raise SystemExit(f"Unsupported engine {engine!r}. Choose one of: {', '.join(sorted(ENGINES))}")
    return value


def default_port(engine: str) -> int:
    return 2881 if engine.startswith("oceanbase") else 3306


def validate_connect_args(value: str | None) -> str:
    if not value:
        return "{}"
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"connect args must be JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise SystemExit("connect args must be a JSON object")
    lowered_keys = {str(key).lower() for key in parsed}
    if lowered_keys & {"password", "passwd", "pwd"}:
        raise SystemExit("do not put passwords in connect args")
    return json.dumps(parsed, ensure_ascii=True)


def mask(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 2:
        return "**"
    return secret[:1] + "***" + secret[-1:]


def row_to_dict(row: dict[str, str], reveal: bool = False) -> dict[str, Any]:
    data: dict[str, Any] = dict(row)
    data["password"] = data["password"] if reveal else mask(data["password"])
    if data.get("port"):
        try:
            data["port"] = int(data["port"])
        except ValueError:
            pass
    try:
        data["connect_args"] = json.loads(data.pop("connect_args_json") or "{}")
    except json.JSONDecodeError:
        data["connect_args"] = {}
    return data


def print_json(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_path(_args: argparse.Namespace) -> None:
    ensure_store()
    print(store_path())


def cmd_init(_args: argparse.Namespace) -> None:
    ensure_store()
    print(f"Initialized {store_path()}")


def cmd_list(args: argparse.Namespace) -> None:
    rows = read_profiles()
    if args.json:
        print_json([{field: row[field] for field in FIELDS if field != "password"} for row in rows])
        return
    if not rows:
        print("No database profiles found.")
        return
    for row in rows:
        db = row["database_name"] or "-"
        notes = f" # {row['notes']}" if row["notes"] else ""
        print(f"{row['name']}\t{row['engine']}\t{row['username']}@{row['host']}:{row['port']}/{db}{notes}")


def cmd_show(args: argparse.Namespace) -> None:
    row = find_profile(read_profiles(), args.name)
    if row is None:
        raise SystemExit(f"Profile not found: {args.name}")
    print_json(row_to_dict(row, reveal=args.reveal))


def cmd_add(args: argparse.Namespace) -> None:
    rows = read_profiles()
    if find_profile(rows, args.name) is not None:
        raise SystemExit(f"Profile already exists: {args.name}. Use update to modify it.")
    engine = validate_engine(args.engine)
    if (engine != "oceanbase-oracle" or not args.jdbc_url) and not args.host:
        raise SystemExit("--host is required unless engine is oceanbase-oracle and --jdbc-url is provided")
    timestamp = now_iso()
    rows.append(
        {
            "name": args.name,
            "engine": engine,
            "host": args.host or "",
            "port": str(args.port if args.port is not None else default_port(engine)),
            "database_name": args.database or "",
            "username": args.username,
            "password": args.password,
            "jdbc_url": args.jdbc_url or "",
            "jdbc_driver": args.jdbc_driver or "",
            "jdbc_jar": args.jdbc_jar or "",
            "connect_args_json": validate_connect_args(args.connect_args_json),
            "notes": args.notes or "",
            "created_at": timestamp,
            "updated_at": timestamp,
        }
    )
    write_profiles(rows)
    print(f"Added profile {args.name}")


def cmd_update(args: argparse.Namespace) -> None:
    rows = read_profiles()
    row = find_profile(rows, args.name)
    if row is None:
        raise SystemExit(f"Profile not found: {args.name}")
    updates: dict[str, str] = {}
    for arg_name, column in [
        ("engine", "engine"),
        ("host", "host"),
        ("port", "port"),
        ("database", "database_name"),
        ("username", "username"),
        ("password", "password"),
        ("jdbc_url", "jdbc_url"),
        ("jdbc_driver", "jdbc_driver"),
        ("jdbc_jar", "jdbc_jar"),
        ("notes", "notes"),
    ]:
        value = getattr(args, arg_name)
        if value is not None:
            updates[column] = validate_engine(value) if column == "engine" else str(value)
    if args.connect_args_json is not None:
        updates["connect_args_json"] = validate_connect_args(args.connect_args_json)
    if not updates:
        raise SystemExit("No updates provided.")
    row.update(updates)
    row["updated_at"] = now_iso()
    write_profiles(rows)
    print(f"Updated profile {args.name}")


def cmd_delete(args: argparse.Namespace) -> None:
    if not args.yes:
        raise SystemExit("Refusing to delete without --yes")
    rows = read_profiles()
    kept = [row for row in rows if row["name"] != args.name]
    if len(kept) == len(rows):
        raise SystemExit(f"Profile not found: {args.name}")
    write_profiles(kept)
    print(f"Deleted profile {args.name}")


def add_profile_args(parser: argparse.ArgumentParser, require_core: bool) -> None:
    parser.add_argument("--engine", required=require_core, choices=sorted(ENGINES))
    parser.add_argument("--host")
    parser.add_argument("--port", type=int)
    parser.add_argument("--database")
    parser.add_argument("--username", required=require_core)
    parser.add_argument("--password", required=require_core)
    parser.add_argument("--jdbc-url")
    parser.add_argument("--jdbc-driver")
    parser.add_argument("--jdbc-jar")
    parser.add_argument("--connect-args-json")
    parser.add_argument("--notes")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage Python database connection profiles in CSV.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("path", help="Print the profile CSV path and initialize it if missing.")
    p.set_defaults(func=cmd_path)

    p = sub.add_parser("init", help="Initialize the profile CSV.")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("list", help="List saved profiles.")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("show", help="Show one saved profile.")
    p.add_argument("name")
    p.add_argument("--reveal", action="store_true", help="Reveal the saved password. Avoid using this unless necessary.")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("add", help="Add a new profile.")
    p.add_argument("name")
    add_profile_args(p, require_core=True)
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("update", help="Update an existing profile.")
    p.add_argument("name")
    add_profile_args(p, require_core=False)
    p.set_defaults(func=cmd_update)

    p = sub.add_parser("delete", help="Delete a profile.")
    p.add_argument("name")
    p.add_argument("--yes", action="store_true")
    p.set_defaults(func=cmd_delete)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
