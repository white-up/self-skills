#!/usr/bin/env python3
"""Delete rows from a table."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, parse_params, print_json, quote_identifier


def main() -> int:
    parser = argparse.ArgumentParser(description="Delete data: DELETE rows matching --where.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--where", required=True, help="WHERE expression using ? placeholders")
    parser.add_argument("--params-json", help="JSON array matching ? placeholders")
    args = parser.parse_args()

    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    engine = profile["engine"]
    sql = f"DELETE FROM {quote_identifier(args.table, engine)} WHERE {args.where}"
    with Database(profile) as db:
        cur = db.execute(sql, parse_params(args.params_json))
        db.commit()
        print_json({"profile": source, "table": args.table, "affected_rows": getattr(cur, "rowcount", None)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
