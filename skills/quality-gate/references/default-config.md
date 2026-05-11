# .quality-gate.yaml 配置参考

本文档说明质量门禁配置文件的完整字段、默认值和使用方式。

---

## 使用方式

在项目根目录创建 `.quality-gate.yaml` 文件。如果文件不存在，所有门禁使用默认配置运行。

---

## 完整配置示例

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

# P3C Java 规范门禁
p3c:
  enabled: true
  mode: auto
  jar_path: ""
  severity_threshold: major
```

---

## 字段说明

### 顶层字段

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `version` | string | `"1.0"` | 配置文件版本号 |

### code-standards

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | boolean | `true` | 是否启用代码规范门禁 |
| `languages` | object | — | 按语言配置，见下表 |

#### languages 下的语言配置

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `indent` | string | `4_spaces` | 缩进风格，可选：`2_spaces`、`4_spaces`、`tab` |
| `naming` | string | 按语言 | 默认命名风格：java=`camelCase`，cpp/python=`snake_case` |
| `max_complexity` | integer | `10` | 圈复杂度阈值，超过则 FAIL |

#### 支持的语言键名

- `java` — Java 源文件（.java）
- `cpp` — C/C++ 源文件（.cpp, .h, .hpp, .c, .cc）
- `python` — Python 源文件（.py）

### unit-test

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | boolean | `true` | 是否启用单元测试门禁 |
| `min_pass_rate` | float | `0.9` | 最低测试通过率（0.0-1.0） |
| `frameworks` | object | — | 按语言指定测试框架 |

#### frameworks 下的框架配置

| 语言 | 可选框架 | 自动检测方式 |
|------|---------|-------------|
| `java` | `maven`、`gradle` | 检测 pom.xml / build.gradle |
| `cpp` | `gtest`、`catch2` | 检测 CMakeLists.txt / Makefile 中的链接库 |
| `python` | `pytest`、`unittest` | 检测 pytest.ini / setup.cfg / pyproject.toml |

### sensitive-info

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | boolean | `true` | 是否启用敏感信息门禁 |
| `block_on_detect` | boolean | `true` | 检测到敏感信息时是否阻断提交 |
| `patterns` | array | 全部 | 启用的检测模式列表，可选值见下表 |
| `custom_patterns` | array | `[]` | 用户自定义正则表达式数组 |

#### patterns 可选值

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

#### custom_patterns 格式

```yaml
custom_patterns:
  - name: "内部系统Token"
    pattern: "INT-TK-[A-Za-z0-9]{32}"
    severity: "HIGH"
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 模式名称 |
| `pattern` | string | 正则表达式 |
| `severity` | string | 严重级别：`CRITICAL`、`HIGH`、`MEDIUM` |

### p3c

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | boolean | `true` | 是否启用 P3C 检查（仅对 Java 文件生效） |
| `mode` | string | `auto` | 检查模式：`auto`（工具优先，不可用时规则兜底）；`tool`（仅工具，不可用时降级）；`rules`（仅规则模式） |
| `jar_path` | string | `""` | p3c-pmd.jar 路径，为空则检查 `P3C_JAR` 环境变量，再为空则使用默认位置 `~/.quality-gate/p3c-pmd-2.1.1-jar-with-dependencies.jar`（不存在时脚本自动下载） |
| `severity_threshold` | string | `major` | 阻断级别：`blocker`（仅 Blocker 级别 FAIL）；`critical`（Blocker+Critical FAIL）；`major`（全部级别均 FAIL） |

---

## 最小配置示例

仅启用敏感信息门禁：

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

## 禁用门禁

临时跳过某个门禁：设置 `enabled: false`。也可以在运行时通过 `--gate` 参数只执行指定门禁。

## P3C 配置示例

使用 p3c-pmd 工具模式：

```yaml
p3c:
  enabled: true
  mode: tool
  jar_path: "/opt/p3c-pmd-2.1.1-jar-with-dependencies.jar"
  severity_threshold: critical
```

禁用 P3C 检查：

```yaml
p3c:
  enabled: false
```
