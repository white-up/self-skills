#!/usr/bin/env python3
"""Read rows from a table."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, parse_params, print_json, quote_identifier, result_rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Read data: SELECT rows from a table.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--columns", default="*", help="Comma-separated identifiers or *")
    parser.add_argument("--where", help="WHERE expression using ? placeholders")
    parser.add_argument("--params-json", help="JSON array matching ? placeholders")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    if args.limit < 1:
        raise SystemExit("limit must be positive")
    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    engine = profile["engine"]
    table = quote_identifier(args.table, engine)
    if args.columns.strip() == "*":
        columns = "*"
    else:
        columns = ", ".join(quote_identifier(item.strip(), engine) for item in args.columns.split(",") if item.strip())
    sql = f"SELECT {columns} FROM {table}"
    params = parse_params(args.params_json)
    if args.where:
        sql += f" WHERE {args.where}"
    sql += " LIMIT ?" if engine != "oceanbase-oracle" else " FETCH FIRST ? ROWS ONLY"
    params.append(args.limit)
    with Database(profile) as db:
        cur = db.execute(sql, params)
        print_json(result_rows(cur))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
