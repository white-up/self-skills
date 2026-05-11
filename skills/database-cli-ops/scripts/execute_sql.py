#!/usr/bin/env python3
"""Execute arbitrary SQL through a Python database driver."""

from __future__ import annotations

import argparse
from pathlib import Path
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, is_read_only, parse_params, print_json, require_confirmation, result_rows


def read_sql(sql: str | None, file: str | None) -> str:
    if sql and file:
        raise SystemExit("Use either --sql or --file, not both.")
    if file:
        return Path(file).read_text(encoding="utf-8")
    if sql:
        return sql
    raise SystemExit("Provide --sql or --file")


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute arbitrary SQL. Non-read operations require --yes or interactive confirmation.")
    add_connection_args(parser)
    parser.add_argument("--sql")
    parser.add_argument("--file")
    parser.add_argument("--params-json", help="JSON array matching ? placeholders")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()

    sql = read_sql(args.sql, args.file)
    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    if not is_read_only(sql):
        require_confirmation(f"Run non-read SQL on connection {source}?\n{sql}", args.yes)
    with Database(profile) as db:
        cur = db.execute(sql, parse_params(args.params_json))
        if getattr(cur, "description", None):
            print_json(result_rows(cur))
        else:
            db.commit()
            print_json({"profile": source, "affected_rows": getattr(cur, "rowcount", None)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
