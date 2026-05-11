---
name: kb-write
description: 将新的想法、对话、链接、笔记、文章或资料写入知识库的 `0_inbox/`，并补全最小元数据。适用于捕获新知识输入、追加来源材料或记录待整理事项时使用；不得直接写入 `1_atomic/`、`2_topic/` 或 `3_reference/`。
metadata:
  language: zh-CN
  spec: agentskills.io/specification
  write-scope: inbox-only
  config-path: assets/knowledge-base.toml
  default-vault-root: ${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}
  backend: obsidian-cli
  companion-skills: obsidian-markdown, defuddle
---

# 知识写入

## 目标

把新的输入沉淀成结构化 inbox 条目，为后续整理做准备。写入范围必须足够窄：只处理 `0_inbox/`，保留来源信息，并给出是否需要后续整理或巡检的建议。

同时要有“知识库演化意识”：

- inbox 条目是输入事实
- `_meta/log.md` 是时间线事实
- `_meta/index.md` 是内容导航事实

本技能默认只写 inbox，但应建议是否追加时间线日志。

## 知识库路径声明

- 优先读取本技能自带的 `assets/knowledge-base.toml`
- 如果宿主项目提供外部配置，也可以显式覆盖
- 当前项目默认知识库根目录是：
  `${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}`
- 当前项目对应的 Obsidian vault 名称是：`${MING_OBSIDIAN_VAULT:-Obsidian Vault}`
- 通过 `obsidian-cli` 调用时，应显式使用 `vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}"`，并把知识库路径写成 `path="wiki/..."`
- 本技能只允许在知识库根目录下的 `0_inbox/` 操作
- 如果知识库中存在 `_meta/log.md`，应把它视为推荐维护的时间线日志文件，而不是正式知识正文
- 如果迁移到别的 AI 工具或别的仓库，必须先替换默认路径，或由用户明确提供目标知识库路径

## 下层执行依赖

- 本技能是“输入层写入编排器”，不是底层文件写入器。
- 内容格式优先借助 `obsidian-markdown`，保证 `[[wikilink]]`、标题、属性和正文结构更符合 Obsidian。
- 实际写入优先交给 `obsidian-cli` 执行。
- 如果输入是网页，优先先用 `defuddle` 清洗为 Markdown，再写入 `0_inbox/`。
- 在当前仓库中，可优先通过 `python3 scripts/obsidian_kb_cli.py write-inbox ...` 复用已封装的 vault/path 规则。

## 执行步骤

1. 先确定知识库根目录。
   - 优先读取宿主项目已有配置。
   - 如果没有统一配置，使用用户给定路径。
   - 路径兜底规则见 [vault-config.md](references/vault-config.md)。
2. 判断输入类型。
   - 常见类型：`idea`、`chat`、`article`、`repo`、`paper`、`note`、`url`
   - 如果输入是网页 URL，优先先交给 `defuddle`
3. 在 `0_inbox/` 下创建一个条目。
   - 一条输入尽量对应一个 inbox 文件。
   - 保留原文、摘录或忠实摘要。
   - 实际创建优先用 `obsidian-cli create`
4. 补齐最小元数据。
   - `type`
   - `source`
   - `created_at`
   - `status: inbox`
   - `tags`（如果确实有帮助）
5. 判断后续动作。
   - 如果内容具备复用价值、可能形成正式知识，建议触发 `kb-curate`
   - 如果内容暴露出矛盾、过时、断链问题，建议触发 `kb-check`
   - 如果用户关心“最近写了什么”或该条目值得进入时间线，建议在 `_meta/log.md` 追加一条简短记录

## 默认模板

默认可使用以下结构：

```markdown
# 标题

## Meta
- type: idea | chat | article | repo | paper | note | url
- source:
- created_at: YYYY-MM-DD
- status: inbox
- tags:

## Content
...

## Curation Hint
- yes | no
- reason:
```

## 约束

- 只写入 `0_inbox/`。
- 不直接创建或覆盖 `1_atomic/`、`2_topic/`、`3_reference/`。
- 尽量忠实保留原始内容，不要过早“整理过头”。
- 如果输入本身已经有结构，优先保留原结构。
- 如果内容很长，可补一个简短摘要，但不要丢掉原始信息。
- 使用 `obsidian-cli` 时优先显式指定 `vault=`。
- 如果能确定精确路径，优先使用 `path=`，不要依赖模糊的 `file=`。

## 输出格式

- 新建或更新的 inbox 文件路径
- 这条内容的简短摘要
- 是否建议后续触发 `kb-curate`
- 是否建议后续触发 `kb-check`
- 是否建议后续触发 `kb-timeline`

## 常见边界情况

- 如果输入只是一个 URL，也应保留来源和最小上下文，不要只写裸链接。
- 如果输入混合了多个主题，先按一次输入记录；后续由 `kb-curate` 再拆分。
- 如果用户明确要求“只记下来”，不要越权整理成正式知识。

## 推荐后端命令模式

```bash
defuddle parse "<url>" --md
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" create path="wiki/0_inbox/<标题>.md" content="# 标题\n\n..."
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" append path="wiki/0_inbox/<标题>.md" content="\n## Content\n..."
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" property:set path="wiki/0_inbox/<标题>.md" name=tags value="..."
```

## 参考

读取 [vault-config.md](references/vault-config.md) 了解路径解析和 inbox 定位方式。
