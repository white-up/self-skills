#!/usr/bin/env python3
"""Alter a table after confirmation."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, print_json, quote_identifier, require_confirmation


def main() -> int:
    parser = argparse.ArgumentParser(description="Update table structure. Requires confirmation unless --yes is passed.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--sql", help="Full ALTER TABLE statement. Takes precedence over column helpers.")
    parser.add_argument("--add-column")
    parser.add_argument("--drop-column")
    parser.add_argument("--modify-column")
    parser.add_argument("--column-type")
    parser.add_argument("--constraints", default="")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()

    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    engine = profile["engine"]
    table = quote_identifier(args.table, engine)
    if args.sql:
        sql = args.sql
    elif args.add_column and args.column_type:
        sql = f"ALTER TABLE {table} ADD {quote_identifier(args.add_column, engine)} {args.column_type} {args.constraints}".strip()
    elif args.drop_column:
        sql = f"ALTER TABLE {table} DROP COLUMN {quote_identifier(args.drop_column, engine)}"
    elif args.modify_column and args.column_type:
        keyword = "MODIFY" if engine == "oceanbase-oracle" else "MODIFY COLUMN"
        sql = f"ALTER TABLE {table} {keyword} {quote_identifier(args.modify_column, engine)} {args.column_type} {args.constraints}".strip()
    else:
        raise SystemExit("Provide --sql or a column helper such as --add-column with --column-type.")
    require_confirmation(f"Run table structure update on profile {source}: {sql}", args.yes)
    with Database(profile) as db:
        cur = db.execute(sql)
        db.commit()
        print_json({"profile": source, "table": args.table, "affected_rows": getattr(cur, "rowcount", None), "sql": sql})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
