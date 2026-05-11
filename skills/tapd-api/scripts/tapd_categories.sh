#!/bin/bash
# 获取需求类别
# 用法: tapd_categories.sh <workspace_id> [名称]
# 示例: tapd_categories.sh 123456

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> [名称]" >&2
    echo "" >&2
    echo "说明: 查询需求类别 / workitem types" >&2
    echo "      可传名称关键字做过滤" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    echo "  $0 123456 技术需求" >&2
    exit 0
fi

if [[ $# -lt 1 ]]; then
    echo "用法: $0 <workspace_id> [名称]" >&2
    echo "" >&2
    echo "说明: 查询需求类别 / workitem types" >&2
    echo "      可传名称关键字做过滤" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    echo "  $0 123456 技术需求" >&2
    exit 1
fi

WORKSPACE_ID="$1"
shift

if [[ -n "$1" ]]; then
    "$SCRIPT_DIR/tapd_request.sh" GET "/workitem_types" "workspace_id=$WORKSPACE_ID" "name=$1" | jq '.'
else
    "$SCRIPT_DIR/tapd_request.sh" GET "/workitem_types" "workspace_id=$WORKSPACE_ID" | jq '.'
fi
