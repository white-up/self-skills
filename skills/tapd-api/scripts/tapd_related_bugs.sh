#!/bin/bash
# 获取需求关联的缺陷
# 用法: tapd_related_bugs.sh <workspace_id> <story_id> [--token TOKEN]
# 示例: tapd_related_bugs.sh 123456 1123456789001

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> <story_id> [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 获取指定需求关联的所有缺陷" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456 1123456789001" >&2
    exit 1
fi

WORKSPACE_ID="$1"
STORY_ID="$2"
shift 2

"$SCRIPT_DIR/tapd_request.sh" GET "/stories/get_related_bugs" "workspace_id=$WORKSPACE_ID" "story_id=$STORY_ID" "$@"