---
name: quality-gate
description: Use when committing code or manually to verify code quality — runs code standards, unit test, and sensitive info gates on local directory
metadata:
  language: zh-CN
  spec: agentskills.io/specification
  mode: gate-check
  focus: quality-pass-fail
  domain: code-quality
  companion-skills: requesting-code-review, test-quality-reviewer
---

# 代码质量门禁

## 核心使命

在代码提交前对新增代码执行三阶段质量门禁检查，输出 PASS/FAIL 报告。确保代码规范达标、单元测试覆盖充分、无敏感信息泄露。

核心理念：**只检查增量，不纠缠存量；只阻断严重问题，不阻塞开发节奏。**

## 适用场景

- 开发者手动执行 `/quality-gate` 检查当前变更

## 支持语言

- Java（.java）
- C++（.cpp, .h, .hpp, .c, .cc）
- Python（.py）
- TypeScript（.ts, .tsx）

## 触发方式

### 手动触发

```
# 本地路径模式
/quality-gate <目录路径>
/quality-gate <目录路径> --since YYYY-MM-DD
/quality-gate <目录路径> --gate <name>
```

参数：
- `<目录路径>` — 本地目录路径。支持绝对路径（`/src/project`、`D:\project`）和相对路径（`./src`、`../project`）
- `--since YYYY-MM-DD` — 只扫描修改时间 >= 该日期的文件
- `--gate <name>` — 只运行指定门禁（`code-standards` / `unit-test` / `sensitive-info`）

### 前置条件

- 运行环境需支持 Bash（Windows 通过 Git for Windows 提供）
- 圈复杂度检查基于源码静态分析（读取函数体计算分支路径数）

## 工作流程

### 前置步骤

1. **验证路径** — 确认路径存在且为目录，否则输出 ERROR 并终止
2. **加载配置** — 读取目标目录的 `.quality-gate.yaml`，不存在则使用默认配置
3. **递归扫描** — 执行以下命令收集目标文件：

```bash
find <path> -type f \( -name "*.java" -o -name "*.cpp" -o -name "*.h" -o -name "*.hpp" -o -name "*.c" -o -name "*.cc" -o -name "*.py" -o -name "*.ts" -o -name "*.tsx" \) \
  -not -path "*/node_modules/*" -not -path "*/.git/*" \
  -not -path "*/dist/*" -not -path "*/build/*" \
  -not -path "*/__pycache__/*"
```

4. **时间过滤** — 如有 `--since` 参数，追加过滤条件：

```bash
find <path> -type f -newermt "YYYY-MM-DD" \( -name "*.java" -o -name "*.cpp" -o -name "*.h" -o -name "*.hpp" -o -name "*.c" -o -name "*.cc" -o -name "*.py" -o -name "*.ts" -o -name "*.tsx" \) \
  -not -path "*/node_modules/*" -not -path "*/.git/*" \
  -not -path "*/dist/*" -not -path "*/build/*" \
  -not -path "*/__pycache__/*"
```

扫描文件数量超过 500 时输出 WARN，建议缩小目录范围或使用 `--since`。

5. **分类文件** — 按扩展名分为 Java/C++/Python/TypeScript 四组
6. **读取文件内容** — 使用 `cat -n <file>` 读取，带行号用于后续检查

### 阶段 1：代码规范门禁

读取 [code-standards.md](references/code-standards.md) 获取各语言规则，逐文件执行：

1. **格式检查** — 检测缩进不一致、尾随空格、行尾格式混用
2. **命名检查** — 变量/函数/类命名是否符合语言惯例（Java/TypeScript: camelCase，C++/Python: snake_case）
3. **无用代码** — 检测未使用 import/include、空 catch/except 块、注释掉的代码块
4. **圈复杂度** — 分析新增函数的分支路径数，超过阈值（默认 10）则 FAIL

**本地模式差异**：扫描文件全量内容。使用 `cat -n <file>` 读取带行号内容后逐项检查。

