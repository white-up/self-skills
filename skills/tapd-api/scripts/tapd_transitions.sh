#!/bin/bash
# 获取工作流状态流转
# 用法: tapd_transitions.sh <workspace_id> <system> [workitem_type_id] [--token TOKEN]
# system: story(需求) 或 bug(缺陷)
# 示例: tapd_transitions.sh 123456 story

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> <system> [workitem_type_id] [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 获取工作流中所有可用的状态流转路径" >&2
    echo "      用于了解从一个状态可以流转到哪些状态" >&2
    echo "" >&2
    echo "参数说明:" >&2
    echo "  system          - story(需求) 或 bug(缺陷)" >&2
    echo "  workitem_type_id - 需求类别ID（可选）" >&2
    echo "" >&2
    echo "返回信息包括:" >&2
    echo "  - 当前状态" >&2
    echo "  - 可流转到的目标状态列表" >&2
    echo "  - 流转需要的条件" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  # 获取需求的状态流转" >&2
    echo "  $0 123456 story" >&2
    echo "" >&2
    echo "  # 获取缺陷的状态流转" >&2
    echo "  $0 123456 bug" >&2
    exit 1
fi

WORKSPACE_ID="$1"
SYSTEM="$2"
shift 2

if [[ -n "$1" ]] && [[ ! "$1" =~ ^-- ]]; then
    WORKITEM_TYPE_ID="$1"
    shift
    "$SCRIPT_DIR/tapd_request.sh" GET "/workflows/all_transitions" \
        "workspace_id=$WORKSPACE_ID" \
        "system=$SYSTEM" \
        "workitem_type_id=$WORKITEM_TYPE_ID" \
        "$@" | jq '.'
else
    "$SCRIPT_DIR/tapd_request.sh" GET "/workflows/all_transitions" \
        "workspace_id=$WORKSPACE_ID" \
        "system=$SYSTEM" \
        "$@" | jq '.'
fi