# Quality Gate 使用手册

## 简介

代码质量门禁（`quality-gate`）是一个 Claude Code 技能插件，在代码提交前对新增代码执行三阶段质量检查，输出 PASS/FAIL 报告。

## 快速开始

### 1. 确认插件已加载

在 Claude Code 中输入 `/` 查看可用技能列表，确认 `quality-gate` 出现在列表中。

如果未出现，重启 Claude Code 会话使其重新扫描插件目录。

### 2. 手动执行门禁检查

**本地路径模式**：

```
/quality-gate D:/project/src
```

扫描指定目录下所有支持语言的文件，执行三阶段门禁检查。

### 3. 指定检查范围

```bash
# 只运行代码规范门禁
/quality-gate D:/project/src --gate code-standards

# 只运行单元测试门禁
/quality-gate D:/project/src --gate unit-test

# 只运行敏感信息门禁
/quality-gate D:/project/src --gate sensitive-info

# 按修改时间过滤（只检查 2026-01-01 后修改的文件）
/quality-gate D:/project/src --since 2026-01-01
```

## 三阶段门禁说明

### 阶段 1：代码规范门禁

检查新增代码是否符合编码规范：

| 检查项 | 说明 |
|--------|------|
| 格式检查 | 缩进一致性、尾随空格、行尾格式 |
| 命名检查 | 类名/方法名/变量名是否符合语言惯例 |
| 无用代码 | 未使用 import/include、空 catch/except、注释代码块 |
| 圈复杂度 | 函数复杂度超过 10 则 FAIL |

### 阶段 2：单元测试门禁

检查新增代码的测试覆盖情况：

| 检查项 | 说明 |
|--------|------|
| 测试文件匹配 | 变更源文件是否有对应测试文件 |
| 测试覆盖率 | 公共方法是否有测试用例 |
| 测试通过率 | 新增测试通过率 ≥ 90% |

**降级策略**：项目无测试框架时自动跳过，不阻塞。

### 阶段 3：敏感信息门禁

扫描 diff 内容中的敏感信息：

| 检测项 | 示例 |
|--------|------|
| 密码 | `password = "abc123"` |
| 密钥 | `secret_key = "sk-..."` |
| Token | `Bearer eyJhbG...` |
| 手机号 | `13812341234` |
| 身份证号 | `110101199001011234` |

匹配结果脱敏显示，如 `138****1234`。

## 报告示例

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

## 执行报告文件

本地路径模式下，门禁检查完成后自动在**被扫描目录的根路径**下生成 Markdown 格式的执行报告文件。

**文件命名**：`{服务名}_YYYYMMDD_HHmmss.md`

- 服务名取扫描路径的 basename（如 `D:/project/order-service` → `order-service`）
- 时间为报告生成时的本地时间

**示例**：

```bash
# 执行
/quality-gate D:/project/order-service

# 自动生成报告文件
D:/project/order-service/order-service_20260424_143025.md
```

**报告内容包含**：

| 部分 | 说明 |
|------|------|
| 基本信息 | 服务名、扫描时间、扫描路径、扫描模式、文件统计 |
| 门禁结果汇总 | 各门禁 PASS/FAIL 及问题数 |
| 门禁详情 | 每个门禁的具体违规项 |
| 修复建议 | FAIL 项的修复建议 |

## 配置文件

在项目根目录创建 `.quality-gate.yaml` 自定义门禁行为。文件不存在时使用默认配置。

### 完整配置

```yaml
version: "1.0"

# 代码规范门禁
code-standards:
  enabled: true
  languages:
    java:
      indent: 4_spaces
      naming: camelCase
      max_complexity: 10
    cpp:
      indent: 4_spaces
      naming: snake_case
      max_complexity: 10
    python:
      indent: 4_spaces
      naming: snake_case
      max_complexity: 10

# 单元测试门禁
unit-test:
  enabled: true
  min_pass_rate: 0.9
  frameworks:
    java: maven
    cpp: gtest
    python: pytest

# 敏感信息门禁
sensitive-info:
  enabled: true
  block_on_detect: true
  patterns:
    - password
    - private_key
    - api_key
    - phone_cn
    - id_card_cn
  custom_patterns: []
```

### 最小配置（仅敏感信息检查）

