#!/usr/bin/env python3
"""Update rows in a table."""

from __future__ import annotations

import argparse
from db_common import add_connection_args, connection_label, direct_profile_from_args, Database, parse_object, parse_params, print_json, quote_identifier


def main() -> int:
    parser = argparse.ArgumentParser(description="Update data: UPDATE rows matching --where.")
    add_connection_args(parser)
    parser.add_argument("--table", required=True)
    parser.add_argument("--values-json", required=True, help='JSON object, for example {"status":"done"}')
    parser.add_argument("--where", required=True, help="WHERE expression using ? placeholders")
    parser.add_argument("--params-json", help="JSON array matching ? placeholders")
    args = parser.parse_args()

    profile = direct_profile_from_args(args)
    source = connection_label(profile)
    values = parse_object(args.values_json, "values-json")
    if not values:
        raise SystemExit("values-json must not be empty")
    engine = profile["engine"]
    table = quote_identifier(args.table, engine)
    token = "?" if engine == "oceanbase-oracle" else "%s"
    assignments = ", ".join(f"{quote_identifier(str(key), engine)} = {token}" for key in values)
    sql = f"UPDATE {table} SET {assignments} WHERE {args.where}"
    params = list(values.values()) + parse_params(args.params_json)
    with Database(profile) as db:
        cur = db.execute(sql, params)
        db.commit()
        print_json({"profile": source, "table": args.table, "affected_rows": getattr(cur, "rowcount", None)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
