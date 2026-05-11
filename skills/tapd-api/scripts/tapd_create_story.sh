#!/bin/bash
# 创建需求
# 用法: tapd_create_story.sh <workspace_id> <标题> [其他参数...]
# 用法（从文件读取描述）: DESCRIPTION_FILE=path.md tapd_create_story.sh <workspace_id> <标题> [其他参数...]
# 示例: tapd_create_story.sh 123456 "新功能需求" owner=张三 priority=High
# 示例（文件）: DESCRIPTION_FILE=需求.md tapd_create_story.sh 123456 "新功能需求" owner=张三

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 2 ]]; then
    echo "用法: $0 <workspace_id> <标题> [参数...]" >&2
    echo "常用参数:" >&2
    echo "  description=描述     - 需求描述" >&2
    echo "  DESCRIPTION_FILE=文件 - 从文件读取需求描述（环境变量）" >&2
    echo "  owner=处理人         - 处理人昵称" >&2
    echo "  priority=优先级      - High/Middle/Low/Nice To Have" >&2
    echo "  iteration_id=迭代ID  - 关联迭代" >&2
    echo "  category_id=分类ID   - 需求分类" >&2
    echo "  workitem_type_id=类型ID - 需求类型ID" >&2
    exit 1
fi

WORKSPACE_ID="$1"
NAME="$2"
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

"$SCRIPT_DIR/tapd_request.sh" POST "/stories" "workspace_id=$WORKSPACE_ID" "name=$NAME" "$@" | jq '.'