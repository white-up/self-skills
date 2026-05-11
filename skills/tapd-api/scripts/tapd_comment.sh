#!/bin/bash
# 添加评论
# 用法: tapd_comment.sh <workspace_id> <entry_id> <entry_type> <内容> <作者>
# entry_type: bug, bug_remark, stories, tasks
# 示例: tapd_comment.sh 123456 1123456789001 stories "这是评论内容" 张三

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 5 ]]; then
    echo "用法: $0 <workspace_id> <entry_id> <entry_type> <内容> <作者>" >&2
    echo "entry_type: bug, bug_remark, stories, tasks" >&2
    exit 1
fi

WORKSPACE_ID="$1"
ENTRY_ID="$2"
ENTRY_TYPE="$3"
CONTENT="$4"
AUTHOR="$5"

"$SCRIPT_DIR/tapd_request.sh" POST "/comments" "workspace_id=$WORKSPACE_ID" "entry_id=$ENTRY_ID" "entry_type=$ENTRY_TYPE" "description=$CONTENT" "author=$AUTHOR" | jq '.'