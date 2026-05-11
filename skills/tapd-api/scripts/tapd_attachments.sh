#!/bin/bash
# 获取附件列表
# 用法: tapd_attachments.sh <workspace_id> <story_id|bug_id|task_id> [entity_type] [--token TOKEN]
# entity_type: story(默认), bug, task
# 示例: tapd_attachments.sh 123456 1123456789001 story

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> <entity_id> [entity_type] [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 获取需求/缺陷/任务的附件列表，包含下载链接" >&2
    echo "      下载链接有效期约 300 秒" >&2
    echo "" >&2
    echo "参数:" >&2
    echo "  workspace_id  - 项目ID（必填）" >&2
    echo "  entity_id     - 需求/缺陷/任务ID（必填）" >&2
    echo "  entity_type   - 实体类型: story(默认), bug, task" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456 1123456789001           # 获取需求的附件" >&2
    echo "  $0 123456 1123456789001 story    # 获取需求的附件" >&2
    echo "  $0 123456 1123456789001 bug      # 获取缺陷的附件" >&2
    echo "  $0 123456 1123456789001 task     # 获取任务的附件" >&2
    exit 1
fi

WORKSPACE_ID="$1"
ENTITY_ID="$2"
ENTITY_TYPE="${3:-story}"
shift 3

# 调用 API 获取附件列表
RESULT="$("$SCRIPT_DIR/tapd_request.sh" GET "/attachments" "workspace_id=$WORKSPACE_ID" "entry_id=$ENTITY_ID" "entry_type=$ENTITY_TYPE" "$@")"

# 输出原始结果
echo "$RESULT"

# 使用 jq 解析并获取下载链接
STATUS=$(echo "$RESULT" | jq -r '.status // 0')
if [[ "$STATUS" == "1" ]]; then
    ATTACHMENT_COUNT=$(echo "$RESULT" | jq '.data | length')

    if [[ "$ATTACHMENT_COUNT" -gt 0 ]]; then
        echo ""
        echo "=== 附件下载链接 ==="

        # 遍历每个附件
        for i in $(seq 0 $((ATTACHMENT_COUNT - 1))); do
            ATT_ID=$(echo "$RESULT" | jq -r ".data[$i].Attachment.id")
            FILENAME=$(echo "$RESULT" | jq -r ".data[$i].Attachment.filename")
            CONTENT_TYPE=$(echo "$RESULT" | jq -r ".data[$i].Attachment.content_type")

            # 获取下载链接
            DOWNLOAD_RESULT="$("$SCRIPT_DIR/tapd_request.sh" GET "/attachments/down" "workspace_id=$WORKSPACE_ID" "id=$ATT_ID" "$@")"
            DOWNLOAD_URL=$(echo "$DOWNLOAD_RESULT" | jq -r '.data.download_url // .data.Attachment.download_url // empty')

            if [[ -n "$DOWNLOAD_URL" ]]; then
                echo ""
                echo "文件: $FILENAME"
                echo "类型: $CONTENT_TYPE"
                echo "下载: $DOWNLOAD_URL"
            else
                echo ""
                echo "文件: $FILENAME"
                echo "获取下载链接失败"
            fi
        done
    fi
fi