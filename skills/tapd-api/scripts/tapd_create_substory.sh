#!/bin/bash
# 创建子需求（自动查询父需求信息并建立父子关系）
# 用法: tapd_create_substory.sh <父需求短ID> <子需求标题> [参数...]
# 示例: tapd_create_substory.sh 1080702 "子需求名称" owner=张三
# 示例: tapd_create_substory.sh 1080702 "子需求名称" type=biz owner=张三
#
# 参数说明:
#   type=tec|biz    - 需求类型，tec=技术需求(默认)，biz=业务需求
#   owner=处理人    - 处理人昵称
#   priority=优先级 - High/Middle/Low/Nice To Have
#   creator=创建人  - 创建人昵称（默认继承父需求创建人，或通过 MING_TAPD_CREATOR 设置）
#
# 其他参数会透传给创建接口，如 custom_field_XX=值

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TAPD_WEB_URL="${TAPD_WEB_URL:-https://www.tapd.cn}"

# 需求类型ID映射
TEC_TYPE_ID="1148200023001000096"  # 技术需求
BIZ_TYPE_ID="1148200023001000094"  # 业务需求

# ID前缀（用于短ID补全）
ID_PREFIX="114820002300"

# 默认工作空间（项目池）
DEFAULT_WORKSPACE_ID="48200023"

if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "用法: $0 <父需求短ID> <子需求标题> [参数...]" >&2
    echo "" >&2
    echo "参数说明:" >&2
    echo "  type=tec|biz     - 需求类型，tec=技术需求(默认)，biz=业务需求" >&2
    echo "  owner=处理人     - 处理人昵称" >&2
    echo "  priority=优先级   - High/Middle/Low/Nice To Have" >&2
    echo "  creator=创建人   - 创建人昵称（默认继承父需求创建人）" >&2
    echo "  --token TOKEN    - 可显式传入 token；不传则自动读取环境变量" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 1080702 \"子需求名称\"" >&2
    echo "  $0 1080702 \"子需求名称\" type=biz" >&2
    echo "  $0 1080702 \"子需求名称\" owner=张三 priority=High" >&2
    echo "" >&2
    echo "排障:" >&2
    echo "  scripts/tapd_auth.sh doctor" >&2
    exit 0
fi

if [[ $# -lt 2 ]]; then
    echo "用法: $0 <父需求短ID> <子需求标题> [参数...]" >&2
    echo "" >&2
    echo "参数说明:" >&2
    echo "  type=tec|biz     - 需求类型，tec=技术需求(默认)，biz=业务需求" >&2
    echo "  owner=处理人     - 处理人昵称" >&2
    echo "  priority=优先级   - High/Middle/Low/Nice To Have" >&2
    echo "  creator=创建人   - 创建人昵称（默认继承父需求创建人）" >&2
    echo "  --token TOKEN    - 可显式传入 token；不传则自动读取环境变量" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 1080702 \"子需求名称\"                              # 创建技术需求子需求" >&2
    echo "  $0 1080702 \"子需求名称\" type=biz                      # 创建业务需求子需求" >&2
    echo "  $0 1080702 \"子需求名称\" owner=张三 priority=High      # 指定处理人和优先级" >&2
    echo "" >&2
    echo "排障:" >&2
    echo "  scripts/tapd_auth.sh doctor" >&2
    exit 1
fi

# 解析必填参数
PARENT_SHORT_ID="$1"
SUB_TITLE="$2"
shift 2

# 解析可选参数
WORKITEM_TYPE_ID="$TEC_TYPE_ID"  # 默认技术需求
CREATOR=""  # 默认使用父需求的创建人
OTHER_PARAMS=()

while [[ $# -gt 0 ]]; do
    case "$1" in
        type=tec)
            WORKITEM_TYPE_ID="$TEC_TYPE_ID"
            shift
            ;;
        type=biz)
            WORKITEM_TYPE_ID="$BIZ_TYPE_ID"
            shift
            ;;
        creator=*)
            CREATOR="${1#creator=}"
            shift
            ;;
        workitem_type_id=*)
            # 允许直接指定类型ID，覆盖默认值
            WORKITEM_TYPE_ID="${1#workitem_type_id=}"
            shift
            ;;
        *)
            OTHER_PARAMS+=("$1")
            shift
            ;;
    esac