**圈复杂度检查（源码静态分析）**：

读取函数体内容，计算分支路径数。基础复杂度为 1，每出现一个 `if`/`else`/`for`/`while`/`case`/`&&`/`||`/`catch` 加 1。超过 `max_complexity` 阈值（默认 10）则 FAIL。

判定逻辑：
- 遍历每个方法的分支语句，累计复杂度
- `复杂度 > max_complexity` → 记录为 FAIL 项，格式：`[复杂度] <文件路径>:<方法名> - 圈复杂度<N>超过阈值<M>`
- 所有方法均未超阈值 → PASS
- 从 `.quality-gate.yaml` 的 `code-standards.languages.<lang>.max_complexity` 读取阈值，未配置则使用默认值 10

**圈复杂度 FAIL 输出格式**：

```
[复杂度] src/Main.java:processPayment - 圈复杂度15超过阈值10
[复杂度] src/utils.py:validate_input - 圈复杂度12超过阈值10
```

**修复建议格式**：

```
拆分 processPayment() 为更小的子方法，降低分支路径数
```

5. **P3C Java 规范检查** — 仅对 Java 文件组执行，非 Java 文件跳过

读取 [p3c-rules.md](references/p3c-rules.md) 获取规则索引，P3C 独有规则（与 code-standards.md 不重复）在此检查。需要正例/反例/详细说明时，读取源文档：
- 编程规约/异常日志/单元测试/安全规约/MySQL/工程结构/设计规约 → `docs/Java开发手册（黄山版-2022.02）.md`
- 安全编程规约 → `docs/Java安全规范.MD`

**配置读取**：

从 `.quality-gate.yaml` 的 `p3c` 段读取配置：
- `p3c.enabled` → 是否启用 P3C 检查（默认 true）
- `p3c.mode` → 检查模式：`auto`（工具优先+规则兜底）/ `tool`（仅工具）/ `rules`（仅规则）
- `p3c.jar_path` → p3c-pmd.jar 路径；为空则检查 `P3C_JAR` 环境变量；再为空则使用默认位置 `~/.quality-gate/p3c-pmd-2.1.1-jar-with-dependencies.jar`（不存在时脚本自动下载）
- `p3c.severity_threshold` → 阻断级别：`blocker` / `critical` / `major`（默认 major，所有级别均 FAIL）

**双模式执行逻辑**：

**工具模式**（mode=auto 或 mode=tool）：