```yaml
version: "1.0"

code-standards:
  enabled: false

unit-test:
  enabled: false

sensitive-info:
  enabled: true
  patterns:
    - password
    - private_key
    - phone_cn
```

### 自定义检测模式

```yaml
sensitive-info:
  custom_patterns:
    - name: "内部系统Token"
      pattern: "INT-TK-[A-Za-z0-9]{32}"
      severity: "HIGH"
```

### 可用 patterns 值

| 值 | 说明 |
|----|------|
| `password` | 密码赋值检测 |
| `private_key` | 密钥和私钥检测 |
| `api_key` | API Key 检测 |
| `phone_cn` | 中国手机号检测 |
| `id_card_cn` | 中国身份证号检测 |
| `bearer_token` | Bearer Token 检测 |
| `jwt` | JWT Token 检测 |
| `aws_key` | AWS AK/SK 检测 |
| `high_entropy` | 高熵字符串检测 |

## Hook 自动触发

通过 `settings.json` 可配置 Hook 自动触发（配置方式参考 Claude Code 文档）。

## 支持语言

| 语言 | 文件扩展名 | 方法命名 | 测试文件 |
|------|-----------|---------|---------|
| Java | `.java` | camelCase | `*Test.java` |
| C++ | `.cpp .h .hpp .c .cc` | snake_case | `*test.cpp` |
| Python | `.py` | snake_case | `test_*.py` |
| TypeScript | `.ts .tsx` | camelCase | `*.test.ts` `*.spec.ts` |

## 错误处理

| 场景 | 处理方式 |
|------|---------|
| 非 git 仓库或路径不存在 | 输出 ERROR，终止执行 |
| 无未提交变更 | 输出 "No changes detected"，PASS |
| 文件语言无法识别 | 跳过代码规范检查 |
| 项目无测试框架 | WARN 跳过单元测试门禁，不阻塞 |
| 测试框架启动失败 | 区分"测试未通过"与"框架故障" |

### 本地模式错误处理

| 场景 | 处理方式 |
|------|---------|
| 路径不存在 | ERROR，终止执行 |
| 路径不是目录 | ERROR，终止执行 |
| 无支持语言文件 | "No supported files found"，PASS |
| --since 格式错误 | ERROR，提示 YYYY-MM-DD 格式 |
| 文件权限不足 | WARN 跳过，继续其余文件 |
| 文件超过 500 | WARN，建议缩小范围 |

## 判定规则

| 门禁 | FAIL 条件 | 严重程度 |
|------|----------|---------|
| 代码规范 | 任何规则违反 | ERROR |
| 单元测试 | 通过率 < 90% 或缺少测试 | ERROR |
| 敏感信息 | 任何敏感信息匹配 | CRITICAL |

**任一阶段 FAIL → Overall FAIL**

## 本地模式工具说明

本地模式统一使用 Bash + POSIX 标准命令，确保跨宿主环境行为一致：

| 操作 | 命令 |
|------|------|
| 目录扫描 | `find <path> -type f \( -name "*.java" -o -name "*.py" \) -not -path "*/node_modules/*"` |
| 时间过滤 | `find <path> -type f -newermt "YYYY-MM-DD"` |
| 文件读取 | `cat -n <file>` |
| 敏感信息扫描 | `grep -n -E <pattern> <file>` |
| 圈复杂度 | 源码静态分析（读取函数体计算分支路径数） |
| 单元测试 | 自动检测 maven/gradle/pytest/gtest 并执行 |

Windows 环境需安装 Git for Windows（提供 Git Bash）。

## 文件结构

```
05-plugins/quality-gate/
├── .claude-plugin/
│   └── plugin.json               # 插件清单
├── commands/
│   └── check.md                  # /quality-gate:check 命令入口
├── workflows/
│   └── quality-gate.md           # 工作流定义
├── skills/
│   └── quality-gate/
│       ├── SKILL.md              # 主技能定义
│       ├── agents/
│       │   └── openai.yaml       # Agent 接口配置
│       └── references/
│           ├── code-standards.md # 代码规范详细规则
│           ├── sensitive-patterns.md # 敏感信息检测模式库
│           └── default-config.md # 配置文件完整参考
└── README.md
```
