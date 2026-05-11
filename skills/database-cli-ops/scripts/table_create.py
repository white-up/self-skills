#!/usr/bin/env python3
"""Create a table."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, parse_columns, print_json, quote_identifier


def main() -> int:
    parser = argparse.ArgumentParser(description="Create table structure from --columns-json.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--columns-json", required=True, help='JSON array: [{"name":"id","type":"INT","constraints":"PRIMARY KEY"}]')
    parser.add_argument("--if-not-exists", action="store_true")
    args = parser.parse_args()

    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    engine = profile["engine"]
    clauses = []
    for col in parse_columns(args.columns_json):
        clause = f"{quote_identifier(col['name'], engine)} {col['type']}"
        if col["constraints"]:
            clause += " " + col["constraints"]
        clauses.append(clause)
    ine = " IF NOT EXISTS" if args.if_not_exists and engine != "oceanbase-oracle" else ""
    sql = f"CREATE TABLE{ine} {quote_identifier(args.table, engine)} ({', '.join(clauses)})"
    with Database(profile) as db:
        db.execute(sql)
        db.commit()
        print_json({"profile": source, "table": args.table, "created": True})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
