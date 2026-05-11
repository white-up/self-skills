#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

try:
    import tomllib  # type: ignore[attr-defined]
except ModuleNotFoundError:
    tomllib = None


def parse_scalar(value: str):
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    return value


def parse_simple_toml(text: str) -> dict:
    data: dict[str, dict[str, object]] = {}
    current_section: str | None = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current_section = line[1:-1].strip()
            data.setdefault(current_section, {})
            continue
        if "=" not in line or current_section is None:
            continue
        key, value = line.split("=", 1)
        data[current_section][key.strip()] = parse_scalar(value)

    return data


def load_config(config_path: Path) -> dict:
    if tomllib is not None:
        with config_path.open("rb") as fh:
            return tomllib.load(fh)

    return parse_simple_toml(config_path.read_text(encoding="utf-8"))


def require(config: dict, section: str, key: str) -> str:
    try:
        value = config[section][key]
    except KeyError as exc:
        raise SystemExit(f"Missing config value: [{section}] {key}") from exc
    return str(value)


def sanitize_title(title: str) -> str:
    cleaned = title.strip()
    replacements = {
        "/": "／",
        "\\": "＼",
        ":": "：",
    }
    for src, dst in replacements.items():
        cleaned = cleaned.replace(src, dst)
    if not cleaned:
        raise SystemExit("Title must not be empty.")
    return cleaned


@dataclass
class KBContext:
    cli_command: str
    vault_name: str
    vault_path: Path
    kb_root: Path
    kb_subpath: str
    folders: dict[str, str]

    def cli_path(self, relative_path: str) -> str:
        rel = relative_path.strip().lstrip("/")
        if rel.startswith(f"{self.kb_subpath}/") or rel == self.kb_subpath:
            return rel
        return f"{self.kb_subpath}/{rel}"

    def inbox_cli_path(self, title: str) -> str:
        return self.cli_path(f"{self.folders['inbox']}/{sanitize_title(title)}.md")


def load_context(config_path: Path) -> KBContext:
    config = load_config(config_path)
    vault_root = Path(require(config, "kb", "vault_root")).expanduser()
    return KBContext(
        cli_command=require(config, "execution", "cli_command"),
        vault_name=require(config, "obsidian", "vault_name"),
        vault_path=Path(require(config, "obsidian", "vault_path")).expanduser(),
        kb_root=vault_root,
        kb_subpath=require(config, "obsidian", "kb_subpath"),
        folders={
            "inbox": require(config, "folders", "inbox"),
            "atomic": require(config, "folders", "atomic"),
            "topic": require(config, "folders", "topic"),
            "reference": require(config, "folders", "reference"),
            "archive": require(config, "folders", "archive"),
            "meta": require(config, "folders", "meta"),
            "proposals": require(config, "folders", "proposals"),
        },
    )


def build_command(context: KBContext, *args: str) -> list[str]:
    return [context.cli_command, f'vault={context.vault_name}', *args]


def run_command(command: list[str], dry_run: bool) -> int:
    rendered = " ".join(shlex.quote(part) for part in command)
    if dry_run:
        print(rendered)
        return 0

    proc = subprocess.run(command, text=True, capture_output=True)
    if proc.stdout:
        sys.stdout.write(proc.stdout)
    if proc.stderr:
        sys.stderr.write(proc.stderr)
    return proc.returncode


def build_inbox_content(args: argparse.Namespace) -> str:
    tags = args.tags or ""
    questions = args.question or []
    lines = [
        f"# {sanitize_title(args.title)}",
        "",
        "## Meta",
        f"- type: {args.entry_type}",
        f"- source: {args.source}",
        f"- created_at: {args.created_at}",
        "- status: inbox",
        f"- tags: {tags}",
        "",
        "## Content",
        args.content.rstrip(),
    ]

    if questions:
        lines.extend(["", "## Questions"])
        lines.extend(f"- {question}" for question in questions)

    lines.extend(
        [
            "",
            "## Curation Hint",
            f"- {'yes' if args.curate else 'no'}",
            f"- reason: {args.curate_reason or ''}",
            "",
        ]
    )
    return "\n".join(lines)