done

# 补全父需求ID
if [[ ${#PARENT_SHORT_ID} -le 9 ]]; then
    PARENT_ID="${ID_PREFIX}${PARENT_SHORT_ID}"
else
    PARENT_ID="$PARENT_SHORT_ID"
fi

echo ">>> 正在查询父需求信息..."
echo "    父需求ID: $PARENT_ID"

# 查询父需求信息（需要指定 workspace_id）
PARENT_INFO=$("$SCRIPT_DIR/tapd_request.sh" GET /stories "workspace_id=$DEFAULT_WORKSPACE_ID" "id=$PARENT_ID")

# 检查查询结果
if echo "$PARENT_INFO" | jq -e '.status != 1' > /dev/null 2>&1; then
    echo "错误: 查询父需求失败" >&2
    echo "$PARENT_INFO" | jq '.' >&2
    exit 1
fi

DATA_COUNT=$(echo "$PARENT_INFO" | jq '.data | length')
if [[ "$DATA_COUNT" == "0" ]]; then
    echo "错误: 未找到父需求 $PARENT_ID" >&2
    exit 1
fi

# 提取父需求关键字段
WORKSPACE_ID=$(echo "$PARENT_INFO" | jq -r '.data[0].Story.workspace_id')
PARENT_LEVEL=$(echo "$PARENT_INFO" | jq -r '.data[0].Story.level')
PARENT_PATH=$(echo "$PARENT_INFO" | jq -r '.data[0].Story.path')
ANCESTOR_ID=$(echo "$PARENT_INFO" | jq -r '.data[0].Story.ancestor_id')
PARENT_NAME=$(echo "$PARENT_INFO" | jq -r '.data[0].Story.name')
PARENT_CREATOR=$(echo "$PARENT_INFO" | jq -r '.data[0].Story.creator')

# 如果未指定创建人，使用父需求的创建人
if [[ -z "$CREATOR" ]]; then
    CREATOR="$PARENT_CREATOR"
fi

# 计算子需求字段
SUB_LEVEL=$((PARENT_LEVEL + 1))
SUB_PATH="${PARENT_PATH}NEW_ID:"

echo "    工作空间: $WORKSPACE_ID"
echo "    父需求: $PARENT_NAME (level=$PARENT_LEVEL)"
echo ""

# 构建创建参数
CREATE_PARAMS=(
    "workspace_id=$WORKSPACE_ID"
    "name=$SUB_TITLE"
    "creator=$CREATOR"
    "workitem_type_id=$WORKITEM_TYPE_ID"
    "parent_id=$PARENT_ID"
    "ancestor_id=$ANCESTOR_ID"
    "level=$SUB_LEVEL"
    "path=$SUB_PATH"
)

# 添加其他参数
for param in "${OTHER_PARAMS[@]}"; do
    CREATE_PARAMS+=("$param")
done

echo ">>> 正在创建子需求..."
echo "    标题: $SUB_TITLE"
echo "    类型: $([ "$WORKITEM_TYPE_ID" == "$TEC_TYPE_ID" ] && echo "技术需求" || echo "业务需求")"
echo "    层级: $SUB_LEVEL (父需求层级 $PARENT_LEVEL + 1)"

# 调用创建接口
RESULT=$("$SCRIPT_DIR/tapd_request.sh" POST /stories "${CREATE_PARAMS[@]}")

# 检查创建结果
if echo "$RESULT" | jq -e '.status == 1' > /dev/null 2>&1; then
    NEW_ID=$(echo "$RESULT" | jq -r '.data.Story.id')
    NEW_NAME=$(echo "$RESULT" | jq -r '.data.Story.name')
    NEW_LEVEL=$(echo "$RESULT" | jq -r '.data.Story.level')
    
    echo ""
    echo ">>> 创建成功！"
    echo "    子需求ID: $NEW_ID"
    echo "    子需求名称: $NEW_NAME"
    echo "    层级: $NEW_LEVEL"
    echo ""
    echo "    链接: ${TAPD_WEB_URL}/${WORKSPACE_ID}/prong/stories/view/$NEW_ID"
else
    echo "错误: 创建子需求失败" >&2
    echo "$RESULT" | jq '.' >&2
    exit 1
fi
