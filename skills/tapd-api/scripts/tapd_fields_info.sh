#!/bin/bash
# 获取字段及候选值
# 用法: tapd_fields_info.sh <workspace_id> [--token TOKEN]
# 示例: tapd_fields_info.sh 123456

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 获取需求字段及其可选值列表" >&2
    echo "      用于了解状态、优先级等字段的可选值" >&2
    echo "" >&2
    echo "返回信息包括:" >&2
    echo "  - 字段名称（中英文）" >&2
    echo "  - 字段类型" >&2
    echo "  - 可选值列表（如状态值、优先级值等）" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456" >&2
    exit 1
fi

WORKSPACE_ID="$1"
shift

"$SCRIPT_DIR/tapd_request.sh" GET "/stories/get_fields_info" "workspace_id=$WORKSPACE_ID" "$@" | jq '.'