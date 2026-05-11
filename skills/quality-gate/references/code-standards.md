# 代码规范规则参考

本文档定义 quality-gate 阶段1（代码规范门禁）的检查规则，按语言分组。

---

## 通用规则

以下规则适用于所有语言：

- 每行不超过 120 字符
- 文件末尾保留一个空行
- 禁止行尾空格
- 禁止混用 Tab 和空格缩进

---

## Java 规则

### 缩进与格式

| 规则 | 要求 |
|------|------|
| 缩进 | 4 空格 |
| 大括号 | 左大括号不换行（K&R 风格） |
| 每行一条语句 | 是 |
| 行宽上限 | 120 字符 |

### 命名规范

| 类型 | 风格 | 示例 |
|------|------|------|
| 类名 | PascalCase | `PaymentService` |
| 方法名 | camelCase | `processPayment` |
| 变量名 | camelCase | `orderCount` |
| 常量名 | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| 包名 | 全小写 | `com.example.payment` |

### 无用代码检测

| 检查项 | 说明 |
|--------|------|
| 未使用 import | import 声明未被引用 |
| 空catch块 | `catch (Exception e) {}` 无任何处理 |
| 注释掉的代码块 | 连续 3 行以上被注释的代码 |
| 未使用变量 | 声明但未引用的局部变量 |

### 圈复杂度

- 阈值：≤ 10
- 计算方式：函数内 if/else/for/while/case/&&/|| 每出现一次 +1，基础值 1
- 超过阈值时建议拆分为更小的子方法

---

## C++ 规则

### 缩进与格式

| 规则 | 要求 |
|------|------|
| 缩进 | 4 空格 |
| 大括号 | 左大括号不换行（K&R 风格）或换行（Allman 风格），项目内统一即可 |
| 每行一条语句 | 是 |
| 行宽上限 | 120 字符 |

### 命名规范

| 类型 | 风格 | 示例 |
|------|------|------|
| 类名/结构体 | PascalCase | `PaymentService` |
| 函数名 | snake_case | `process_payment` |
| 变量名 | snake_case | `order_count` |
| 常量名 | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| 宏定义 | UPPER_SNAKE_CASE | `PAYMENT_TIMEOUT` |
| 命名空间 | snake_case | `payment_system` |

### 无用代码检测

| 检查项 | 说明 |
|--------|------|
| 未使用 #include | include 的头文件未被引用 |
| 空catch块 | `catch (...) {}` 无任何处理 |
| 注释掉的代码块 | 连续 3 行以上被注释的代码 |
| 未使用变量 | 声明但未引用的局部变量 |

### 圈复杂度

- 阈值：≤ 10
- 计算方式同 Java
- 超过阈值时建议拆分函数

---

## Python 规则

### 缩进与格式

| 规则 | 要求 |
|------|------|
| 缩进 | 4 空格 |
| 行宽上限 | 120 字符 |
| 空行规范 | 顶层函数/类定义之间 2 个空行，方法之间 1 个空行 |

### 命名规范

| 类型 | 风格 | 示例 |
|------|------|------|
| 类名 | PascalCase | `PaymentService` |
| 函数名 | snake_case | `process_payment` |
| 变量名 | snake_case | `order_count` |
| 常量名 | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| 模块名 | snake_case | `payment_service` |

### 无用代码检测

| 检查项 | 说明 |
|--------|------|
| 未使用 import | import 声明未被引用 |
| 空except块 | `except:` 或 `except Exception:` 无任何处理 |
| 注释掉的代码块 | 连续 3 行以上被注释的代码 |
| 未使用变量 | 声明但未引用的局部变量（`_` 开头除外） |
| pass 语句 | 类/函数体仅含 pass 的占位代码 |

### 圈复杂度

- 阈值：≤ 10
- 计算方式同 Java
- 超过阈值时建议拆分函数

---

## TypeScript 规则

### 缩进与格式

| 规则 | 要求 |
|------|------|
| 缩进 | 2 空格 |
| 大括号 | 左大括号不换行 |
| 每行一条语句 | 是 |
| 行宽上限 | 120 字符 |
| 分号 | 行尾分号（项目内统一即可） |
| 引号 | 单引号优先（项目内统一即可） |

### 命名规范

| 类型 | 风格 | 示例 |
|------|------|------|
| 类名/接口名 | PascalCase | `PaymentService`、`IConfig` |
| 函数名 | camelCase | `processPayment` |
| 变量名 | camelCase | `orderCount` |
| 常量名 | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| 枚举名 | PascalCase | `PaymentStatus` |
| 枚举值 | PascalCase | `PaymentStatus.Completed` |
| 类型别名 | PascalCase | `PaymentResult` |
| 文件名 | camelCase 或 kebab-case | `paymentService.ts` |

### 无用代码检测

| 检查项 | 说明 |
|--------|------|
| 未使用 import | import 声明未被引用 |
| 未使用变量 | 声明但未引用的变量（`_` 前缀除外） |
| 空 catch 块 | `catch (e) {}` 无任何处理 |
| 注释掉的代码块 | 连续 3 行以上被注释的代码 |
| console.log | 生产代码中遗留的调试日志 |

### 圈复杂度

- 阈值：≤ 10
- 计算方式：函数内 if/else/for/while/case/&&/??/?. 每出现一次 +1，基础值 1
- 超过阈值时建议拆分为更小的子方法

---

## 圈复杂度计算示例

```
基础复杂度 = 1

if (a > 0)         → +1
    if (b > 0)     → +1
        ...
    else           → +1（else 算一个分支）
elif (a < 0)       → +1
    for x in list: → +1
        ...
else                → +1

总复杂度 = 1 + 10 = 11（超过阈值 10，FAIL）
```

建议拆分策略：
- 提取条件判断为独立函数
- 使用策略模式替代多重 if-else
- 使用早返回（guard clause）减少嵌套
