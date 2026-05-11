#!/bin/bash
# 获取字段中英文对照
# 用法: tapd_fields_label.sh <workspace_id> [--token TOKEN]
# 示例: tapd_fields_label.sh 123456

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 获取需求字段的中文/英文对照表" >&2
    echo "      用于了解字段含义，方便构建查询参数" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    exit 1
fi

WORKSPACE_ID="$1"
shift

"$SCRIPT_DIR/tapd_request.sh" GET "/stories/get_fields_lable" "workspace_id=$WORKSPACE_ID" "$@" | jq '.'