#!/bin/bash
# 创建缺陷
# 用法: tapd_create_bug.sh <workspace_id> <标题> [其他参数...]
# 示例: tapd_create_bug.sh 123456 "登录页面报错" priority=high severity=serious current_owner=张三

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]]; then
    echo "用法: $0 <workspace_id> <标题> [参数...]" >&2
    echo "常用参数:" >&2
    echo "  description=描述      - 缺陷描述" >&2
    echo "  current_owner=处理人  - 处理人昵称" >&2
    echo "  priority=优先级       - urgent/high/medium/low/insignificant" >&2
    echo "  severity=严重程度     - fatal/serious/normal/prompt/advice" >&2
    echo "  reporter=报告人       - 报告人昵称" >&2
    echo "  iteration_id=迭代ID  - 关联迭代" >&2
    exit 1
fi

WORKSPACE_ID="$1"
TITLE="$2"
shift 2

"$SCRIPT_DIR/tapd_request.sh" POST "/bugs" "workspace_id=$WORKSPACE_ID" "title=$TITLE" "$@" | jq '.'