1. 调用自动化脚本执行 P3C 检查：
   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/skills/quality-gate/scripts/p3c-check.sh" \
     --source-dir <Java源码目录> \
     [--jar-path <p3c.jar_path>] \
     [--severity-threshold <p3c.severity_threshold>]
   ```
   参数说明：
   - `--source-dir`：必填，Java 源码目录路径
   - `--jar-path`：可选，显式指定 jar 路径；省略时脚本按优先级链自动查找并下载
   - `--severity-threshold`：可选，默认 major

2. 脚本自动处理 jar 检测和下载：
   - jar 路径查找顺序：`--jar-path` → `$P3C_JAR` 环境变量 → `~/.quality-gate/p3c-pmd-2.1.1-jar-with-dependencies.jar`
   - jar 不存在时自动通过 Maven 下载到 `~/.quality-gate/`
   - java 或 mvn 不可用时返回工具不可用信号

3. 根据脚本退出码处理结果：
   - 退出码 0 → P3C PASS，无违规
   - 退出码 1 → P3C FAIL，stdout 为违规列表，格式：`[P3C-{level}] {file}:{line} - {desc} ({PMD规则名})`
   - 退出码 2 → 工具不可用（stdout 输出 `__P3C_TOOL_UNAVAILABLE__`）：
     - mode=auto → 输出 `[INFO] p3c-pmd 未安装，使用规则模式检查 P3C`，走规则兜底
     - mode=tool → 输出 `[ERROR] p3c-pmd 未安装且 mode=tool，P3C 检查跳过`
   - 退出码 3 → 参数错误，输出 ERROR

**规则模式**（mode=auto 且工具不可用，或 mode=rules）：

1. 读取 `references/p3c-rules.md`，获取规则编号、级别、描述
2. 对 Java 变更文件逐条检查：Claude 语义分析代码内容，对照规则描述判断是否违规
3. 需要正例/反例/详细说明时，读取上述源文档
4. 按 severity_threshold 过滤违规项（所有报告的违规均计为 FAIL）
5. 输出违规项

**降级策略**：

| 场景 | 处理方式 |
|------|---------|
| `p3c.enabled = false` | 跳过 P3C 检查，输出 `[SKIP] P3C 未启用（p3c.enabled = false）` |
| mode=auto，工具可用 | 使用脚本工具模式 |
| mode=auto，工具不可用 | 输出 `[INFO] p3c-pmd 未安装，使用规则模式检查 P3C`，走规则兜底 |
| mode=tool，工具可用 | 使用脚本工具模式 |
| mode=tool，工具不可用 | 输出 `[ERROR] p3c-pmd 未安装且 mode=tool，P3C 检查跳过` |
| mode=rules | 直接使用规则模式 |
| 非 Java 文件 | 跳过，输出 `[SKIP] 非 Java 文件，P3C 检查已跳过` |
| 配置缺失 | 默认启用 P3C，mode=auto |

**P3C 违规输出格式**（所有级别均计为 FAIL）：

工具模式（脚本输出）：
```
[P3C-Blocker] src/Main.java:42 - A class which only has private constructors should be final (ClassWithOnlyPrivateConstructorsShouldBeFinal)
[P3C-Critical] src/OrderService.java:88 - Use of modifier volatile is not recommended. (AvoidUsingVolatile)
[P3C-Major] src/Utils.java:15 - Avoid unused private methods such as 'getLevel'. (UnusedPrivateMethod)
```

规则模式：
```
[P3C-Blocker] src/Main.java:42 - 禁止手动创建线程，应使用线程池 (P3C-CONC-03)
[P3C-Critical] src/OrderService.java:88 - 魔法值 "PAID" 应定义为常量 (P3C-CONST-01)
[P3C-Major] src/Utils.java:15 - switch 语句缺少 default 分支 (P3C-CTRL-01)
```

输出：PASS / FAIL + 每项具体问题列表（文件:行号:描述）

### 阶段 2：单元测试门禁

1. **识别变更文件** — 在变更的源文件中寻找对应的测试文件：
   - Java：`*Test.java`
   - C++：`*test.cpp`
   - Python：`test_*.py`
   - TypeScript：`*.test.ts`、`*.spec.ts`
2. **检查测试覆盖** — 变更的公共方法是否有对应测试用例
3. **执行测试** — 检测并运行项目测试框架：
   - Java：maven / gradle（检测 pom.xml / build.gradle）
   - C++：gtest / catch2（检测 CMakeLists.txt）
   - Python：pytest / unittest（检测 pytest.ini / pyproject.toml）
4. **通过率检查** — 新增测试通过率 ≥ 90%（可配置）

**降级策略**：如果项目没有测试框架配置，输出 WARN 并跳过，不阻塞。

**本地模式差异**：在目标目录下查找对应测试文件。

**测试文件搜索**：

```bash
# Java：查找 *Test.java
find <path> -type f -name "*Test.java"

# C++：查找 *test.cpp
find <path> -type f -name "*test.cpp"

# Python：查找 test_*.py
find <path> -type f -name "test_*.py"

# TypeScript：查找 *.test.ts 和 *.spec.ts
find <path> -type f \( -name "*.test.ts" -o -name "*.spec.ts" \)
```

**测试框架检测与执行**：

```bash
# Java
[ -f pom.xml ] && mvn test
[ -f build.gradle ] && gradle test

# C++
# 检测 CMakeLists.txt 中的 gtest/catch2 链接

