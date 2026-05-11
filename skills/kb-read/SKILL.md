---
name: kb-read
description: 读取本地 Markdown 知识库并为当前任务整理上下文。适用于开始新任务、回顾历史决策、查找相关 atomic/topic/reference 内容、查看知识库最近演化、识别冲突或信息缺口时使用；只读，不修改任何知识文件。
metadata:
  language: zh-CN
  spec: agentskills.io/specification
  write-scope: read-only
  config-path: assets/knowledge-base.toml
  default-vault-root: ${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}
  backend: obsidian-cli
  companion-skills: obsidian-markdown
---

# 知识读取

## 目标

在开始任务前，从知识库中提取与当前目标最相关的上下文。优先复用正式知识，而不是临时输入；同时理解知识库最近是如何演化的。输出应尽量短、准、可继续行动。

参考一种更适合 LLM 维护知识库的模式：把知识库看成三层结构：

- 原始输入层：`0_inbox/`
- 正式知识层：`1_atomic/`、`2_topic/`、`3_reference/`
- 导航与演化层：`_meta/index.md`、`_meta/log.md`

其中：

- `index.md` 是内容导向索引，帮助快速定位已有页面
- `log.md` 是时间导向日志，帮助理解最近 ingest / curate / check / query 发生了什么

## 知识库路径声明

- 优先读取本技能自带的 `assets/knowledge-base.toml`
- 如果宿主项目提供外部配置，也可以显式覆盖
- 当前项目默认知识库根目录是：
  `${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}`
- 当前项目对应的 Obsidian vault 名称是：`${MING_OBSIDIAN_VAULT:-Obsidian Vault}`
- 通过 `obsidian-cli` 调用时，应显式使用 `vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}"`，并把知识库路径写成 `path="wiki/..."`
- 如果迁移到别的 AI 工具或别的仓库，必须先替换这个路径，或让用户在任务里明确给出新的知识库根目录
- 本技能默认围绕以下目录操作：
  - `0_inbox/`
  - `1_atomic/`
  - `2_topic/`
  - `3_reference/`
  - `4_archive/`
  - `_meta/`
- 如果 `_meta/index.md` 或 `_meta/log.md` 存在，优先把它们视为高价值导航文件

## 下层执行依赖

- 本技能是“知识检索编排器”，不是底层读文件工具。
- 实际读取、搜索、链接分析优先交给 `obsidian-cli`。
- 对 Obsidian Markdown 语义的理解优先参考 `obsidian-markdown`。
- 只有当这些能力不可用时，才退回到普通文件读取。
- 在当前仓库中，可优先通过 `python3 scripts/obsidian_kb_cli.py search ...` 和 `python3 scripts/obsidian_kb_cli.py read ...` 复用已封装的 vault/path 规则。

## 执行步骤

1. 先确定知识库根目录。
   - 如果宿主项目提供统一配置，优先读取该配置。
   - 如果没有统一配置，使用用户明确指定的知识库路径。
   - 如果仍然缺失，再按 [vault-config.md](references/vault-config.md) 中的默认约定处理。
2. 按优先级读取内容。
   - 如果任务明显带有“最近”“刚刚”“时间线”“演化”“最近几次整理”的意图，先读 `_meta/log.md`
   - 如果任务是一般主题检索，先读 `_meta/index.md`
   - 先读 `1_atomic/`
   - 再读 `2_topic/`
   - 再读 `3_reference/`
   - 最后才读 `0_inbox/`
   - 读取时优先用 `obsidian-cli` 的 `search`、`read`、`outline`、`links`、`backlinks`
3. 只提取当前任务真正需要的内容，不要把整库内容全部搬出来。
4. 如果发现冲突、过时知识、缺失来源或上下文断裂，要显式指出。
5. 获得足够上下文后立即停止，不做无意义扩读。

## 输出格式

输出建议包含以下部分：

- 相关文件
- 已沉淀的关键结论
- 发现的冲突或重复
- 当前仍缺少的信息
- 建议继续阅读的顺序

## 约束

- 不修改任何文件。
- 当 `0_inbox/` 与正式层冲突时，优先信任正式层，同时指出冲突。
- 内部引用统一按 `[[wikilink]]` 理解。
- 如果某个判断依赖库外信息，要明确说明那是推断而不是已知事实。
- 使用 `obsidian-cli` 时优先显式指定 `vault=`。
- 如果能提供精确路径，优先使用 `path=`，不要依赖模糊的 `file=`。
- 如果用户主要想“按时间看发生了什么”，优先建议切换到 `kb-timeline`。

## 适用场景

- 开始一个新任务前，需要快速建立背景
- 回顾历史决策或已有方案
- 整理 inbox 前，先看正式层是否已有类似知识
- 比较一个新想法是否与现有知识冲突

## 常见边界情况

- 如果知识库几乎为空，应明确说明“暂无足够上下文”，不要编造历史知识。
- 如果 topic 里列出很多 atomic，但 atomic 文件缺失，应把它记为知识断链问题。
- 如果 reference 很完整但没有 atomic/topic，可建议后续触发 `kb-curate`。

## 推荐后端命令模式

```bash
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" search query="<关键词>"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" read path="wiki/1_atomic/<文件>.md"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" links path="wiki/2_topic/<文件>.md"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" backlinks path="wiki/1_atomic/<文件>.md"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" unresolved
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" orphans
```

## 参考

读取 [vault-config.md](references/vault-config.md) 了解知识库路径约定和目录结构。
