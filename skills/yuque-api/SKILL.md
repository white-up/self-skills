---
name: yuque-api
description: 通过语雀 MCP 读取和管理语雀知识库、文档、目录和小记。适用于从语雀链接提取需求文档、查询知识库内容、批量读取文档详情，或在自动化流程中把语雀文档作为补充需求来源的场景。
metadata:
  language: zh-CN
  spec: agentskills.io/specification
  mode: mcp-document-access
  focus: yuque-doc-fetch-and-manage
  domain: knowledge-management
  companion-skills: tapd-api, ai-dev-workflow
  implementation-status: stable
  write-scope: full
---

<!-- ===== 依赖声明 ===== -->
<details>
<summary>📦 依赖声明</summary>

| 类型 | Skill | 用途 |
|------|-------|------|
| **可选协同** | [`tapd-api`](../tapd-api/SKILL.md) | 从 TAPD 需求中解析语雀链接，再回到语雀读取补充文档 |
| **可选协同** | [`ai-dev-workflow`](../ai-dev-workflow/SKILL.md) | 在需求启动流程里把语雀作为补充需求来源 |

> **环境依赖**：使用本 Skill 前，需要安装并可用 `yuque mcp`，并通过环境变量配置 `YUQUE_PERSONAL_TOKEN`。不要把 token 明文写进 Skill 文档、仓库文件或提交记录。
</details>

<!-- ===== 协同说明 ===== -->
<details>
<summary>🔗 协同说明</summary>

### 被哪些 Skill 调用
- 可被人工直接调用
- 可被 `ai-dev-workflow` 调用，用于补充 TAPD 需求里的语雀文档
- 可与 `tapd-api` 串联，先拿需求链接，再读语雀正文

### 调用哪些 Skill
1. **无强制下游 Skill**：本 Skill 主要负责通过 MCP 读取 / 管理语雀内容
2. **tapd-api（上游协同）**：当需求来源是 TAPD 时，用它先拿语雀链接
</details>

# 语雀 API 技能

## 目标

用语雀 MCP 稳定读取和管理语雀内容，重点支持：

- 从语雀链接解析文档定位信息
- 获取知识库列表、目录和文档详情
- 在自动化研发流程里把语雀文档当作需求补充材料
- 在需要时创建或更新语雀文档、小记和知识库

## 什么时候使用

以下场景优先使用本 Skill：

- 用户给了语雀链接，需要读取文档内容
- TAPD 需求中包含语雀链接，需要补充需求上下文
- 需要列出某个知识库下的文档或目录
- 需要在语雀中创建、更新文档或小记

如果只是处理普通网页，而不是语雀文档，不要用本 Skill。

## 标准执行顺序

### 1. 先确认输入形态

优先识别当前拿到的是哪种输入：

- 语雀完整 URL
- `repo_id + doc_id`
- `namespace + doc_slug`
- 知识库级操作
- 小记级操作

如果是语雀 URL，先按 [references/url-parsing.md](references/url-parsing.md) 解析出：

- `namespace`
- `doc_slug`

### 2. 再选择对应 MCP 工具

常用工具矩阵见 [references/mcp-capabilities.md](references/mcp-capabilities.md)。

最常见的读取链路是：

1. 先确定 `repo_id`
2. 再调用 `yuque_get_doc`
3. 必要时补查 `yuque_get_toc` 或 `yuque_list_docs`

### 3. 优先读取正文，不只停在元数据

如果目标是“拿需求内容”，核心工具优先是：

- `yuque_get_doc`

不要只返回“找到了这个文档”，而应尽量拿到：

- 标题
- 正文
- 目录归属
- 是否存在原始 lake 内容

### 4. 权限失败要明确降级

如果因为 token 权限不足无法访问目标知识库：

- 明确说明是权限问题
- 返回当前已解析出的 `namespace` / `doc_slug`
- 不要伪造“已成功读取文档”

权限与访问范围说明见 [references/access-scope.md](references/access-scope.md)。

## 核心规则

### 1. 不在 Skill 文档里保存敏感信息

- 不要把 `YUQUE_PERSONAL_TOKEN` 明文写入仓库
- 不要把个人账号、团队权限、私有知识库细节写成固定默认值
- 只保留通用配置方式

### 2. 读取需求文档时优先返回结构化摘要

如果上游场景是需求分析，建议至少整理出：

- 文档标题
- 文档摘要
- 关键业务规则
- 关键范围 / 约束
- 与 TAPD 或当前需求的关系

### 3. URL 解析与文档读取分开

- URL 解析只是定位步骤
- 真正拿正文必须调用 `yuque_get_doc`
- 不要把“URL 已解析成功”误当成“文档已读取成功”

### 4. 写操作要更谨慎

如果要创建或更新文档：

- 先确认目标知识库
- 再确认正文格式（`markdown` / `lake` / `html`）
- 最后执行写操作

## 高频场景

### 场景 1：从 TAPD 需求里的语雀链接读取补充文档

1. 从 TAPD 文本中提取语雀链接
2. 按 [references/url-parsing.md](references/url-parsing.md) 解析 `namespace` 与 `doc_slug`
3. 调用 `yuque_get_doc`
4. 输出文档摘要和正文关键信息

### 场景 2：批量浏览知识库内容

1. 调用 `yuque_list_docs`
2. 必要时调用 `yuque_get_toc`
3. 按需对目标文档逐个调用 `yuque_get_doc`

### 场景 3：创建或更新语雀文档

1. 确认 `repo_id`
2. 确认文档标题与格式
3. 调用 `yuque_create_doc` 或 `yuque_update_doc`

## 输出要求

默认按场景输出：

- 读取文档：
  - 文档定位信息
  - 文档标题
  - 关键正文摘要
  - 读取是否成功
- 浏览知识库：
  - 知识库 / 目录 / 文档列表
- 写操作：
  - 目标位置
  - 执行动作
  - 是否成功

## 参考

- 读取 [references/mcp-capabilities.md](references/mcp-capabilities.md) 了解工具矩阵和典型调用方式。
- 读取 [references/url-parsing.md](references/url-parsing.md) 了解语雀 URL 解析方式。
- 读取 [references/access-scope.md](references/access-scope.md) 了解配置、权限边界和失败处理方式。