# Python
[ -f pytest.ini ] || [ -f pyproject.toml ] && pytest
[ -f setup.cfg ] && python -m unittest

# TypeScript
([ -f jest.config.js ] || [ -f jest.config.ts ] || grep -q '"jest"' package.json) && npx jest
([ -f vitest.config.ts ] || [ -f vitest.config.js ] || grep -q '"vitest"' package.json) && npx vitest run
```

输出：PASS / FAIL + 覆盖率数据 + 失败测试列表

### 阶段 3：敏感信息门禁

读取 [sensitive-patterns.md](references/sensitive-patterns.md) 获取检测模式，扫描文件内容：

1. **密码检测** — `password=`、`pwd=`、`passwd=` 等赋值模式
2. **密钥检测** — `private_key`、`secret_key`、`API_KEY` 等赋值 + 高熵字符串 + `process.env` 赋值
3. **Token 检测** — Bearer token、JWT、AWS AK/SK 等模式
4. **个人信息** — 手机号（11位/带国家码）、身份证号（18位）正则匹配

所有匹配结果脱敏显示（如 `138****1234`）。

**本地模式差异**：扫描文件全量内容。使用 `grep -n -E <pattern> <file>` 逐文件扫描，pattern 来自 references/sensitive-patterns.md。

**扫描命令**：

```bash
# 密码检测
grep -n -E '(?i)(password|passwd|pwd)\s*[=:]\s*['"'"'"][^'"'"'"}]{3,}['"'"'"]' <files>

# 密钥检测
grep -n -E '(?i)(private_key|secret_key|api_key|access_key)\s*[=:]\s*['"'"'"][^'"'"'"}]{8,}['"'"'"]' <files>

# Token 检测
grep -n -E 'Bearer\s+[A-Za-z0-9\-._~+/]+=*|eyJ[A-Za-z0-9\-._~+/]+=*\.' <files>

# 手机号检测
grep -n -E '1[3-9][0-9]{9}' <files>

# 身份证号检测
grep -n -E '[1-9][0-9]{5}(19|20)[0-9]{2}(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])[0-9]{3}[0-9Xx]' <files>

# process.env 敏感赋值检测
grep -n -E 'process\.env\.\w+\s*=\s*['"'"'"][^'"'"'"}]{3,}['"'"'"]' <files>
```

排除测试文件（文件名含 test/spec/mock/fixture）。

输出：PASS / FAIL + 匹配内容（脱敏）

### 结果汇总

汇总三阶段结果，输出统一报告：

```
═══════════════════════════════════════
  Quality Gate Report
═══════════════════════════════════════

  Files scanned: 12 (Java:5  C++:3  Python:4)
  Lines changed: +342  -89

  ┌─────────────────┬──────┬──────────┐
  │ Gate            │ Result│ Issues   │
  ├─────────────────┼──────┼──────────┤
  │ Code Standards  │ FAIL │ 3 errors │
  │ Unit Test       │ PASS │ 0 errors │
  │ Sensitive Info  │ PASS │ 0 errors │
  └─────────────────┴──────┴──────────┘

  Overall: ✗ FAIL

─────────────────────────────────────
  [FAIL] Code Standards
─────────────────────────────────────
  1. [格式] src/Main.java:42 - 缩进不一致(混用空格和Tab)
  2. [命名] src/utils.py:15 - 函数名不符合snake_case: getUserID
  3. [复杂度] src/Parser.cpp:88 - 圈复杂度12超过阈值10
─────────────────────────────────────
  Fix suggestions:
  1. 统一使用4空格缩进
  2. 重命名为 get_user_id
  3. 拆分 parse_statement() 为更小的子方法
