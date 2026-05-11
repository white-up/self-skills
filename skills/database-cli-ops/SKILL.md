---
name: database-cli-ops
description: Manage reusable database connection profiles or use user-provided direct connection arguments to operate MySQL, OceanBase MySQL-mode, and OceanBase Oracle-mode databases through Python scripts. Use when Codex needs to list/add/update/remove saved database connections; perform data CRUD; create/read/update/delete table structures; or execute direct SQL against MySQL, OceanBase MySQL-compatible tenants, or OceanBase Oracle-compatible tenants without relying on local database CLI tools.
---

# Database Python Ops

## Purpose

Operate MySQL and OceanBase databases through Python scripts using either saved CSV profiles or direct connection arguments provided by the user.

Use the bundled scripts first instead of hand-writing database code. They centralize connection handling, keep secrets out of shell history, validate identifiers for generated CRUD SQL, apply confirmation prompts for table-structure inspection/modification/deletion, and make profile reuse consistent.

## Environment Setup

Before running database operation scripts, discover or prepare a Python runtime:

```bash
DB_PY=$(python3 <skill>/scripts/setup_env.py --engine all)
```

`setup_env.py` first checks the current Python environment. If the required modules already exist, it prints that Python path. If dependencies are missing, it creates or reuses `${CODEX_HOME:-$HOME/.codex}/database-cli-ops/venv` and installs only the required packages.

For a narrower setup:

```bash
DB_PY=$(python3 <skill>/scripts/setup_env.py --engine mysql)
DB_PY=$(python3 <skill>/scripts/setup_env.py --engine oceanbase-oracle)
```

Then run scripts with `$DB_PY`:

```bash
$DB_PY <skill>/scripts/execute_sql.py --profile dev-mysql --sql 'select 1'
```

For `oceanbase-oracle`, Java must also be available on `PATH`, and a Connector/J JAR path must be provided with `--jdbc-jar` or saved in the profile.

## Profile Store

The profile table lives in a local CSV file at:

```bash
${CODEX_HOME:-$HOME/.codex}/database-cli-ops/connections.csv
```

Use `scripts/db_profiles.py` to manage it. Do not commit this CSV or copy passwords into project files. Set `DATABASE_CLI_OPS_CSV` to use a different profile file.

Supported engines:

```text
mysql
oceanbase-mysql
oceanbase-oracle
```

Profile commands:

```bash
# Show store path and create it if missing
$DB_PY <skill>/scripts/db_profiles.py path
$DB_PY <skill>/scripts/db_profiles.py init

# List saved connections with masked passwords
$DB_PY <skill>/scripts/db_profiles.py list
$DB_PY <skill>/scripts/db_profiles.py show <profile-name>

# Add a MySQL profile
$DB_PY <skill>/scripts/db_profiles.py add dev-mysql \
  --engine mysql \
  --host 127.0.0.1 \
  --port 3306 \
  --database app \
  --username app_user \
  --password 'secret'

# Add an OceanBase MySQL-mode profile. Usernames often look like user@tenant#cluster.
$DB_PY <skill>/scripts/db_profiles.py add ob-mysql-dev \
  --engine oceanbase-mysql \
  --host 127.0.0.1 \
  --port 2881 \
  --database tenant_db \
  --username 'user@tenant#cluster' \
  --password 'secret'

# Add an OceanBase Oracle-mode profile. Requires OceanBase Connector/J.
$DB_PY <skill>/scripts/db_profiles.py add ob-oracle-dev \
  --engine oceanbase-oracle \
  --host 127.0.0.1 \
  --port 2881 \
  --database tenant_db \
  --username 'user@tenant#cluster' \
  --password 'secret' \
  --jdbc-url 'jdbc:oceanbase://127.0.0.1:2881/tenant_db' \
  --jdbc-jar 'assets/oceanbase-client-2.4.11.jar'
```

## Connection Sources

Database operation scripts accept either a saved CSV profile or direct connection arguments.

Use a saved profile when the connection is reused:

```bash
$DB_PY <skill>/scripts/data_read.py --profile dev-mysql --table users --limit 20
```

Use direct connection arguments when the user provides one-off credentials and does not want to save them:

