#!/bin/bash
# 获取用户参与的项目列表
# 用法: tapd_projects.sh [用户昵称] [--token TOKEN]
# 示例: tapd_projects.sh --token YOUR_TOKEN

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TAPD_BASE_URL="${TAPD_BASE_URL:-https://api.tapd.cn}"

source "$SCRIPT_DIR/tapd_auth.sh"

# 解析参数
NICK=""
TOKEN=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --token)
            TOKEN="$2"
            shift 2
            ;;
        --help|-h)
            echo "用法: $0 [用户昵称] [--token TOKEN]" >&2
            echo "" >&2
            echo "示例:" >&2
            echo "  $0 --token YOUR_TOKEN" >&2
            echo "  $0 张三 --token YOUR_TOKEN" >&2
            exit 0
            ;;
        *)
            NICK="$1"
            shift
            ;;
    esac
done

AUTH_HEADER="$(tapd_build_auth_header "$TOKEN")"

# 构建 URL
if [[ -n "$NICK" ]]; then
    # URL encode
    ENCODED_NICK=$(python3 -c "import urllib.parse; print(urllib.parse.quote('$NICK'))")
    URL="${TAPD_BASE_URL}/workspaces/user_participant_projects?nick=${ENCODED_NICK}"
else
    URL="${TAPD_BASE_URL}/workspaces/user_participant_projects"
fi

curl -s -X GET "$URL" \
    -H "$AUTH_HEADER" \
    -H "Content-Type: application/json"
