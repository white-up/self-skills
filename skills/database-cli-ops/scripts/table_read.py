#!/usr/bin/env python3
"""Read table structure after confirmation."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, print_json, quote_identifier, require_confirmation, result_rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Read table structure. Requires confirmation unless --yes is passed.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--owner", help="Oracle owner/schema for ALL_TAB_COLUMNS lookup")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()

    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    require_confirmation(f"Read table structure for {args.table} on profile {source}?", args.yes)
    engine = profile["engine"]
    with Database(profile) as db:
        if engine == "oceanbase-oracle":
            sql = "SELECT OWNER, TABLE_NAME, COLUMN_NAME, DATA_TYPE, DATA_LENGTH, NULLABLE, COLUMN_ID FROM ALL_TAB_COLUMNS WHERE TABLE_NAME = ?"
            params = [args.table.upper()]
            if args.owner:
                sql += " AND OWNER = ?"
                params.append(args.owner.upper())
            sql += " ORDER BY COLUMN_ID"
            cur = db.execute(sql, params)
            print_json(result_rows(cur))
        else:
            cur = db.execute(f"SHOW CREATE TABLE {quote_identifier(args.table, engine)}")
            print_json(result_rows(cur))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
