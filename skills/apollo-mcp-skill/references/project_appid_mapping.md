# 项目目录与 Apollo 应用映射表

## Apollo 应用命名规范

Apollo 应用 ID 通常遵循以下命名规范：

1. **前缀分类**：
   - `agent.` - 代理商相关服务
   - `backend.` - 后端核心服务
   - `BASE.` - 基础服务
   - `CLOUDBG-MERCH.` - 云背景商户服务
   - `CLOUDBG-VAS.` - 云背景增值服务
   - `MANAGE.` - 管理服务
   - `MPOS.` - MPOS 相关服务
   - `framework.` - 框架公共服务
   - `manage.` - 管理后台服务

2. **后缀分类**：
   - `-api` - API 接口服务
   - `-srv` - RPC 服务
   - `-gateway` / `-gw` - 网关服务
   - `-front` - 前端服务
   - `-manage` - 管理服务
   - `-tech` - 技术服务

3. **示例**：
   - `agent.agent-front` → 代理商前端
   - `agent.agent-api` → 代理商 API
   - `backend.trans-corepay` → 交易核心支付
   - `CLOUDBG-MERCH.recei-tech` → 收款技术服务
   - `BASE.msg-gateway` → 消息网关

## 常见 Apollo 命名空间

大多数服务使用以下命名空间组合：

| 命名空间 | 说明 |
|----------|------|
| `application` | 主配置（默认） |
| `*.common-tomcat` | Tomcat 公共配置 |
| `*.common-redis` | Redis 公共配置 |
| `*.common-zookeeper` | Zookeeper 公共配置 |
| `*.common-db` | 数据库公共配置 |
| `*.common-log` | 日志公共配置 |
| `*.common-activemq` | ActiveMQ 公共配置 |
| `*.common-management` | 管理公共配置 |

## 快速查找技巧

如果不确定项目的 Apollo 应用 ID，可以：

1. **查看项目配置文件**：
   ```bash
   grep "app.id" src/main/resources/application.properties
   grep "app.id" src/main/resources/application.yml
   ```

2. **从项目名推断**：
   - 项目目录 `agent-front` → Apollo app.id `agent.agent-front`
   - 项目目录 `recei-tech` → Apollo app.id `CLOUDBG-MERCH.recei-tech`

3. **全局搜索 Apollo 配置**：
   ```bash
   npx mcporter --config "${MING_MCPORTER_CONFIG:-$HOME/.config/mcporter.json}" call yw-apollo-mcp-server.apollo_search_config vars="关键词" env='["dev"]' --output json --timeout 60000
   ```

## 项目配置文件模板

### application.properties 模板

```properties
# Apollo 配置
apollo.bootstrap.enabled=true
apollo.bootstrap.namespaces=application,agent.common-tomcat,agent.common-redis
apollo.bootstrap.eagerLoad.enabled=true
apollo.meta=http://apollo-configservice.jlpay.io:30342
app.id=agent.agent-front
```

### application.yml 模板

```yaml
app:
  id: agent.agent-front
apollo:
  bootstrap:
    enabled: true
    namespaces: application,agent.common-tomcat,agent.common-redis
    eagerLoad:
      enabled: true
  meta: http://apollo-configservice.jlpay.io:30342
```
