#!/usr/bin/env python3
"""
Read-only Apollo config query helper.

The script supports two common skill workflows:
1. query: search Apollo by appId/project/key/keyword/env/namespace/cluster.
2. project: identify app.id from a Spring/Java project, then query its dev config.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen


SENSITIVE_KEY_RE = re.compile(
    r"(password|passwd|pwd|secret|token|credential|private|access[-_.]?key|api[-_.]?key)",
    re.IGNORECASE,
)
DEFAULT_MCP_SERVER = "yw-apollo-mcp-server"
DEFAULT_MCPORTER_CONFIG = "/Users/maxiangming/config/mcporter.json"


@dataclass
class ProjectApolloInfo:
    app_id: str | None
    meta: str | None
    namespaces: list[str]
    config_files: list[Path]


def parse_csv_or_json_list(value: str | None) -> list[str] | None:
    if not value:
        return None
    value = value.strip()
    if not value:
        return None
    if value.startswith("["):
        parsed = json.loads(value)
        return [str(item).strip() for item in parsed if str(item).strip()]
    return [item.strip() for item in value.split(",") if item.strip()]


def split_namespaces(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def strip_inline_comment(value: str) -> str:
    value = value.strip().strip("'\"")
    for marker in (" #", " //"):
        if marker in value:
            value = value.split(marker, 1)[0].strip()
    return value.strip("'\"")


def parse_properties(content: str) -> dict[str, str]:
    result: dict[str, str] = {}
    continuation = ""
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("!"):
            continue
        if continuation:
            line = continuation + line
            continuation = ""
        if line.endswith("\\"):
            continuation = line[:-1]
            continue
        if "=" in line:
            key, value = line.split("=", 1)
        elif ":" in line:
            key, value = line.split(":", 1)
        else:
            continue
        result[key.strip()] = strip_inline_comment(value)
    return result


def extract_dotted_yaml_value(content: str, dotted_key: str) -> str | None:
    escaped = re.escape(dotted_key)
    match = re.search(rf"(?m)^\s*{escaped}\s*:\s*(.+?)\s*$", content)
    if match:
        return strip_inline_comment(match.group(1))
    return None


def extract_nested_yaml_value(content: str, path: list[str]) -> str | None:
    stack: list[tuple[int, str]] = []
    for raw_line in content.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().strip("'\"")
        value = value.strip()
        while stack and stack[-1][0] >= indent:
            stack.pop()
        current_path = [item[1] for item in stack] + [key]
        if current_path == path and value:
            return strip_inline_comment(value)
        stack.append((indent, key))
    return None


def parse_config_file(path: Path) -> tuple[str | None, str | None, list[str]]:
    content = path.read_text(encoding="utf-8", errors="ignore")
    suffix = path.suffix.lower()

    if suffix == ".properties":
        props = parse_properties(content)
        return (
            props.get("app.id"),
            props.get("apollo.meta"),
            split_namespaces(props.get("apollo.bootstrap.namespaces")),
        )

    app_id = extract_dotted_yaml_value(content, "app.id") or extract_nested_yaml_value(content, ["app", "id"])
    meta = extract_dotted_yaml_value(content, "apollo.meta") or extract_nested_yaml_value(content, ["apollo", "meta"])
    namespaces = (
        extract_dotted_yaml_value(content, "apollo.bootstrap.namespaces")
        or extract_nested_yaml_value(content, ["apollo", "bootstrap", "namespaces"])
    )
    return app_id, meta, split_namespaces(namespaces)


def candidate_config_files(project_dir: Path) -> list[Path]:
    roots = [
        project_dir / "src/main/resources",
        project_dir / "config",
        project_dir,
    ]
    patterns = [
        "application*.properties",
        "application*.yml",
        "application*.yaml",
        "bootstrap*.properties",
        "bootstrap*.yml",
        "bootstrap*.yaml",
    ]
    found: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        if not root.exists() or not root.is_dir():
            continue
        for child in sorted(root.iterdir()):
            if not child.is_file():
                continue
            if any(fnmatch.fnmatch(child.name, pattern) for pattern in patterns):
                resolved = child.resolve()
                if resolved not in seen:
                    found.append(child)
                    seen.add(resolved)
    if found:
        return found

    ignored_parts = {".git", "target", "build", ".idea", ".gradle", "node_modules"}
    for child in sorted(project_dir.rglob("*")):
        if not child.is_file() or ignored_parts.intersection(child.parts):
            continue
        if any(fnmatch.fnmatch(child.name, pattern) for pattern in patterns):
            resolved = child.resolve()
            if resolved not in seen:
                found.append(child)
                seen.add(resolved)
    return found


def inspect_project(project_dir: str) -> ProjectApolloInfo:
    base = Path(project_dir).expanduser().resolve()
    files = candidate_config_files(base)
    app_id: str | None = None
    meta: str | None = None
    namespaces: list[str] = []
    for file_path in files:
        file_app_id, file_meta, file_namespaces = parse_config_file(file_path)
        if not app_id and file_app_id:
            app_id = file_app_id
        if not meta and file_meta:
            meta = file_meta
        for namespace in file_namespaces:
            if namespace not in namespaces:
                namespaces.append(namespace)
    return ProjectApolloInfo(app_id=app_id, meta=meta, namespaces=namespaces, config_files=files)


def apollo_config_url(meta: str, app_id: str, cluster: str, namespace: str, params: dict[str, str]) -> str:
    base = meta.rstrip("/")
    path = "/configs/{}/{}/{}".format(
        quote(app_id, safe=""),
        quote(cluster, safe=""),
        quote(namespace, safe=""),
    )
    return f"{base}{path}?{urlencode(params)}"


def fetch_apollo_namespace(
    *,
    meta: str,
    app_id: str,
    cluster: str,
    namespace: str,
    ip: str,
    timeout_s: int,
) -> dict[str, Any]:
    url = apollo_config_url(meta, app_id, cluster, namespace, {"ip": ip})
    request = Request(url, headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=timeout_s) as response:
            body = response.read().decode("utf-8")
    except HTTPError as exc:
        if exc.code == 404:
            return {
                "appId": app_id,
                "cluster": cluster,
                "namespaceName": namespace,
                "configurations": {},
                "missing": True,
            }
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Apollo config request failed: HTTP {exc.code} {detail[:300]}") from exc
    except URLError as exc:
        raise RuntimeError(f"Apollo config request failed: {exc.reason}") from exc
    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Apollo config service returned non-JSON output: {body[:300]}") from exc


def config_items_from_namespace(payload: dict[str, Any], env: str) -> list[dict[str, Any]]:
    app_id = str(payload.get("appId") or "")
    cluster = str(payload.get("cluster") or "")
    namespace = str(payload.get("namespaceName") or "")
    configurations = payload.get("configurations") or {}
    items: list[dict[str, Any]] = []
    if not isinstance(configurations, dict):
        return items
    for key, value in configurations.items():
        items.append({
            "app_id": app_id,
            "config_appid": app_id,
            "key": str(key),
            "value": "" if value is None else str(value),
            "cluster": cluster,
            "namespace": namespace,
            "env": env,
        })
    return items


def merge_namespace_config(namespace_payloads: list[dict[str, Any]]) -> dict[str, str]:
    merged: dict[str, str] = {}
    for payload in namespace_payloads:
        configurations = payload.get("configurations") or {}
        if not isinstance(configurations, dict):
            continue
        for key, value in configurations.items():
            if key not in merged:
                merged[str(key)] = "" if value is None else str(value)
    return merged


def call_apollo_search(
    server: str,
    config_path: str | None,
    keyword: str,
    envs: list[str],
    clusters: list[str] | None = None,
    key: str | None = None,
    search_type: str | None = None,
    timeout_ms: int = 60000,
) -> dict[str, Any]:
    cmd = ["npx", "mcporter"]
    if config_path:
        cmd.extend(["--config", config_path])
    cmd.extend([
        "call",
        f"{server}.apollo_search_config",
        f"vars={keyword}",
        f"env={json.dumps(envs, ensure_ascii=False)}",
        "--output",
        "json",
        "--timeout",
        str(timeout_ms),
    ])
    if clusters:
        cmd.append(f"cluster={json.dumps(clusters, ensure_ascii=False)}")
    if key:
        cmd.append(f"key={key}")
    if search_type:
        cmd.append(f"search_type={search_type}")

    completed = subprocess.run(cmd, capture_output=True, text=True)
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or completed.stdout.strip() or "mcporter call failed")
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"mcporter returned non-JSON output: {completed.stdout[:500]}") from exc
    if isinstance(payload, dict) and payload.get("error"):
        raise RuntimeError(str(payload.get("error")))
    return payload


def extract_items(payload: dict[str, Any] | list[Any]) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if not isinstance(payload, dict):
        return []
    for key in ("data", "items", "result", "configs"):
        value = payload.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
        if isinstance(value, dict):
            nested = extract_items(value)
            if nested:
                return nested
    return []


def value_for(item: dict[str, Any], *keys: str) -> str:
    for key in keys:
        value = item.get(key)
        if value is not None:
            return str(value)
    return ""


def item_app_ids(item: dict[str, Any]) -> set[str]:
    return {
        value
        for value in (
            value_for(item, "app_id"),
            value_for(item, "appid"),
            value_for(item, "appId"),
            value_for(item, "config_appid"),
            value_for(item, "configAppId"),
        )
        if value
    }


def filter_items(
    items: list[dict[str, Any]],
    app_id: str | None = None,
    envs: list[str] | None = None,
    clusters: list[str] | None = None,
    namespace: str | None = None,
    key: str | None = None,
) -> list[dict[str, Any]]:
    filtered = items
    if app_id:
        filtered = [item for item in filtered if app_id in item_app_ids(item)]
    if envs:
        wanted = {env.lower() for env in envs}
        filtered = [item for item in filtered if not value_for(item, "env") or value_for(item, "env").lower() in wanted]
    if clusters:
        wanted = set(clusters)
        filtered = [item for item in filtered if not value_for(item, "cluster") or value_for(item, "cluster") in wanted]
    if namespace:
        filtered = [
            item
            for item in filtered
            if value_for(item, "namespace", "namespaceName", "namespace_name") == namespace
        ]
    if key:
        filtered = [item for item in filtered if value_for(item, "key", "item_key", "itemKey") == key]
    return filtered


def mask_value(key: str, value: str, mask: bool) -> str:
    if not mask:
        return value
    if SENSITIVE_KEY_RE.search(key):
        if not value:
            return value
        return "<masked>"
    return value


def truncate(value: str, limit: int) -> str:
    if limit <= 0 or len(value) <= limit:
        return value
    return value[: limit - 3] + "..."


def print_human(
    items: list[dict[str, Any]],
    *,
    server: str,
    app_id: str | None,
    envs: list[str],
    clusters: list[str] | None,
    namespace: str | None,
    keyword: str,
    key: str | None,
    mask: bool,
    value_width: int,
    limit: int,
) -> None:
    print("Apollo query")
    print(f"  server: {server}")
    print(f"  app_id: {app_id or '-'}")
    print(f"  env: {', '.join(envs)}")
    print(f"  cluster: {', '.join(clusters) if clusters else '-'}")
    print(f"  namespace: {namespace or '-'}")
    print(f"  keyword: {keyword or '-'}")
    print(f"  key: {key or '-'}")
    print(f"  matches: {len(items)}")

    if not items:
        print("\nNo config matched the query and filters.")
        return

    shown = items[:limit] if limit > 0 else items
    for index, item in enumerate(shown, 1):
        item_key = value_for(item, "key", "item_key", "itemKey")
        value = value_for(item, "value", "item_value", "itemValue")
        value = truncate(mask_value(item_key, value, mask), value_width)
        item_namespace = value_for(item, "namespace", "namespaceName", "namespace_name")
        item_cluster = value_for(item, "cluster")
        item_env = value_for(item, "env")
        apps = ", ".join(sorted(item_app_ids(item)))

        print(f"\n[{index}] {item_key}")
        print(f"    value: {value}")
        print(f"    env: {item_env or '-'} | cluster: {item_cluster or '-'} | namespace: {item_namespace or '-'}")
        print(f"    app: {apps or '-'}")

    if limit > 0 and len(items) > limit:
        print(f"\n... {len(items) - limit} more matches omitted. Use --limit 0 or --json to inspect more.")


def print_project_info(info: ProjectApolloInfo) -> None:
    print("Project Apollo detection")
    print(f"  app_id: {info.app_id or '-'}")
    print(f"  apollo_meta: {info.meta or '-'}")
    print(f"  namespaces: {', '.join(info.namespaces) if info.namespaces else '-'}")
    print("  config_files:")
    if info.config_files:
        for file_path in info.config_files:
            print(f"    - {file_path}")
    else:
        print("    - none")


def add_common_query_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--config",
        default=os.environ.get("MCPORTER_CONFIG", DEFAULT_MCPORTER_CONFIG),
        help=f"mcporter config path. Default: {DEFAULT_MCPORTER_CONFIG}",
    )
    parser.add_argument(
        "--server",
        default=os.environ.get("APOLLO_MCP_SERVER", DEFAULT_MCP_SERVER),
        help=f"mcporter MCP server name. Default: {DEFAULT_MCP_SERVER}",
    )
    parser.add_argument("--env", default="dev", help="Environment list, comma-separated or JSON. Default: dev")
    parser.add_argument("--cluster", help="Cluster list, comma-separated or JSON")
    parser.add_argument("--namespace", help="Namespace to filter locally")
    parser.add_argument("--key", help="Exact config key")
    parser.add_argument("--keyword", "-q", help="Search keyword. Defaults to app id when available")
    parser.add_argument("--search-type", help="Pass search_type to apollo_search_config")
    parser.add_argument("--timeout", type=int, default=60000, help="mcporter timeout in ms")
    parser.add_argument("--json", action="store_true", help="Print filtered items as JSON")
    parser.add_argument("--raw", action="store_true", help="Print raw MCP response as JSON")
    parser.add_argument("--no-mask", action="store_true", help="Do not mask sensitive-looking values")
    parser.add_argument("--value-width", type=int, default=160, help="Truncate displayed values to this width")
    parser.add_argument("--limit", type=int, default=50, help="Max human rows to print. 0 means no limit")


def run_query(args: argparse.Namespace) -> int:
    envs = parse_csv_or_json_list(args.env) or ["dev"]
    clusters = parse_csv_or_json_list(args.cluster)
    app_id = args.app_id
    keyword = args.keyword if args.keyword is not None else ("" if args.key else (app_id or args.project or ""))
    if not keyword and not args.key:
        print("error: provide --keyword, --key, --app-id, or --project", file=sys.stderr)
        return 2

    payload = call_apollo_search(
        server=args.server,
        config_path=args.config,
        keyword=keyword,
        envs=envs,
        clusters=clusters,
        key=args.key,
        search_type=args.search_type,
        timeout_ms=args.timeout,
    )
    if args.raw:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    items = filter_items(
        extract_items(payload),
        app_id=app_id,
        envs=envs,
        clusters=clusters,
        namespace=args.namespace,
        key=args.key,
    )
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return 0

    print_human(
        items,
        server=args.server,
        app_id=app_id,
        envs=envs,
        clusters=clusters,
        namespace=args.namespace,
        keyword=keyword,
        key=args.key,
        mask=not args.no_mask,
        value_width=args.value_width,
        limit=args.limit,
    )
    return 0


def run_project(args: argparse.Namespace) -> int:
    info = inspect_project(args.project_dir)
    if args.inspect_only:
        print_project_info(info)
        return 0
    if not info.app_id:
        print_project_info(info)
        print("\nerror: no app.id found in project config files", file=sys.stderr)
        return 1

    envs = parse_csv_or_json_list(args.env) or ["dev"]
    clusters = parse_csv_or_json_list(args.cluster)
    keyword = args.keyword if args.keyword is not None else ("" if args.key else info.app_id)

    payload = call_apollo_search(
        server=args.server,
        config_path=args.config,
        keyword=keyword,
        envs=envs,
        clusters=clusters,
        key=args.key,
        search_type=args.search_type,
        timeout_ms=args.timeout,
    )
    if args.raw:
        print_project_info(info)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    items = filter_items(
        extract_items(payload),
        app_id=info.app_id,
        envs=envs,
        clusters=clusters,
        namespace=args.namespace,
        key=args.key,
    )
    if args.json:
        print(json.dumps(
            {
                "project": {
                    "app_id": info.app_id,
                    "apollo_meta": info.meta,
                    "namespaces": info.namespaces,
                    "config_files": [str(path) for path in info.config_files],
                },
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        ))
        return 0

    print_project_info(info)
    print()
    print_human(
        items,
        server=args.server,
        app_id=info.app_id,
        envs=envs,
        clusters=clusters,
        namespace=args.namespace,
        keyword=keyword,
        key=args.key,
        mask=not args.no_mask,
        value_width=args.value_width,
        limit=args.limit,
    )
    return 0


def run_client(args: argparse.Namespace) -> int:
    info = inspect_project(args.project_dir)
    app_id = args.app_id or info.app_id
    meta = args.meta or info.meta
    namespaces = parse_csv_or_json_list(args.namespaces) or info.namespaces or ["application"]
    cluster = args.cluster

    if not app_id:
        print_project_info(info)
        print("\nerror: no app.id found; pass --app-id", file=sys.stderr)
        return 1
    if not meta:
        print_project_info(info)
        print("\nerror: no apollo.meta found; pass --meta", file=sys.stderr)
        return 1

    namespace_payloads = [
        fetch_apollo_namespace(
            meta=meta,
            app_id=app_id,
            cluster=cluster,
            namespace=namespace,
            ip=args.ip,
            timeout_s=args.timeout,
        )
        for namespace in namespaces
    ]
    items: list[dict[str, Any]] = []
    for payload in namespace_payloads:
        items.extend(config_items_from_namespace(payload, args.env))
    if args.namespace:
        items = filter_items(items, namespace=args.namespace)
    if args.key:
        items = filter_items(items, key=args.key)

    if args.json:
        payload = {
            "project": {
                "app_id": app_id,
                "apollo_meta": meta,
                "env": args.env,
                "cluster": cluster,
                "namespaces": namespaces,
                "config_files": [str(path) for path in info.config_files],
            },
            "namespaces": [
                {
                    "namespace": payload.get("namespaceName"),
                    "releaseKey": payload.get("releaseKey"),
                    "missing": bool(payload.get("missing")),
                    "configurations": {
                        str(key): mask_value(str(key), "" if value is None else str(value), not args.no_mask)
                        for key, value in (payload.get("configurations") or {}).items()
                    },
                }
                for payload in namespace_payloads
            ],
        }
        if args.merged:
            payload["merged"] = {
                key: mask_value(key, value, not args.no_mask)
                for key, value in merge_namespace_config(namespace_payloads).items()
            }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print("Apollo client config fetch")
    print(f"  app_id: {app_id}")
    print(f"  env: {args.env}")
    print(f"  cluster: {cluster}")
    print(f"  apollo_meta: {meta}")
    print(f"  namespaces: {', '.join(namespaces)}")
    print(f"  config_files: {', '.join(str(path) for path in info.config_files) if info.config_files else '-'}")
    print(f"  items: {len(items)}")

    if args.merged:
        merged = merge_namespace_config(namespace_payloads)
        merged_items = [
            {
                "app_id": app_id,
                "config_appid": app_id,
                "key": key,
                "value": value,
                "cluster": cluster,
                "namespace": "<merged>",
                "env": args.env,
            }
            for key, value in merged.items()
        ]
        print_human(
            merged_items,
            server="apollo-configservice",
            app_id=app_id,
            envs=[args.env],
            clusters=[cluster],
            namespace="<merged>",
            keyword="-",
            key=args.key,
            mask=not args.no_mask,
            value_width=args.value_width,
            limit=args.limit,
        )
        return 0

    print_human(
        items,
        server="apollo-configservice",
        app_id=app_id,
        envs=[args.env],
        clusters=[cluster],
        namespace=args.namespace,
        keyword="-",
        key=args.key,
        mask=not args.no_mask,
        value_width=args.value_width,
        limit=args.limit,
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read-only Apollo config query helper")
    subparsers = parser.add_subparsers(dest="command", required=True)

    query = subparsers.add_parser("query", help="Query Apollo directly from appId/project/key/keyword")
    query.add_argument("--app-id", help="Apollo app id used for local filtering")
    query.add_argument("--project", help="Project/service name used as keyword fallback")
    add_common_query_args(query)
    query.set_defaults(func=run_query)

    project = subparsers.add_parser("project", help="Detect app.id from a project directory then query Apollo")
    project.add_argument("project_dir", nargs="?", default=".", help="Project directory. Default: current directory")
    project.add_argument("--inspect-only", action="store_true", help="Only detect app.id/namespaces; do not query Apollo")
    add_common_query_args(project)
    project.set_defaults(func=run_project)

    client = subparsers.add_parser(
        "client",
        help="Fetch config the way Apollo Java client does: app.id + meta + bootstrap namespaces",
    )
    client.add_argument("project_dir", nargs="?", default=".", help="Project directory. Default: current directory")
    client.add_argument("--app-id", help="Override detected app.id")
    client.add_argument("--meta", help="Override detected apollo.meta")
    client.add_argument("--env", default="dev", help="Environment label. Default: dev")
    client.add_argument("--cluster", default="default", help="Apollo cluster. Default: default")
    client.add_argument("--namespaces", help="Namespace list, comma-separated or JSON. Defaults to bootstrap namespaces")
    client.add_argument("--namespace", help="Filter one namespace after fetching")
    client.add_argument("--key", help="Filter one exact key after fetching")
    client.add_argument("--ip", default="127.0.0.1", help="Client ip passed to Apollo config service")
    client.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds")
    client.add_argument("--json", action="store_true", help="Print namespace payloads as JSON")
    client.add_argument("--merged", action="store_true", help="Print merged effective config; earlier namespaces win")
    client.add_argument("--no-mask", action="store_true", help="Do not mask sensitive-looking values")
    client.add_argument("--value-width", type=int, default=160, help="Truncate displayed values to this width")
    client.add_argument("--limit", type=int, default=80, help="Max human rows to print. 0 means no limit")
    client.set_defaults(func=run_client)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
