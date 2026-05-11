# 整理提案手册

## 1. 目标

`kb-curate` 的职责是把 inbox 内容整理成“单一目标模式”的正式知识提案。

## 2. 运行边界

- 一次只选一种目标模式：`atomic`、`topic` 或 `reference`
- 同一轮不混合 atomic 和 topic
- reference 容易扩 scope 时，应单独成轮
- 如果输入跨多个模式，应拆成多次整理

## 3. 路径解析

1. 优先读取技能目录自带的 `assets/knowledge-base.toml`，获取知识库根目录和提案目录。
2. 如果没有配置，再使用用户明确指定路径。
3. 若仍然没有，再回退到 `${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}`。
4. 所有产物写入提案目录，不写正式层。

如果已安装并启用 `obsidian-cli`，优先通过 CLI 写入提案目录。

在当前项目中，CLI 应理解为：

- `vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}"`
- `path="wiki/_meta/proposals/..."`

## 4. 提案目录结构

建议结构：

```text
_meta/proposals/
  <run-id>/
    proposal.md
    patch.diff
    candidates/
      <file>.md
    notes.md
```

## 5. 产出模板

### proposal.md

```markdown
# Curation Proposal

## Target Mode
- atomic | topic | reference

## Sources
- [[inbox/...]]

## Proposed Changes
- create ...
- update ...

## Rationale

## Open Questions
```

### notes.md

这个文件用于记录重复点、冲突点、命名假设和来源证据。

## 6. 模式约束

### Atomic

- 一个文件一个概念
- 优先给稳定定义，而不是宽泛综述

### Topic

- 围绕一个主题组织知识
- 展示覆盖范围、缺失点和子主题结构

### Reference

- 记录出处和提炼摘要
- 保留来源可追溯性

## 7. 人工审查

所有提案在人工确认前都只是草稿。
