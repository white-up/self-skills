#!/bin/bash
# 获取需求列表
# 用法: tapd_stories.sh <workspace_id> [参数...] [--token TOKEN]
# 示例: tapd_stories.sh 123456 status=open limit=20 --token YOUR_TOKEN

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> [参数...] [--token TOKEN]" >&2
    echo "" >&2
    echo "常用参数:" >&2
    echo "  id=需求ID           - 指定需求ID，支持逗号分隔多个" >&2
    echo "  name=关键词         - 标题模糊搜索" >&2
    echo "  status=状态         - 状态过滤" >&2
    echo "  owner=处理人        - 处理人过滤" >&2
    echo "  iteration_id=迭代ID - 迭代过滤" >&2
    echo "  priority=优先级     - 优先级过滤 (High/Middle/Low)" >&2
    echo "  limit=N            - 返回数量，默认10" >&2
    echo "  page=N             - 页码，默认1" >&2
    echo "  fields=字段列表    - 返回字段，逗号分隔" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    echo "  $0 123456 status=open limit=20" >&2
    echo "  $0 123456 owner=张三 --token YOUR_TOKEN" >&2
    exit 1
fi

WORKSPACE_ID="$1"
shift

"$SCRIPT_DIR/tapd_request.sh" GET "/stories" "workspace_id=$WORKSPACE_ID" "$@"