#!/bin/bash
# 创建实体关联关系
# 用法: tapd_add_relation.sh <workspace_id> <source_type> <source_id> <target_type> <target_id> [--token TOKEN]
# source_type/target_type: story, bug, task, tcase, wiki
# 示例: tapd_add_relation.sh 123456 story 1123456789001 bug 1123456789002

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 5 ]] || [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <workspace_id> <source_type> <source_id> <target_type> <target_id> [--token TOKEN]" >&2
    echo "" >&2
    echo "说明: 创建两个实体之间的关联关系" >&2
    echo "" >&2
    echo "实体类型 (source_type/target_type):" >&2
    echo "  story  - 需求" >&2
    echo "  bug    - 缺陷" >&2
    echo "  task   - 任务" >&2
    echo "  tcase  - 测试用例" >&2
    echo "  wiki   - Wiki文档" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  # 将缺陷关联到需求" >&2
    echo "  $0 123456 story 1123456789001 bug 1123456789002" >&2
    echo "" >&2
    echo "  # 将测试用例关联到需求" >&2
    echo "  $0 123456 story 1123456789001 tcase 1123456789003" >&2
    exit 1
fi

WORKSPACE_ID="$1"
SOURCE_TYPE="$2"
SOURCE_ID="$3"
TARGET_TYPE="$4"
TARGET_ID="$5"
shift 5

"$SCRIPT_DIR/tapd_request.sh" POST "/relations" \
    "workspace_id=$WORKSPACE_ID" \
    "source_type=$SOURCE_TYPE" \
    "source_id=$SOURCE_ID" \
    "target_type=$TARGET_TYPE" \
    "target_id=$TARGET_ID" \
    "$@" | jq '.'