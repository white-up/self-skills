#!/usr/bin/env python3
"""Drop a table after confirmation."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, print_json, quote_identifier, require_confirmation


def main() -> int:
    parser = argparse.ArgumentParser(description="Delete table structure with DROP TABLE. Requires confirmation unless --yes is passed.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--purge", action="store_true", help="Append PURGE for Oracle-compatible mode")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()

    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    engine = profile["engine"]
    sql = f"DROP TABLE {quote_identifier(args.table, engine)}"
    if args.purge and engine == "oceanbase-oracle":
        sql += " PURGE"
    require_confirmation(f"Drop table {args.table} on profile {source}? SQL: {sql}", args.yes)
    with Database(profile) as db:
        cur = db.execute(sql)
        db.commit()
        print_json({"profile": source, "table": args.table, "dropped": True, "affected_rows": getattr(cur, "rowcount", None)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
