#!/bin/bash
# 获取任务列表
# 用法: tapd_tasks.sh <workspace_id> [参数...] [--token TOKEN]
# 示例: tapd_tasks.sh 123456 status=progressing limit=20 --token YOUR_TOKEN

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> [参数...] [--token TOKEN]" >&2
    echo "" >&2
    echo "常用参数:" >&2
    echo "  id=任务ID          - 指定任务ID" >&2
    echo "  name=关键词        - 标题模糊搜索" >&2
    echo "  status=状态        - open(未开始)/progressing(进行中)/done(已完成)" >&2
    echo "  owner=处理人       - 处理人过滤" >&2
    echo "  iteration_id=迭代ID - 迭代过滤" >&2
    echo "  limit=N            - 返回数量" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    echo "  $0 123456 status=progressing" >&2
    exit 1
fi

WORKSPACE_ID="$1"
shift

"$SCRIPT_DIR/tapd_request.sh" GET "/tasks" "workspace_id=$WORKSPACE_ID" "$@"