─────────────────────────────────────
```

### 报告生成

本地路径模式下，结果汇总之后**强制**生成 Markdown 格式的执行报告文件，不可关闭。

| 路径参数 | 服务名 |
|---------|--------|
| `D:/project/order-service` | `order-service` |
| `../my-app/src` | `src` |
| `/home/user/payment-gateway` | `payment-gateway` |

**文件命名**：`{服务名}_YYYYMMDD_HHmmss.md`

**存放位置**：被扫描目录的根路径下。如扫描 `D:/project/order-service`，报告写入 `D:/project/order-service/order-service_20260424_143025.md`

**服务名提取**：取本地路径参数的 basename 作为服务名。

**报告内容**：

````markdown
# Quality Gate Report

## 基本信息
- 服务名：order-service
- 扫描时间：2026-04-24 14:30:25
- 扫描路径：D:/project/order-service
- 扫描模式：本地路径模式
- 文件统计：Java:5  C++:3  Python:4  共12个文件

## 门禁结果汇总

| 门禁 | 结果 | 问题数 |
|------|------|--------|
| Code Standards | FAIL | 3 |
| Unit Test | PASS | 0 |
| Sensitive Info | PASS | 0 |

**Overall: FAIL**

## 门禁详情

### Code Standards — FAIL
1. [格式] src/Main.java:42 - 缩进不一致(混用空格和Tab)
2. [命名] src/utils.py:15 - 函数名不符合snake_case: getUserID
3. [复杂度] src/Parser.cpp:88 - 圈复杂度12超过阈值5

### Unit Test — PASS
无问题

### Sensitive Info — PASS
无问题

## 修复建议

1. 统一使用4空格缩进
2. 重命名为 get_user_id
3. 拆分 parse_statement() 为更小的子方法
````

**生成逻辑**：

1. 从扫描路径提取 basename 作为服务名
2. 获取当前时间，格式化为 `YYYYMMDD_HHmmss`
3. 组装报告文件名：`{服务名}_{时间}.md`
4. 按上述模板组装报告内容，填入实际数据
5. 使用 Write 工具将报告写入被扫描目录根路径
6. 输出 `[INFO] 报告已生成: {完整文件路径}`

**降级处理**：

| 场景 | 处理方式 |
|------|---------|
| 文件写入失败（权限不足等） | WARN 提示，不影响门禁结果 |## 判定规则

| 阶段 | FAIL 条件 | 严重程度 |
|------|----------|---------|
| 代码规范 | 任何规则违反 | ERROR |
| 单元测试 | 新增测试通过率 < 90% 或缺少测试 | ERROR |
| 敏感信息 | 任何敏感信息匹配 | CRITICAL |

三个阶段任一 FAIL → Overall FAIL。

## 错误处理

| 场景 | 处理方式 |
|------|---------|
| 无未提交变更 | 输出 "No changes detected"，PASS |
| 语言无法识别 | 跳过该文件的代码规范检查 |
| 无测试框架配置 | WARN 跳过单元测试门禁，不阻塞 |
| 测试执行失败 | 区分"测试未通过"vs"框架启动失败" |

### 本地模式错误处理

| 场景 | 处理方式 |
|------|---------|
| 路径不存在 | 输出 ERROR，终止执行 |
| 路径不是目录 | 输出 ERROR，终止执行 |
| 目录下无支持语言的文件 | 输出 "No supported files found"，PASS |
| --since 日期格式无效 | 输出 ERROR 提示格式应为 YYYY-MM-DD，终止执行 |
| 文件读取权限不足 | WARN 跳过该文件，继续检查其余文件 |
| 扫描文件数量超过 500 | WARN 提示文件过多，建议缩小目录范围或使用 --since |

## 参考

- 读取 [code-standards.md](references/code-standards.md) 了解各语言的代码规范规则。
- 读取 [sensitive-patterns.md](references/sensitive-patterns.md) 了解敏感信息检测的正则模式库。
- 读取 [default-config.md](references/default-config.md) 了解 `.quality-gate.yaml` 的完整字段说明和默认值。
- 读取 [p3c-rules.md](references/p3c-rules.md) 了解阿里巴巴 P3C Java 规范规则索引（仅 Java 文件适用）。
