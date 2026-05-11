#!/bin/bash
# TAPD API 核心请求脚本
# 用法: tapd_request.sh <METHOD> <ENDPOINT> [PARAMS...]
# 认证: 优先使用 --token，其次自动探测 TAPD_ACCESS_TOKEN / TAPD_TOKEN / TAPD_PERSONAL_ACCESS_TOKEN，
#       也支持 TAPD_API_USER + TAPD_API_PASSWORD
# 示例:
#   tapd_request.sh GET /stories workspace_id=123456 limit=10
#   tapd_request.sh GET /stories workspace_id=123456 --token YOUR_TOKEN
# 对于大段描述，可以通过标准输入传递参数，格式: key=value，一行一个参数
# 示例:
#   echo "description=$(cat file.md)" | tapd_request.sh POST /stories workspace_id=123 name=xxx

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TAPD_BASE_URL="${TAPD_BASE_URL:-https://api.tapd.cn}"
TOKEN=""

source "$SCRIPT_DIR/tapd_auth.sh"

print_usage() {
    cat >&2 <<'EOF'
用法: tapd_request.sh <METHOD> <ENDPOINT> [参数...] [--token TOKEN]

认证:
  优先使用 --token
  否则自动尝试 TAPD_ACCESS_TOKEN / TAPD_TOKEN / TAPD_PERSONAL_ACCESS_TOKEN
  再尝试 TAPD_API_USER + TAPD_API_PASSWORD
  仍未命中时，可执行: scripts/tapd_auth.sh doctor

示例:
  tapd_request.sh GET /stories workspace_id=123456 limit=10
  tapd_request.sh GET /stories workspace_id=123456 --token YOUR_TOKEN
  echo "description=$(cat file.md)" | tapd_request.sh POST /stories workspace_id=123 name=xxx
EOF
}

# 解析参数
PARAMS=()
while [[ $# -gt 0 ]]; do
    case "$1" in
        --help|-h)
            print_usage
            exit 0
            ;;
        --token)
            TOKEN="$2"
            shift 2
            ;;
        *)
            PARAMS+=("$1")
            shift
            ;;
    esac
done

# 检查认证
AUTH_HEADER="$(tapd_build_auth_header "$TOKEN")"

# 检查参数
if [[ ${#PARAMS[@]} -lt 2 ]]; then
    print_usage
    exit 1
fi

METHOD="${PARAMS[0]}"
ENDPOINT="${PARAMS[1]}"
shift_params=("${PARAMS[@]:2}")

# 短 ID 自动补全逻辑
# TAPD 长 ID 格式: 114820002300 + 短ID（如 1080409 → 1148200023001080409）
# 短ID判定：数字且长度 <= 9 位
TAPD_ID_PREFIX="114820002300"
new_params=()
for param in "${shift_params[@]}"; do
    if [[ "$param" =~ ^id=([0-9,]+)$ ]]; then
        ids="${BASH_REMATCH[1]}"
        converted_ids=""
        IFS=',' read -ra id_array <<< "$ids"
        for id in "${id_array[@]}"; do
            if [[ ${#id} -le 9 ]]; then
                # 短 ID，需要补全
                converted_ids="${converted_ids}${TAPD_ID_PREFIX}${id},"
            else
                # 已经是长 ID，保持不变
                converted_ids="${converted_ids}${id},"
            fi
        done
        # 移除末尾逗号
        converted_ids="${converted_ids%,}"
        new_params+=("id=$converted_ids")
    else
        new_params+=("$param")
    fi
done
shift_params=("${new_params[@]}")

# 如果标准输入有数据（管道输入），读取额外参数
if [[ ! -t 0 ]]; then
    while read -r line; do
        if [[ -n "$line" ]]; then
            shift_params+=("$line")
        fi
    done
fi

# 如果环境变量 DESCRIPTION_CONTENT 存在，覆盖description参数
# 用于传递大段多行内容，避开命令行长度限制
if [[ -n "$DESCRIPTION_CONTENT" ]]; then
    # 查找并移除已有的 description 参数
    new_params=()
    for param in "${shift_params[@]}"; do
        if [[ "$param" != description=* ]]; then
            new_params+=("$param")
        fi
    done
    # 添加完整的 description 参数
    new_params+=("description=$DESCRIPTION_CONTENT")
    shift_params=("${new_params[@]}")
fi

# 确保 endpoint 以 / 开头
[[ "$ENDPOINT" != /* ]] && ENDPOINT="/$ENDPOINT"

# 构建请求 URL
URL="${TAPD_BASE_URL}${ENDPOINT}"

if [[ "$METHOD" == "GET" ]]; then
    # GET 请求，参数作为 query string
    QUERY_STRING=""
    for param in "${shift_params[@]}"; do
        if [[ -n "$param" ]]; then
            if [[ -z "$QUERY_STRING" ]]; then
                QUERY_STRING="$param"
            else
                QUERY_STRING="${QUERY_STRING}&${param}"
            fi
        fi
    done
    [[ -n "$QUERY_STRING" ]] && URL="${URL}?${QUERY_STRING}"

    curl -s -X GET "$URL" \
        -H "$AUTH_HEADER" \
        -H "Content-Type: application/json"
else
    # POST 请求，参数作为 JSON body
    # 使用 Python 生成正确的JSON，避免shell转义和换行问题
    python_cmd=$(cat <<'EOF'
import json
import sys

params = {}
for param in sys.argv[1:]:
    if '=' not in param:
        continue
    key, value = param.split('=', 1)
    # 尝试转换数字
    if value.isdigit():
        params[key] = int(value)
    else:
        params[key] = value

json_str = json.dumps(params, ensure_ascii=False)
print(json_str)
EOF
)
    # 调用Python生成正确的JSON
    JSON_BODY=$(python3 -c "$python_cmd" "${shift_params[@]}")

    # 使用临时文件传递body
    TMP_FILE=$(mktemp)
    printf '%s' "$JSON_BODY" > "$TMP_FILE"

    curl -s -X POST "$URL" \
        -H "$AUTH_HEADER" \
        -H "Content-Type: application/json" \
        --data-binary "@$TMP_FILE"

    rm -f "$TMP_FILE"
fi
