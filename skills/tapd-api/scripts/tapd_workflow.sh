#!/bin/bash
# 获取需求/缺陷的工作流状态
# 用法: tapd_workflow.sh <workspace_id> <system> [workitem_type_id]
# system: story 或 bug
# 示例: tapd_workflow.sh 123456 story

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> <system> [workitem_type_id]" >&2
    echo "" >&2
    echo "说明: 获取需求或缺陷的工作流状态映射" >&2
    echo "system: story(需求) 或 bug(缺陷)" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456 story" >&2
    echo "  $0 123456 story 1148200023001000096" >&2
    exit 0
fi

if [[ $# -lt 2 ]]; then
    echo "用法: $0 <workspace_id> <system> [workitem_type_id]" >&2
    echo "" >&2
    echo "说明: 获取需求或缺陷的工作流状态映射" >&2
    echo "system: story(需求) 或 bug(缺陷)" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456 story" >&2
    echo "  $0 123456 story 1148200023001000096" >&2
    exit 1
fi

WORKSPACE_ID="$1"
SYSTEM="$2"
shift 2

if [[ -n "$1" ]]; then
    "$SCRIPT_DIR/tapd_request.sh" GET "/workflows/status_map" "workspace_id=$WORKSPACE_ID" "system=$SYSTEM" "workitem_type_id=$1" | jq '.'
else
    "$SCRIPT_DIR/tapd_request.sh" GET "/workflows/status_map" "workspace_id=$WORKSPACE_ID" "system=$SYSTEM" | jq '.'
fi
