#!/bin/bash
# 获取图片下载链接
# 用法: tapd_image.sh <workspace_id> <image_path> [--token TOKEN]
# image_path: 图片在 TAPD 中的路径，如 /tfl/captures/2024-01/tapd_xxx.png
# 示例: tapd_image.sh 123456 "/tfl/captures/2024-01/tapd_67459320_base64_123.png"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> <image_path> [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 获取 TAPD 中图片的临时下载链接" >&2
    echo "      链接有效期约 300 秒" >&2
    echo "" >&2
    echo "image_path 格式示例:" >&2
    echo "  /tfl/captures/2024-01/tapd_67459320_base64_1234567890.png" >&2
    echo "  /tfl/captures/2024-01/tapd_67459320_png_1234567890.png" >&2
    echo "" >&2
    echo "图片路径来源:" >&2
    echo "  从需求/缺陷的 description 字段中提取" >&2
    echo "  格式为: https://file.tapd.cn/tfl/captures/..." >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 123456 '/tfl/captures/2024-01/tapd_67459320_base64_123.png'" >&2
    exit 1
fi

WORKSPACE_ID="$1"
IMAGE_PATH="$2"
shift 2

"$SCRIPT_DIR/tapd_request.sh" GET "/files/get_image" "workspace_id=$WORKSPACE_ID" "path=$IMAGE_PATH" "$@"