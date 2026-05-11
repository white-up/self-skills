#!/usr/bin/env python3
"""Insert one row into a table."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, parse_object, placeholders, print_json, quote_identifier


def main() -> int:
    parser = argparse.ArgumentParser(description="Create data: INSERT one row from --values-json.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--values-json", required=True, help='JSON object, for example {"id":1,"name":"Ada"}')
    args = parser.parse_args()

    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    values = parse_object(args.values_json, "values-json")
    if not values:
        raise SystemExit("values-json must not be empty")
    engine = profile["engine"]
    table = quote_identifier(args.table, engine)
    columns = [quote_identifier(str(key), engine) for key in values]
    sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders(len(values), engine)})"
    with Database(profile) as db:
        cur = db.execute(sql, values.values())
        db.commit()
        print_json({"profile": source, "table": args.table, "affected_rows": getattr(cur, "rowcount", None)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
