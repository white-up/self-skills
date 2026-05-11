#!/bin/bash
# 获取单个附件的下载链接
# 用法: tapd_attachment_download.sh <workspace_id> <attachment_id> [--token TOKEN]
# 示例: tapd_attachment_download.sh 123456 1123456789001

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> <attachment_id> [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 获取单个附件的下载链接" >&2
    echo "      链接有效期约 300 秒" >&2
    echo "" >&2
    echo "参数:" >&2
    echo "  workspace_id   - 项目ID（必填）" >&2
    echo "  attachment_id  - 附件ID（必填）" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456 1123456789001" >&2
    echo "" >&2
    echo "下载命令:" >&2
    echo "  # 获取链接后可直接下载" >&2
    echo "  curl -O \"下载链接\"" >&2
    exit 1
fi

WORKSPACE_ID="$1"
ATTACHMENT_ID="$2"
shift 2

"$SCRIPT_DIR/tapd_request.sh" GET "/attachments/down" "workspace_id=$WORKSPACE_ID" "id=$ATTACHMENT_ID" "$@"