# 配置与权限边界

## 1. 基本配置

`yuque-api` 依赖本地可用的 `yuque mcp`。

推荐配置方式：

```yaml
mcpServers:
  yuque:
    command: npx
    args:
      - -y
      - yuque-mcp
    env:
      YUQUE_PERSONAL_TOKEN: ${YUQUE_PERSONAL_TOKEN}
```

重点：

- token 应通过环境变量注入
- 不要把真实 token 写入仓库
- 不要把真实 token 写进 `SKILL.md`

## 2. 权限边界

语雀 token 的访问范围取决于当前账号实际权限。

这意味着：

- 能访问哪些知识库，不由 Skill 决定
- 同一个 URL，在不同账号下可能成功也可能失败
- “链接能解析”不等于“当前 token 有权限读取”

## 3. 权限失败时怎么处理

如果读取失败，优先区分以下几类情况：

- URL 解析失败
- 知识库存在，但当前 token 无权限
- 文档不存在或 slug 错误
- MCP 不可用

推荐输出：

- 当前调用的目标 `namespace`
- 当前调用的目标 `doc_slug` / `doc_id`
- 失败类型
- 是否建议更换 token 或补权限

## 4. 自动化流程中的处理建议

如果 `yuque-api` 处于 `ai-dev-workflow` 等自动化流程里：

- 文档读取成功：继续把语雀内容注入需求分析
- 文档读取失败但 TAPD 内容已足够：标记为补充材料缺失，允许继续
- 文档读取失败且当前需求高度依赖语雀正文：阻断并说明原因

## 5. 不应固化的信息

以下信息不应写成固定默认值：

- 个人 login
- 团队知识库列表
- 私有 repo_id
- 真实 token
- 私有文档链接

这些都应视为运行时环境信息，而不是 Skill 规范本身的一部分。
