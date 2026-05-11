#!/bin/bash
# Agent Skills 一键安装脚本
# 用法: ./install.sh <目标目录>
# 示例: ./install.sh ~/.claude/skills
# 注意: 目标目录就是 skills 目录本身，不会再嵌套

set -e

# 帮助信息
if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
    echo "Agent Skills 一键安装脚本"
    echo ""
    echo "用法: $0 <目标目录>"
    echo ""
    echo "参数:"
    echo "  <目标目录>  skills 目录的目标路径"
    echo ""
    echo "示例:"
    echo "  $0 ~/.claude/skills           # skills 将直接安装到 ~/.claude/skills/"
    echo "  $0 ~/my-project/skills        # skills 将直接安装到 ~/my-project/skills/"
    echo ""
    echo "行为:"
    echo "  - 只删除并更新本项目包含的同名技能目录"
    echo "  - 目标目录中的其他文件或技能保持不变"
    echo "  - 复制所有技能目录结构"
    exit 0
fi

# 检查参数
if [[ $# -lt 1 ]]; then
    echo "错误: 请指定目标目录" >&2
    echo "用法: $0 <目标目录>" >&2
    echo "" >&2
    echo "示例:" >&2
    echo "  $0 ~/.claude/skills" >&2
    exit 1
fi

TARGET_DIR="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SOURCE="$SCRIPT_DIR/skills"

# 检查源目录是否存在
if [[ ! -d "$SKILLS_SOURCE" ]]; then
    echo "错误: 找不到 skills 源目录: $SKILLS_SOURCE" >&2
    exit 1
fi

# 创建目标目录（如果不存在）
if [[ ! -d "$TARGET_DIR" ]]; then
    echo ">>> 创建目标目录: $TARGET_DIR"
    mkdir -p "$TARGET_DIR"
fi

# 遍历源目录下的所有子目录（各个技能）
echo ">>> 检查并更新技能目录..."
for skill_dir in "$SKILLS_SOURCE"/*; do
    # 只处理目录
    if [[ ! -d "$skill_dir" ]]; then
        continue
    fi

    skill_name=$(basename "$skill_dir")
    target_skill="$TARGET_DIR/$skill_name"

    # 如果目标目录中已存在同名技能目录，删除它
    if [[ -d "$target_skill" ]]; then
        echo "    - 删除已有技能: $skill_name"
        rm -rf "$target_skill"
    fi

    # 复制技能目录
    cp -r "$skill_dir" "$TARGET_DIR/"
done

# 统计安装的技能数量
SKILL_COUNT=$(find "$TARGET_DIR" -name "SKILL.md" | wc -l | tr -d ' ')

echo ""
echo ">>> 安装完成！"
echo "    目标路径: $TARGET_DIR"
echo "    技能数量: $SKILL_COUNT"
echo ""
echo "说明: 只删除并更新了本项目包含的同名技能目录，其他技能文件保持不变"
echo ""
echo ">>> 环境变量配置（可选）："
echo ""
echo "    如果需要使用知识库技能或 Apollo MCP 技能，请配置以下环境变量："
echo ""
echo "    export MING_KB_ROOT=\"/Users/你的用户名/Documents/Obsidian Vault/wiki\""
echo "    export MING_OBSIDIAN_VAULT=\"Obsidian Vault\""
echo "    export MING_MCPORTER_CONFIG=\"$HOME/.config/mcporter.json\""
echo "    export MING_TAPD_CREATOR=\"你的名字\""
echo ""
echo "    详细配置说明见项目 README.md"