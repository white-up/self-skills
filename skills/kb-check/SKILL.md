---
name: kb-check
description: 巡检知识库中的过时概念、矛盾结论、定义过薄、孤立条目、缺失链接和时间线断裂。适用于整理前质量检查、知识更新后回顾、或怀疑知识库出现漂移时使用；只输出发现和建议，不直接改写正式知识。
metadata:
  language: zh-CN
  spec: agentskills.io/specification
  write-scope: report-only
  config-path: assets/knowledge-base.toml
  default-vault-root: ${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}
  backend: obsidian-cli
  companion-skills: obsidian-markdown
---

# 知识巡检

## 目标

聚焦知识质量，而不是目录卫生。重点判断知识库是否仍然可信、一致、可复用、可继续生长。

除了正式页面质量，也关注知识库的“演化可解释性”：

- 有没有内容索引
- 有没有时间线日志
- 最近更新是否可追溯

## 知识库路径声明

- 优先读取本技能自带的 `assets/knowledge-base.toml`
- 如果宿主项目提供外部配置，也可以显式覆盖
- 当前项目默认知识库根目录是：
  `${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}`
- 当前项目对应的 Obsidian vault 名称是：`${MING_OBSIDIAN_VAULT:-Obsidian Vault}`
- 通过 `obsidian-cli` 调用时，应显式使用 `vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}"`，并把知识库路径写成 `path="wiki/..."`
- 本技能主要检查正式层：
  - `1_atomic/`
  - `2_topic/`
  - `3_reference/`
- 如需回看输入层，可补充读取 `0_inbox/`
- 如果 `_meta/index.md` 或 `_meta/log.md` 存在，也应检查其是否过时、断裂或长期无人维护
- 如果迁移到别的 AI 工具或别的仓库，必须先替换默认路径，或由用户明确提供目标知识库路径

## 下层执行依赖

- 本技能是“知识质量巡检编排器”，不是底层检索工具集合。
- 正式层的搜索、链接分析、未解析链接和孤儿节点检查优先交给 `obsidian-cli`。
- 对 `[[wikilink]]` 和 Obsidian Markdown 结构的理解优先参考 `obsidian-markdown`。

## 执行步骤

1. 先确定知识库根目录。
   - 优先读取宿主项目配置。
   - 如果没有配置，再使用用户给定路径。
   - 默认路径规则见 [checklist.md](references/checklist.md)。
2. 按正式层优先顺序检查：
   - `1_atomic/`
   - `2_topic/`
   - `3_reference/`
   - 检查时优先用 `obsidian-cli` 的 `search`、`links`、`backlinks`、`unresolved`、`orphans`
3. 重点寻找以下问题：
   - 过时或漂移的概念
   - 文件之间的矛盾
   - 定义过薄、过空泛
   - 孤立知识，没有有效链接
   - 缺失来源、缺失主题归属
   - 主题需要拆分、合并或补全
   - 时间线断裂：近期有大量 inbox / proposal 活动，但 `_meta/log.md` 没有反映
   - 索引断裂：新增或重要页面没有进入 `_meta/index.md`
4. 输出带优先级的发现，并附简短证据。
5. 给出明确后续建议，但不直接修改正式知识。

## 输出格式

建议按以下顺序输出：

1. 本次检查范围
2. 发现列表，按严重程度排序
3. 建议动作
4. 如果必须，由人确认的问题

## 约束

- 不写入 `1_atomic/`、`2_topic/`、`3_reference/`
- 不自动修复、不直接覆盖正式知识
- 优先关注知识质量，不执着于目录形式整洁
- 如果某个结论依赖库外信息，必须明确说明
- 使用 `obsidian-cli` 时优先显式指定 `vault=`。
- 如果能提供精确路径，优先使用 `path=`。
- 如果用户主要想看“最近这段时间知识库怎么演化”，优先建议切到 `kb-timeline`。

## 适用场景

- 正式知识在复用前需要可信度检查
- 某个主题经过多轮修改后可能发生漂移
- 知识库看起来重复、稀薄、互相打架
- 在整理提案前先做质量审查

## 推荐后端命令模式

```bash
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" search query="<关键词>"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" unresolved
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" orphans
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" links path="wiki/1_atomic/<文件>.md"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" backlinks path="wiki/1_atomic/<文件>.md"
obsidian vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}" properties path="wiki/1_atomic/<文件>.md"
```

## 参考

读取 [checklist.md](references/checklist.md) 查看巡检清单、证据格式和优先级建议。
