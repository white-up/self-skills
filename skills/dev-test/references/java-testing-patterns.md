# Java / Spring 项目测试产物建议

## 1. 文件优先级

优先沿用项目现有模式：

- `src/test/java/.../*Test.java`
- `src/test/java/.../*IT.java`
- `src/test/resources/...`

如果项目本身已经区分 unit / integration，就继续沿用，不要重新发明目录。

## 2. 推荐分层

### 单元测试

适合：

- 领域逻辑
- 参数校验
- 分支处理
- 幂等判断
- 转换器 / assembler / helper

常见组合：

- JUnit 5
- Mockito
- AssertJ / Hamcrest

质量要求：

- 先测行为，再测实现
- 尽量不用 `@SpringBootTest`
- Given-When-Then 清晰
- Mock 克制
- 断言要覆盖业务结果而不是只 `assertNotNull`

建议至少按以下维度自检：

- 业务契约是否覆盖
- 异常与边界是否覆盖
- 断言是否验证业务结果
- Mock 是否克制

如果补测过程中需要顺手修代码，优先切到 `tdd` 小步推进。

### 集成测试

适合：

- Spring Bean 装配
- Mapper / Repository
- 事务
- 数据库状态变化
- Controller 到 Service 的主链路

常见组合：

- `@SpringBootTest`
- `@DataJpaTest` / `@MybatisTest` / 项目自带切片测试
- `MockMvc`
- `WebTestClient`

### API / 端到端脚本

适合：

- 接口联调
- 回归主链路
- 给 QA 复现问题

常见产物：

- `.http`
- `curl`
- SQL 准备与校验脚本
- 项目已有的 API 自动化脚本

## 3. 生成规则

- 优先复用现有基类、测试工具类、fixture、builder
- 如果仓库已在用 Testcontainers，再继续使用；否则不要默认新引入
- 如果仓库已有统一测试数据装配方式，优先复用，不要手写大量脆弱前置代码
- 对外部系统调用，优先 mock 或 stub；仅在项目已有集成方案时再做真集成

## 4. 报告与脚本配套

Java 项目的 dev-test 产物通常至少包括：

1. 一份 `dev-test-report.md`
2. 若干 `*Test.java` / `*IT.java`
3. 必要时的 HTTP 调试脚本
4. 必要时的 SQL 校验脚本
5. 一份补测结论与 QA 交接摘要
