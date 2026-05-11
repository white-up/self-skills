#!/bin/bash
# 获取缺陷列表
# 用法: tapd_bugs.sh <workspace_id> [参数...] [--token TOKEN]
# 示例: tapd_bugs.sh 123456 status=in_progress limit=20 --token YOUR_TOKEN

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> [参数...] [--token TOKEN]" >&2
    echo "" >&2
    echo "常用参数:" >&2
    echo "  id=缺陷ID           - 指定缺陷ID" >&2
    echo "  title=关键词        - 标题模糊搜索" >&2
    echo "  status=状态         - 状态过滤" >&2
    echo "  priority=优先级     - urgent/high/medium/low/insignificant" >&2
    echo "  severity=严重程度   - fatal/serious/normal/prompt/advice" >&2
    echo "  current_owner=处理人 - 处理人过滤" >&2
    echo "  reporter=报告人     - 报告人过滤" >&2
    echo "  iteration_id=迭代ID - 迭代过滤" >&2
    echo "  limit=N            - 返回数量" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    echo "  $0 123456 status=in_progress priority=high" >&2
    exit 1
fi

WORKSPACE_ID="$1"
shift

"$SCRIPT_DIR/tapd_request.sh" GET "/bugs" "workspace_id=$WORKSPACE_ID" "$@"