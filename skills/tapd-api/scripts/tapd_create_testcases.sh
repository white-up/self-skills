#!/bin/bash
# 批量创建测试用例
# 用法: tapd_create_testcases.sh <workspace_id> <json_file>
# JSON 文件格式: [{"name":"用例1","precondition":"前置条件","steps":"步骤","expectation":"预期结果"},...]
# 示例: tapd_create_testcases.sh 123456 testcases.json

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TAPD_BASE_URL="${TAPD_BASE_URL:-https://api.tapd.cn}"

source "$SCRIPT_DIR/tapd_auth.sh"

if [[ $# -lt 2 ]]; then
    echo "用法: $0 <workspace_id> <json_file>" >&2
    echo "JSON 文件格式:" >&2
    echo '[' >&2
    echo '  {"name":"用例1","precondition":"前置条件","steps":"步骤","expectation":"预期结果","priority":"High"},' >&2
    echo '  {"name":"用例2",...}' >&2
    echo ']' >&2
    exit 1
fi

WORKSPACE_ID="$1"
JSON_FILE="$2"

if [[ ! -f "$JSON_FILE" ]]; then
    echo "错误: 文件 '$JSON_FILE' 不存在" >&2
    exit 1
fi

AUTH_HEADER="$(tapd_build_auth_header)"

# 读取 JSON 并添加 workspace_id
JSON_DATA=$(jq --arg wid "$WORKSPACE_ID" 'map(. + {workspace_id: $wid})' "$JSON_FILE")

curl -s -X POST "${TAPD_BASE_URL}/tcases/batch_save" \
    -H "$AUTH_HEADER" \
    -H "Content-Type: application/json" \
    -d "$JSON_DATA" | jq '.'
