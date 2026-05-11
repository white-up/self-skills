#!/bin/bash
# 获取迭代列表
# 用法: tapd_iterations.sh <workspace_id> [参数...] [--token TOKEN]
# 示例: tapd_iterations.sh 123456 status=open --token YOUR_TOKEN

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> [参数...] [--token TOKEN]" >&2
    echo "" >&2
    echo "常用参数:" >&2
    echo "  id=迭代ID     - 指定迭代ID" >&2
    echo "  name=名称     - 迭代名称搜索" >&2
    echo "  status=状态   - open(开启)/done(已关闭)" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    echo "  $0 123456 status=open" >&2
    exit 1
fi

WORKSPACE_ID="$1"
shift

"$SCRIPT_DIR/tapd_request.sh" GET "/iterations" "workspace_id=$WORKSPACE_ID" "$@"