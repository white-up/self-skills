#!/usr/bin/env python3
"""Shared helpers for Python-based database operations."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import stat
import subprocess
from pathlib import Path
from typing import Any, Iterable

DEFAULT_BASE = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "database-cli-ops"
DEFAULT_STORE = DEFAULT_BASE / "connections.csv"
SKILL_ROOT = Path(__file__).resolve().parents[1]
ENGINES = {"mysql", "oceanbase-mysql", "oceanbase-oracle"}
FIELDS = [
    "name",
    "engine",
    "host",
    "port",
    "database_name",
    "username",
    "password",
    "jdbc_url",
    "jdbc_driver",
    "jdbc_jar",
    "connect_args_json",
    "notes",
    "created_at",
    "updated_at",
]
READ_ONLY_STARTS = {"select", "show", "describe", "desc", "explain", "with"}
WRITE_WORDS = {
    "alter",
    "create",
    "delete",
    "drop",
    "grant",
    "insert",
    "load",
    "merge",
    "rename",
    "replace",
    "revoke",
    "truncate",
    "update",
}
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_$]*$")


def store_path() -> Path:
    return Path(os.environ.get("DATABASE_CLI_OPS_CSV", DEFAULT_STORE)).expanduser()


def ensure_store(path: Path | None = None) -> Path:
    path = path or store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    if not path.exists():
        with path.open("w", encoding="utf-8", newline="") as handle:
            csv.DictWriter(handle, fieldnames=FIELDS).writeheader()
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    return path


def read_profiles() -> list[dict[str, str]]:
    path = ensure_store()
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            return []
        rows = []
        for row in reader:
            normalized = {field: row.get(field, "") or "" for field in FIELDS}
            # Best-effort migration from the older CLI profile format.
            if not normalized["connect_args_json"]:
                old_extra = row.get("extra_args_json", "") if row else ""
                normalized["connect_args_json"] = old_extra or "{}"
            rows.append(normalized)
        return rows


def find_profile(name: str) -> dict[str, str]:
    for row in read_profiles():
        if row["name"] == name:
            if row["engine"] not in ENGINES:
                raise SystemExit(f"Unsupported profile engine {row['engine']!r}. Expected one of: {', '.join(sorted(ENGINES))}")
            row["profile_name"] = name
            row["connection_source"] = "csv"
            return row
    raise SystemExit(f"Profile not found: {name}")


def add_connection_args(parser: argparse.ArgumentParser) -> None:
    group = parser.add_argument_group("connection source")
    group.add_argument("--profile", help="Saved CSV profile name. If omitted, pass direct connection args.")
    group.add_argument("--engine", choices=sorted(ENGINES), help="Direct connection engine.")
    group.add_argument("--host", help="Direct connection host.")
    group.add_argument("--port", type=int, help="Direct connection port.")
    group.add_argument("--database", dest="database_name", help="Direct connection database/schema name.")
    group.add_argument("--username", help="Direct connection username.")
    group.add_argument("--password", help="Direct connection password.")
    group.add_argument("--jdbc-url", dest="jdbc_url", help="Direct OceanBase Oracle JDBC URL.")
    group.add_argument("--jdbc-driver", dest="jdbc_driver", help="Direct JDBC driver class.")
    group.add_argument("--jdbc-jar", dest="jdbc_jar", help="Direct path to OceanBase Connector/J JAR.")
    group.add_argument("--connect-args-json", dest="connect_args_json", help="Direct non-secret driver options as a JSON object.")


def default_port(engine: str) -> int:
    return 2881 if engine.startswith("oceanbase") else 3306


def direct_profile_from_args(args: argparse.Namespace) -> dict[str, str]:
    if args.profile:
        return find_profile(args.profile)
    required = ["engine", "username", "password"]
    missing = [name for name in required if not getattr(args, name, None)]
    engine = str(args.engine or "")
    if engine != "oceanbase-oracle" or not getattr(args, "jdbc_url", None):
        if not getattr(args, "host", None):
            missing.append("host")
    if missing:
        raise SystemExit("Provide --profile or direct connection args: " + ", ".join(f"--{name.replace('_', '-')}" for name in missing))
    profile = {field: "" for field in FIELDS}
    profile.update(
        {
            "name": "direct",
            "engine": engine,
            "host": str(args.host or ""),
            "port": str(args.port or default_port(engine)),
            "database_name": str(args.database_name or ""),
            "username": str(args.username),
            "password": str(args.password),
            "jdbc_url": str(args.jdbc_url or ""),
            "jdbc_driver": str(args.jdbc_driver or ""),
            "jdbc_jar": str(args.jdbc_jar or ""),
            "connect_args_json": str(args.connect_args_json or "{}"),
            "connection_source": "direct",
            "profile_name": "direct",
        }
    )
    return profile


def connection_label(profile: dict[str, str]) -> str:
    if profile.get("connection_source") == "direct":
        endpoint = profile.get("host") or "jdbc-url"
        return f"direct:{profile['engine']}@{endpoint}:{profile['port']}"
    return str(profile.get("profile_name") or profile.get("name") or "unknown")


def load_json(value: str | None, default: Any) -> Any:
    if not value:
        return default
    try:
        return json.loads(value)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON: {exc}") from exc


def parse_params(value: str | None) -> list[Any]:
    parsed = load_json(value, [])
    if not isinstance(parsed, list):
        raise SystemExit("params JSON must be an array")
    return parsed


def parse_object(value: str | None, label: str) -> dict[str, Any]:
    parsed = load_json(value, {})
    if not isinstance(parsed, dict):
        raise SystemExit(f"{label} must be a JSON object")
    lowered_keys = {str(key).lower() for key in parsed}
    if label == "connect_args_json" and lowered_keys & {"password", "passwd", "pwd"}:
        raise SystemExit("do not put passwords in connect args")
    return parsed


def parse_columns(value: str) -> list[dict[str, str]]:
    parsed = load_json(value, [])
    if not isinstance(parsed, list) or not parsed:
        raise SystemExit("columns JSON must be a non-empty array")
    columns = []
    for item in parsed:
        if not isinstance(item, dict) or not item.get("name") or not item.get("type"):
            raise SystemExit("each column must include name and type")
        columns.append(
            {
                "name": str(item["name"]),
                "type": str(item["type"]),
                "constraints": str(item.get("constraints") or ""),
            }
        )
    return columns


def validate_identifier(identifier: str) -> str:
    parts = identifier.split(".")
    if not parts or any(not IDENT_RE.match(part) for part in parts):
        raise SystemExit(f"Unsafe identifier: {identifier!r}")
    return identifier


def quote_identifier(identifier: str, engine: str) -> str:
    validate_identifier(identifier)
    if engine == "oceanbase-oracle":
        return ".".join(part.upper() for part in identifier.split("."))
    return ".".join(f"`{part}`" for part in identifier.split("."))


def placeholders(count: int, engine: str) -> str:
    token = "?" if engine == "oceanbase-oracle" else "%s"
    return ", ".join([token] * count)


def convert_placeholders(sql: str, engine: str) -> str:
    if engine == "oceanbase-oracle":
        return sql
    return sql.replace("?", "%s")


def strip_sql_comments(sql: str) -> str:
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    lines = []
    for line in sql.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or stripped.startswith("#"):
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def first_keyword(sql: str) -> str:
    match = re.match(r"([A-Za-z_]+)", strip_sql_comments(sql).lstrip("( \t\r\n"))
    return match.group(1).lower() if match else ""


def is_read_only(sql: str) -> bool:
    cleaned = strip_sql_comments(sql).lower()
    keyword = first_keyword(cleaned)
    if keyword not in READ_ONLY_STARTS:
        return False
    return not any(re.search(rf"(^|[;\s]){re.escape(word)}\b", cleaned) for word in WRITE_WORDS)


def require_confirmation(message: str, yes: bool = False) -> None:
    if yes:
        return
    answer = input(f"{message}\nType YES to continue: ")
    if answer != "YES":
        raise SystemExit("Cancelled.")


def result_rows(cursor: Any) -> list[dict[str, Any]]:
    description = getattr(cursor, "description", None)
    rows = cursor.fetchall()
    if not description:
        return []
    columns = [col[0] for col in description]
    return [dict(zip(columns, row)) for row in rows]


def print_json(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def resolve_jvm_path() -> str | None:
    explicit = os.environ.get("JPYPE_JVM_PATH")
    if explicit:
        return explicit
    try:
        import jpype
    except ImportError:
        return None
    try:
        candidate = jpype.getDefaultJVMPath()
    except Exception:
        candidate = None
    if isinstance(candidate, bytes):
        candidate = candidate.decode()
    if candidate and Path(candidate).is_file():
        return candidate
    java_home = str(candidate or "")
    if not java_home:
        try:
            java_home = subprocess.check_output(["/usr/libexec/java_home"], text=True).strip()
        except Exception:
            java_home = ""
    if java_home:
        for relative in ("lib/server/libjvm.dylib", "jre/lib/server/libjvm.dylib"):
            path = Path(java_home) / relative
            if path.exists():
                return str(path)
    return None


def patch_jpype_default_jvm_path() -> None:
    path = resolve_jvm_path()
    if not path:
        return
    import jpype

    jpype.getDefaultJVMPath = lambda: path


def resolve_skill_path(value: str) -> str:
    if not value:
        return value
    expanded = Path(os.path.expandvars(value)).expanduser()
    if expanded.is_absolute():
        return str(expanded)
    return str(SKILL_ROOT / expanded)


class Database:
    def __init__(self, profile: dict[str, str]):
        self.profile = profile
        self.engine = profile["engine"]
        self.conn: Any = None

    def __enter__(self) -> "Database":
        self.conn = self._connect()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self.conn is not None:
            self.conn.close()

    def _connect(self) -> Any:
        if self.engine in {"mysql", "oceanbase-mysql"}:
            try:
                import pymysql
            except ImportError as exc:
                raise SystemExit("Missing dependency: install PyMySQL with `python3 -m pip install PyMySQL`.") from exc
            kwargs = parse_object(self.profile.get("connect_args_json"), "connect_args_json")
            return pymysql.connect(
                host=self.profile["host"],
                port=int(self.profile["port"] or default_port(self.engine)),
                user=self.profile["username"],
                password=self.profile["password"],
                database=self.profile["database_name"] or None,
                charset=str(kwargs.pop("charset", "utf8mb4")),
                autocommit=False,
                **kwargs,
            )
        try:
            import jaydebeapi
        except ImportError as exc:
            raise SystemExit("Missing dependency: install JayDeBeApi with `python3 -m pip install JayDeBeApi`.") from exc
        patch_jpype_default_jvm_path()
        jdbc_url = self.profile["jdbc_url"] or f"jdbc:oceanbase://{self.profile['host']}:{self.profile['port'] or default_port(self.engine)}"
        if self.profile["database_name"] and "?" not in jdbc_url and not jdbc_url.rstrip("/").endswith(self.profile["database_name"]):
            jdbc_url = jdbc_url.rstrip("/") + "/" + self.profile["database_name"]
        driver = self.profile["jdbc_driver"] or "com.alipay.oceanbase.jdbc.Driver"
        jar = resolve_skill_path(self.profile["jdbc_jar"])
        if not jar:
            raise SystemExit("oceanbase-oracle connections require jdbc_jar pointing to OceanBase Connector/J.")
        return jaydebeapi.connect(driver, jdbc_url, [self.profile["username"], self.profile["password"]], jar)

    def execute(self, sql: str, params: Iterable[Any] | None = None) -> Any:
        cur = self.conn.cursor()
        cur.execute(convert_placeholders(sql, self.engine), list(params or []))
        return cur

    def commit(self) -> None:
        self.conn.commit()

    def rollback(self) -> None:
        self.conn.rollback()
