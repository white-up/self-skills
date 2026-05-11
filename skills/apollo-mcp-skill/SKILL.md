---
name: apollo-mcp
description: 只读查询 Apollo 配置中心配置。适用于用户给出 appId、项目名、环境、key、namespace、cluster、关键词等信息要求查询配置，或在某个 Spring/Java 项目目录中开发需求时要求查看该项目 dev 配置；不用于修改、发布、冻结或解冻 Apollo 配置。
tags: [apollo, config, mcp, readonly, devops]
---

# Apollo MCP 配置查询

## 能力边界

这个 skill 只做 Apollo 配置只读查询。不要修改、创建、删除、发布、冻结或解冻配置；即使 MCP Server 暴露了写操作，也不要使用。

所有配置结果必须来自真实 Apollo MCP 查询或本地项目文件识别。不要编造配置值、环境、namespace 或 appId。

## 典型入口

### 1. 直接按信息查询

当用户给出以下任意信息时使用：

- Apollo appId，例如 `agent.agent-front`
- 项目名或服务名，例如 `agent-front`、`recei-tech`
- 配置 key 或关键词，例如 `spring.datasource.url`、`redis`、`timeout`
- 环境，例如 `dev`、`uat`、`pro`
- namespace 或 cluster

默认环境是 `dev`，除非用户明确指定其他环境。直接查询时优先把用户给出的 appId 或服务名作为 `vars` 搜索词；如果用户给了明确配置 key，用 `key` 精确查询，同时用 appId 过滤结果。

### 2. 在项目目录里查当前项目 dev 配置

当用户在代码目录中说“查这个项目配置”“看看 dev 配置”“这个项目 Apollo 配置”等，按项目模式处理：

1. 从当前工作目录或用户指定目录识别 `app.id`。
2. 读取 `apollo.meta` 和 `apollo.bootstrap.namespaces`。
3. 默认查询 `dev` 环境、`default` cluster。
4. 优先模拟 Apollo Java Client，逐个请求 config service 的 `/configs/{appId}/{cluster}/{namespace}`，而不是通过 MCP 关键词搜索还原。
5. 必要时再按 key、namespace 过滤。

项目配置文件优先级：

- `src/main/resources/application*.properties`
- `src/main/resources/application*.yml`
- `src/main/resources/application*.yaml`
- `src/main/resources/bootstrap*.properties`
- `src/main/resources/bootstrap*.yml`
- `src/main/resources/bootstrap*.yaml`
- `config/application*.properties`
- `config/application*.yml`
- `config/application*.yaml`
- 根目录 `application*` / `bootstrap*` 配置文件

## 推荐工具调用

已知 MCP 配置名：

- `yw-apollo-mcp-server`: SSE Apollo MCP Server。认证信息应来自本机 MCP/mcporter 配置，不要写入 skill 文件或回答正文。

优先使用 bundled helper：

```bash
python scripts/apollo_helper.py client /path/to/project --env dev
python scripts/apollo_helper.py client /path/to/project --env dev --merged
python scripts/apollo_helper.py project . --env dev
python scripts/apollo_helper.py query --app-id agent.agent-front --env dev --keyword datasource
python scripts/apollo_helper.py query --app-id agent.agent-front --env dev --key spring.datasource.url
python scripts/apollo_helper.py query --keyword redis --env dev --namespace application
```

项目目录查询优先用 `client` 子命令。它会读取业务项目中的 `app.id`、`apollo.meta`、`apollo.bootstrap.namespaces`，按服务实际启动方式拉取配置。`project` 子命令保留给 MCP 搜索式查询。

也可以直接调用 MCP：

```bash
npx mcporter --config "${MING_MCPORTER_CONFIG:-$HOME/.config/mcporter.json}" call yw-apollo-mcp-server.apollo_search_config vars="agent.agent-front" env='["dev"]' --output json --timeout 60000
```

Apollo MCP 搜索工具参数：

- `vars`: 搜索词，通常是 appId、服务名、key 片段或业务关键词。
- `env`: JSON 数组，常用 `["dev"]`、`["uat"]`、`["pro"]`。
- `cluster`: JSON 数组，可选。
- `key`: 精确 key，可选。
- `search_type`: 可选，默认使用 MCP 服务默认值。

如果本机 MCP 配置名不同，helper 可用 `--server <name>` 或环境变量 `APOLLO_MCP_SERVER=<name>` 覆盖。若配置文件路径不同，用 `--config <path>` 或 `MCPORTER_CONFIG=<path>` 覆盖。

## 查询策略

1. 先明确查询模式：直接查询或项目目录查询。
2. 确定环境：未指定时用 `dev`；涉及 `pro` 时在回答里标明这是生产配置查询。
3. 确定应用范围：
   - 有 appId：按 appId 过滤 `app_id`、`config_appid`、`appid`。
   - 有项目目录：先从文件提取 `app.id`。
   - 只有项目名：先用项目名搜索，再从结果中识别最可能的 appId；若候选太多，展示候选并说明无法唯一确认。
4. 确定配置范围：
   - 有精确 key：使用 `key` 参数。
   - 有关键词：使用 `vars` 搜索。
   - 无 key/关键词：使用 appId 搜索该应用配置。
5. 对结果进行本地过滤：appId、env、cluster、namespace、key。
6. 默认展示人可读摘要；用户要求“完整 JSON/原始结果”时再输出 JSON。

## 输出规范

默认输出：

- 说明识别到的 appId、环境、cluster、namespace 过滤条件。
- 汇总匹配数量。
- 展示 key、value、env、cluster、namespace、来源 appId。
- 对明显敏感值脱敏，例如 password、secret、token、key、credential、private、accessKey。

不要把超长 value 整段铺开。默认截断长值；用户明确要求完整值时，仍需对敏感项保持脱敏。

如果没有结果：

- 说明实际搜索词、环境和过滤条件。
- 给出下一步最小建议，例如换关键词、确认 appId、指定 namespace。

## 环境和集群

常用环境：

| 参数 | 说明 |
| --- | --- |
| `dev` | 开发/测试环境 |
| `uat` | 验证/预发布环境 |
| `pro` | 生产环境 |
| `default` | 默认环境 |

常见生产集群：

| 参数 | 说明 |
| --- | --- |
| `default` | 默认集群 |
| `lg-cluster1` | 龙岗机房 |
| `lg-cluster2` | 龙岗 2 机房 |
| `hy-cluster1` | 汇云机房 |
| `wl-cluster2` | 五联机房 |
| `pre-cluster1` | 预发布集群 |

## 辅助参考

当项目名无法唯一映射 appId 时，可按需读取 `references/project_appid_mapping.md` 查看命名习惯。它是启发式参考，不是真实配置来源。
