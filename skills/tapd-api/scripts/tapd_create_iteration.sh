#!/bin/bash
# 创建迭代
# 用法: tapd_create_iteration.sh <workspace_id> <名称> <开始日期> <结束日期> [创建人]
# 示例: tapd_create_iteration.sh 123456 "Sprint 1" 2024-01-01 2024-01-15 张三

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 4 ]]; then
    echo "用法: $0 <workspace_id> <名称> <开始日期> <结束日期> [创建人]" >&2
    echo "日期格式: YYYY-MM-DD" >&2
    exit 1
fi

WORKSPACE_ID="$1"
NAME="$2"
START_DATE="$3"
END_DATE="$4"
CREATOR="${5:-}"

if [[ -n "$CREATOR" ]]; then
    "$SCRIPT_DIR/tapd_request.sh" POST "/iterations" "workspace_id=$WORKSPACE_ID" "name=$NAME" "startdate=$START_DATE" "enddate=$END_DATE" "creator=$CREATOR" | jq '.'
else
    "$SCRIPT_DIR/tapd_request.sh" POST "/iterations" "workspace_id=$WORKSPACE_ID" "name=$NAME" "startdate=$START_DATE" "enddate=$END_DATE" | jq '.'
fi