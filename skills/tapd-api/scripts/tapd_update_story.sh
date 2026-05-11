#!/bin/bash
# 更新需求
# 用法: tapd_update_story.sh <workspace_id> <story_id> [参数...]
# 用法（从文件读取描述）: DESCRIPTION_FILE=path.md tapd_update_story.sh <workspace_id> <story_id> [参数...]
# 示例: tapd_update_story.sh 123456 1123456789001 status=done
# 示例（文件）: DESCRIPTION_FILE=需求.md tapd_update_story.sh 123456 1123456789001 status=done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]]; then
    echo "用法: $0 <workspace_id> <story_id> [参数...]" >&2
    echo "常用参数:" >&2
    echo "  name=新标题        - 更新标题" >&2
    echo "  status=新状态     - 更新状态" >&2
    echo "  owner=处理人      - 更新处理人" >&2
    echo "  current_user=用户 - 当前操作用户(必填)" >&2
    echo "  DESCRIPTION_FILE=文件 - 从文件读取更新描述（环境变量）" >&2
    exit 1
fi

WORKSPACE_ID="$1"
STORY_ID="$2"
shift 2

# 如果设置了DESCRIPTION_FILE，读取文件内容到环境变量
if [[ -n "$DESCRIPTION_FILE" ]]; then
    if [[ -f "$DESCRIPTION_FILE" ]]; then
        export DESCRIPTION_CONTENT=$(cat "$DESCRIPTION_FILE")
    else
        echo "错误: 文件不存在 $DESCRIPTION_FILE" >&2
        exit 1
    fi
fi

"$SCRIPT_DIR/tapd_request.sh" POST "/stories" "workspace_id=$WORKSPACE_ID" "id=$STORY_ID" "$@" | jq '.'