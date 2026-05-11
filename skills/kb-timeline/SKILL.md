---
name: kb-timeline
description: 按时间线查看个人知识库的演化过程，读取和整理 `_meta/log.md`、近期 inbox、提案记录与重要更新。适用于用户想知道“最近记了什么”“这段时间整理了什么”“某个主题是怎么演化出来的”“最近几次 ingest/curate/check/query 发生了什么”时使用；只读，不直接改写正式知识。
---

# 知识时间线

## 目标

把知识库从“只会按主题看”扩展为“也能按时间看”。

参考一种更适合 LLM 维护知识库的模式：

- `index.md` 负责内容导航
- `log.md` 负责时间线记录

本技能聚焦第二部分：按时间查看知识库最近发生了什么，以及某个主题是如何一步步形成的。

## 时间线来源

优先读取以下来源，按顺序组合：

1. `_meta/log.md`
2. `_meta/proposals/` 下的近期提案
3. `0_inbox/` 中近期新增条目
4. 正式层文件中的 `created_at` / `updated_at` / frontmatter 时间信息

如果 `_meta/log.md` 不存在，必须明确说明“当前知识库缺少显式时间线日志”，并退回到文件时间和目录活动做近似时间线。

## 执行步骤

1. 先确定知识库根目录与 vault。
2. 优先读取 `_meta/log.md`。
3. 提取最近活动，按以下类别归类：
   - ingest / write
   - curate
   - check
   - query / analysis
   - decision / synthesis
4. 如果用户问的是某个主题，继续回溯：
   - 相关 inbox
   - 相关 proposal
   - 相关正式知识页
5. 输出时间线摘要、关键转折点、未闭环事项。

## 输出格式

建议按以下顺序输出：

1. 时间范围
2. 时间线列表
3. 关键转折点
4. 当前未闭环事项
5. 建议补记的日志项

## 约束

- 只读，不直接改写知识文件
- 如果某个时间点是根据文件时间推断出来的，必须明确标记为“推断”
- 不把 `_meta/log.md` 视为正式知识正文
- 如果用户需要修复时间线缺失，建议后续触发 `kb-write` 或 `kb-curate`

## 推荐后端命令模式

```bash
obsidian vault="Obsidian Vault" read path="wiki/_meta/log.md"
obsidian vault="Obsidian Vault" search query="created_at:"
obsidian vault="Obsidian Vault" search query="updated_at:"
obsidian vault="Obsidian Vault" read path="wiki/_meta/proposals/<run-id>/proposal.md"
obsidian vault="Obsidian Vault" read path="wiki/0_inbox/<文件>.md"
```

## 参考

读取 `references/timeline-playbook.md` 查看时间线来源优先级、日志格式建议和回退策略。
