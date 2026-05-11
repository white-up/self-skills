#!/bin/bash
# 获取待办事项
# 用法: tapd_todo.sh <workspace_id> <type> [limit]
# type: story, bug, task
# 示例: tapd_todo.sh 123456 story 10

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TAPD_BASE_URL="${TAPD_BASE_URL:-https://api.tapd.cn}"

source "$SCRIPT_DIR/tapd_auth.sh"

if [[ $# -lt 2 ]]; then
    echo "用法: $0 <workspace_id> <type> [limit]" >&2
    echo "type: story(需求), bug(缺陷), task(任务)" >&2
    exit 1
fi

WORKSPACE_ID="$1"
TYPE="$2"
LIMIT="${3:-10}"

AUTH_HEADER="$(tapd_build_auth_header)"

case "$TYPE" in
    story|stories)
        ENDPOINT="/user_oauth/get_user_todo_story"
        ;;
    bug)
        ENDPOINT="/user_oauth/get_user_todo_bug"
        ;;
    task|tasks)
        ENDPOINT="/user_oauth/get_user_todo_task"
        ;;
    *)
        echo "错误: 不支持的类型 '$TYPE'，请使用 story/bug/task" >&2
        exit 1
        ;;
esac

curl -s -X GET "${TAPD_BASE_URL}${ENDPOINT}?workspace_id=${WORKSPACE_ID}&limit=${LIMIT}" \
    -H "$AUTH_HEADER" \
    -H "Content-Type: application/json" | jq '.'