def cmd_info(context: KBContext, _args: argparse.Namespace) -> int:
    info = {
        "cli_command": context.cli_command,
        "vault_name": context.vault_name,
        "vault_path": str(context.vault_path),
        "kb_root": str(context.kb_root),
        "kb_subpath": context.kb_subpath,
        "folders": context.folders,
    }
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


def cmd_search(context: KBContext, args: argparse.Namespace) -> int:
    command = build_command(context, "search", f"query={args.query}")
    return run_command(command, dry_run=args.dry_run)


def cmd_read(context: KBContext, args: argparse.Namespace) -> int:
    command = build_command(context, "read", f"path={context.cli_path(args.path)}")
    return run_command(command, dry_run=args.dry_run)


def cmd_write_inbox(context: KBContext, args: argparse.Namespace) -> int:
    content = build_inbox_content(args)
    command = build_command(
        context,
        "create",
        f"path={context.inbox_cli_path(args.title)}",
        f"content={content}",
        "overwrite" if args.overwrite else "",
    )
    command = [part for part in command if part]
    return run_command(command, dry_run=args.dry_run)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Repository wrapper for Obsidian CLI using this project's vault and knowledge-base conventions."
    )
    parser.add_argument(
        "--config",
        default="assets/knowledge-base.toml",
        help="Path to the repository config file.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    info_parser = subparsers.add_parser("info", help="Print resolved vault and knowledge-base configuration.")
    info_parser.set_defaults(handler=cmd_info)

    search_parser = subparsers.add_parser("search", help="Search within the configured Obsidian vault.")
    search_parser.add_argument("--query", required=True, help="Search query string.")
    search_parser.add_argument("--dry-run", action="store_true", help="Print the resolved Obsidian command.")
    search_parser.set_defaults(handler=cmd_search)

    read_parser = subparsers.add_parser("read", help="Read a note under the configured knowledge-base subpath.")
    read_parser.add_argument("--path", required=True, help="Path relative to the knowledge-base root, e.g. 0_inbox/x.md")
    read_parser.add_argument("--dry-run", action="store_true", help="Print the resolved Obsidian command.")
    read_parser.set_defaults(handler=cmd_read)

    write_parser = subparsers.add_parser("write-inbox", help="Create or overwrite a note under 0_inbox/.")
    write_parser.add_argument("--title", required=True, help="Inbox note title. '.md' is added automatically.")
    write_parser.add_argument("--content", required=True, help="Inbox note main content.")
    write_parser.add_argument("--entry-type", default="note", help="Inbox entry type, e.g. idea/chat/article/url.")
    write_parser.add_argument("--source", default="manual", help="Source label for the note.")
    write_parser.add_argument("--created-at", default=str(date.today()), help="Date string for created_at.")
    write_parser.add_argument("--tags", default="", help="Comma-separated tags.")
    write_parser.add_argument(
        "--question",
        action="append",
        help="Optional review question. Repeat the flag to add multiple questions.",
    )
    write_parser.add_argument("--curate", action="store_true", help="Mark the note as needing curation.")
    write_parser.add_argument("--curate-reason", default="", help="Reason for the curation recommendation.")
    write_parser.add_argument("--overwrite", action="store_true", help="Overwrite if the inbox note already exists.")
    write_parser.add_argument("--dry-run", action="store_true", help="Print the resolved Obsidian command.")
    write_parser.set_defaults(handler=cmd_write_inbox)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    config_path = (repo_root / args.config).resolve()
    if not config_path.exists():
        print(f"Config not found: {config_path}", file=sys.stderr)
        return 1

    context = load_context(config_path)
    return int(args.handler(context, args))


if __name__ == "__main__":
    raise SystemExit(main())