```bash
$DB_PY <skill>/scripts/data_read.py \
  --engine mysql \
  --host 127.0.0.1 \
  --port 3306 \
  --database app \
  --username app_user \
  --password 'secret' \
  --table users \
  --limit 20
```

Direct OceanBase Oracle-mode operations can also pass `--jdbc-url`, `--jdbc-driver`, and `--jdbc-jar`. Never save direct credentials unless the user asks to add a profile.

For `oceanbase-oracle`, `--host` can be omitted when a complete `--jdbc-url` is provided, such as OceanBase load-balance URLs that already contain all addresses.

## Driver Requirements

- `mysql` and `oceanbase-mysql`: require `PyMySQL`.
- `oceanbase-oracle`: requires `JayDeBeApi`, Java, and the OceanBase Connector/J JAR path in `jdbc_jar`. Prefer the bundled asset `assets/oceanbase-client-2.4.11.jar` when it matches the target environment; relative `--jdbc-jar` paths are resolved from the skill root.

Read `references/python-drivers.md` when dependency, JDBC, or OceanBase compatibility details are needed.

## Data CRUD Scripts

Each data action has its own script:

```bash
# Create data: INSERT one row
$DB_PY <skill>/scripts/data_create.py --profile dev-mysql --table users --values-json '{"id":1,"name":"Ada"}'

# Read data: SELECT rows. Use ? placeholders and JSON params.
$DB_PY <skill>/scripts/data_read.py --profile dev-mysql --table users --columns id,name --where 'id = ?' --params-json '[1]' --limit 20

# Update data: UPDATE rows matching WHERE
$DB_PY <skill>/scripts/data_update.py --profile dev-mysql --table users --values-json '{"name":"Grace"}' --where 'id = ?' --params-json '[1]'

# Delete data: DELETE rows matching WHERE
$DB_PY <skill>/scripts/data_delete.py --profile dev-mysql --table users --where 'id = ?' --params-json '[1]'
```

## Table Structure Scripts

Each table-structure action has its own script:

```bash
# Create table structure
$DB_PY <skill>/scripts/table_create.py --profile dev-mysql --table users --columns-json '[{"name":"id","type":"INT","constraints":"PRIMARY KEY"},{"name":"name","type":"VARCHAR(80)"}]'

# Read table structure. Requires confirmation unless --yes is passed.
$DB_PY <skill>/scripts/table_read.py --profile dev-mysql --table users --yes

# Update table structure. Requires confirmation unless --yes is passed.
$DB_PY <skill>/scripts/table_update.py --profile dev-mysql --table users --add-column email --column-type 'VARCHAR(255)' --yes

# Delete table structure. Requires confirmation unless --yes is passed.
$DB_PY <skill>/scripts/table_delete.py --profile dev-mysql --table users --yes
```

Important: table-structure read, update, and delete intentionally require user confirmation. Use `--yes` only when the user has already clearly authorized the exact operation.

## Direct SQL

Use `execute_sql.py` when CRUD scripts are too limited or the user needs a complex operation.

```bash
# Read-only direct SQL
$DB_PY <skill>/scripts/execute_sql.py --profile dev-mysql --sql 'select count(*) as n from users'

# Direct SQL with params
$DB_PY <skill>/scripts/execute_sql.py --profile dev-mysql --sql 'select * from users where id = ?' --params-json '[1]'

# Non-read SQL requires confirmation unless --yes is passed
$DB_PY <skill>/scripts/execute_sql.py --profile dev-mysql --sql 'create index idx_users_name on users(name)' --yes
```

## Safety Rules

- Never invent credentials. If the user did not provide direct connection arguments and no profile exists, ask for the missing connection details.
- Treat saved profiles as secrets. Do not paste revealed passwords into chat, logs, docs, or repository files.
- Prefer action scripts over direct SQL for ordinary CRUD and table work.
- For table-structure read/update/delete, require explicit user confirmation or `--yes` after exact authorization.
- For production-like names (`prod`, `production`, `prd`, `master`, `main`) be extra conservative: inspect first, show planned SQL, and execute writes only when the user clearly asked for that specific change.
- Prefer narrow reads with `--limit` and parameterized `?` placeholders.
- Use `--params-json` for values instead of string-concatenating user input into SQL.
