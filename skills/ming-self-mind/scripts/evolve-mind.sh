#!/bin/bash
# 心智演进脚本 - 用于添加新的启发记录
# 用法: ./evolve-mind.sh <启发标题> <触发场景> <心智规则>
# 示例: ./evolve-mind.sh "破坏性数据库操作前必须验证备份" "用户指出我直接执行了DROP TABLE" "1.先确认备份 2.先验证脚本 3.先给出回滚方案 4.获得确认"

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EVOLUTION_DIR="$(dirname "$SCRIPT_DIR")/evolution"

# 检查参数
if [[ $# -lt 3 ]]; then
    echo "用法: $0 <启发标题> <触发场景> <心智规则>" >&2
    echo "" >&2
    echo "参数:" >&2
    echo "  启发标题    - 简短描述（如：破坏性数据库操作前必须验证备份）" >&2
    echo "  触发场景    - 描述当时发生了什么" >&2
    echo "  心智规则    - 具体的检查步骤（多条用分号分隔）" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 \"破坏性数据库操作前必须验证备份\" \"用户指出我直接执行了DROP TABLE\" \"先确认备份;先验证脚本;先给出回滚方案;获得确认\"" >&2
    exit 1
fi

TITLE="$1"
SCENARIO="$2"
RULES="$3"

# 获取当前日期
DATE=$(date +%Y-%m-%d)

# 查找下一个编号
NEXT_NUM=1
while [[ -f "$EVOLUTION_DIR/insights.$(printf '%03d' $NEXT_NUM).md" ]]; do
    NEXT_NUM=$((NEXT_NUM + 1))
done
INSIGHT_NUM=$(printf '%03d' $NEXT_NUM)
INSIGHT_FILE="$EVOLUTION_DIR/insights.$INSIGHT_NUM.md"

# 解析心智规则（分号分隔转换为编号列表）
RULES_LIST=""
RULE_NUM=1
IFS=';' read -ra RULE_ARRAY <<< "$RULES"
for rule in "${RULE_ARRAY[@]}"; do
    RULES_LIST="${RULES_LIST}${RULE_NUM}. ${rule}\n"
    RULE_NUM=$((RULE_NUM + 1))
done

# 创建启发文件
cat > "$INSIGHT_FILE" << EOF
# Insight #$INSIGHT_NUM: $TITLE

## 触发场景

$SCENARIO

## 心智规则

$(echo -e "$RULES_LIST")

## 反思

（待补充：分析之前的心智框架为什么漏掉了这个情况？）

## 生效时间

$DATE

## 状态

active
EOF

echo ">>> 已创建启发文件: $INSIGHT_FILE"
echo ">>> 启发编号: #$INSIGHT_NUM"
echo ""
echo ">>> 请补充 '反思' 部分，分析心智框架的缺失点"
echo ">>> 完成后，启发将在下次对话中自动生效"