---
name: kb-curate
description: 将 `0_inbox/` 中的内容整理为正式知识提案。适用于把输入层内容转化为 atomic、topic 或 reference 候选稿时使用；单次只处理一种目标类型，只生成提案，不直接改写正式知识。
metadata:
  language: zh-CN
  spec: agentskills.io/specification
  write-scope: proposal-only
  config-path: assets/knowledge-base.toml
  default-vault-root: ${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}
  backend: obsidian-cli
  companion-skills: obsidian-markdown, defuddle
---

# 知识整理

## 核心约束

- 先确定知识库根目录和提案目录。
- 没有配置时，默认知识库路径规则见 [curation-playbook.md](references/curation-playbook.md)。
- 不直接修改 `1_atomic/`、`2_topic/`、`3_reference/`。
- 所有产物都写入提案区，例如 `_meta/proposals/<run-id>/`。
- 如果知识库中存在 `_meta/index.md` 与 `_meta/log.md`，应把它们分别理解为内容目录与时间线日志，并在提案中说明它们后续需要如何更新
- 单次运行只允许一种目标模式：`atomic`、`topic` 或 `reference`。
- 不允许在同一轮同时产出 atomic 和 topic。
- 如果输入跨多个目标模式，拆成多轮处理。

## 下层执行依赖

- 本技能是“正式知识提案编排器”，不是底层正式层编辑器。
- 读取 inbox 和写入 proposal 时，优先交给 `obsidian-cli`。
- 候选 Markdown 结构优先借助 `obsidian-markdown`。
- 如果整理对象来自网页资料，且原文尚未清洗，可优先借助 `defuddle` 做预处理。

## 知识库路径声明

- 优先读取本技能自带的 `assets/knowledge-base.toml`
- 如果宿主项目提供外部配置，也可以显式覆盖
- 当前项目默认知识库根目录是：
  `${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}`
- 当前项目对应的 Obsidian vault 名称是：`${MING_OBSIDIAN_VAULT:-Obsidian Vault}`
- 通过 `obsidian-cli` 调用时，应显式使用 `vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}"`，并把知识库路径写成 `path="wiki/..."`
- 本技能读取 `0_inbox/`，并把产物写入 `_meta/proposals/`
- 本技能不直接写 `1_atomic/`、`2_topic/`、`3_reference/`
- 如果迁移到别的 AI 工具或别的仓库，必须先替换默认路径，或由用户明确提供目标知识库路径

## 执行步骤

1. 确定目标模式、知识库根目录、提案目录。
2. 阅读相关 inbox 内容及其来源。
   - 读取时优先用 `obsidian-cli search`、`read`、`links`
3. 只围绕当前目标模式做整理，不越界扩展。
4. 生成提案包，至少包含：
   - 人类可读的提案摘要
   - 候选文件内容
   - create/update 计划或 patch 风格变更说明
   - 对 `_meta/index.md` 的预期更新说明
   - 对 `_meta/log.md` 的预期追加说明
   - 依据、假设和待确认问题
5. 正式层保持不动，等待人工确认。

## 目标模式

### Atomic 模式

- 一个候选文件只表达一个概念。
- 内容要稳定、可引用、可链接。
- 建议包含：定义、关键点、示例、来源、关联。
- 不在同一轮额外起草 topic。

### Topic 模式

- 一个候选文件围绕一个主题或知识簇。
- 重点是覆盖范围、知识关系、缺失子主题。
- 可以链接已有 atomic 或待建 atomic，但不在同一轮起草 atomic 正文。

### Reference 模式

- 生成资料摘要、出处、提炼说明。
- 保留来源链路和 inbox 指针。
- 不在同一轮升级为 atomic 或 topic。

## 提案规则

- 内部引用统一使用 `[[wikilink]]`。
- 所有输出都放到提案区。
- 明确写出相对于知识库根目录的目标路径。
- 对每个候选文件标明：新增、更新、保持不动。
- 显式指出重复、冲突、定义薄弱、来源不足等问题。
- 优先给出短小、可审查的提案，不要一次打包过多内容。
- 如果通过 `obsidian-cli` 写 proposal，优先显式指定 `vault=` 和 `path=`。
- 如果用户特别关心“某个知识是什么时候形成/更新的”，建议后续触发 `kb-timeline` 查看演化轨迹。

## 何时停止

只有在以下情况下才暂停并请求确认：

- 目标模式无法判断
- 输入质量太差，无法生成可信提案
- 当前任务明显需要拆成多轮整理

## 推荐后端命令模式

```bash
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" read path="wiki/0_inbox/<文件>.md"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" create path="wiki/_meta/proposals/<run-id>/proposal.md" content="# Curation Proposal\n\n..."
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" create path="wiki/_meta/proposals/<run-id>/candidates/<文件>.md" content="# 标题\n\n..."
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" create path="wiki/_meta/proposals/<run-id>/notes.md" content="..."
```

## 参考

读取 [curation-playbook.md](references/curation-playbook.md) 查看提案目录结构、模板和审查边界。
