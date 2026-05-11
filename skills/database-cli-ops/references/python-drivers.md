# Python Driver Notes

## Driver choices

Use Python drivers, not local database CLI tools.

- `mysql`: use `PyMySQL`.
- `oceanbase-mysql`: use `PyMySQL`. OceanBase official docs for Python 3.x recommend PyMySQL for MySQL-compatible access and show `pymysql.connect(host=..., port=2881, user=..., passwd=..., db=...)`.
- `oceanbase-oracle`: use `JayDeBeApi` plus OceanBase Connector/J. OceanBase official docs for Oracle mode describe installing `JayDeBeApi`, placing the OceanBase Connector/J JAR locally, and connecting with a `jdbc:oceanbase://host:port` URL. Use the driver class from the environment configuration, such as `com.oceanbase.jdbc.Driver` or older Connector/J class names like `com.alipay.oceanbase.jdbc.Driver`.

Official references:

- OceanBase compatibility modes: https://en.oceanbase.com/docs/common-oceanbase-database-10000000001228532
- OceanBase MySQL-mode Python apps: https://en.oceanbase.com/docs/enterprise-oceanbase-database-en-10000000000829138
- OceanBase Oracle-mode Python apps: https://en.oceanbase.com/docs/enterprise-oceanbase-database-en-10000000000829144

## Dependencies

Prefer environment discovery before manual installation:

```bash
DB_PY=$(python3 <skill>/scripts/setup_env.py --engine all)
```

`setup_env.py` reuses the current Python when dependencies are already installed. Otherwise it creates or reuses `${CODEX_HOME:-$HOME/.codex}/database-cli-ops/venv`.

Install only what the target profile needs when setting up manually:

```bash
python3 -m pip install PyMySQL
python3 -m pip install JayDeBeApi JPype1
```

For `oceanbase-oracle`, Java and the OceanBase Connector/J JAR are also required. The bundled JAR lives in `assets/oceanbase-client-2.4.11.jar`; save that relative path in the profile with `--jdbc-jar` when it matches the target environment. Relative `--jdbc-jar` paths are resolved from the skill root.

## Connection sources

Operation scripts support two connection sources:

- Saved CSV profile with `--profile <name>`.
- Direct connection arguments with `--engine`, `--host`, `--username`, `--password`, and optional `--port`, `--database`, `--jdbc-url`, `--jdbc-driver`, `--jdbc-jar`, `--connect-args-json`.

Use direct arguments for one-off credentials. Do not persist them unless the user explicitly asks to add a profile.

For `oceanbase-oracle`, `--host` is optional if `--jdbc-url` is a complete URL, including load-balance URLs such as `jdbc:oceanbase:loadbalance://...`.

## Profile fields

CSV columns:

```text
name,engine,host,port,database_name,username,password,jdbc_url,jdbc_driver,jdbc_jar,connect_args_json,notes,created_at,updated_at
```

Use `connect_args_json` for non-secret driver options only. Never put passwords in it.

## Placeholder convention

All scripts accept `?` placeholders in user-facing SQL fragments and params from `--params-json`. The common library converts `?` to `%s` for PyMySQL engines and leaves `?` unchanged for JayDeBeApi/JDBC.

## Identifier handling

Action scripts validate table and column identifiers before building SQL. MySQL-compatible engines quote identifiers with backticks. Oracle-compatible mode uppercases unquoted identifiers to match typical Oracle semantics.
