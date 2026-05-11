# 业务价值层审查规则

业务价值层（权重 40%）决定测试是否有存在的意义。这一层审查测试是否真正保护业务逻辑，而非仅仅"跑起来"。

## 准则 1：业务契约对齐（权重 15%）

### 核心要求

测试用例必须映射真实的业务场景（BDD），而非简单的 CRUD 验证。每个测试方法应代表一个完整的业务行为。

### 审查要点

1. **场景命名**
   - 测试方法名应描述业务场景，而非技术操作
   - 推荐：`test_shouldRejectPayment_whenAmountExceedsLimit()`
   - 反例：`testProcess()`、`testMethod1()`

2. **业务语境剥离**
   - 测试代码应体现"谁在什么场景下做什么"
   - 应有清晰的业务主体（用户、商户、系统）
   - 应有明确的业务触发条件

3. **需求追溯**
   - 测试应能追溯到需求文档或 PR 描述
   - 若无文档，应能从代码反向推导出业务意图

### 红线行为（直接扣 10 分）

- 一镜到底的 `testProcess()`，毫无场景剥离感
- 测试名与业务无关（如 `test1()`、`testSuccess()`）
- 只验证代码执行路径，不验证业务结果

### 正例演示

```java
@Test
void should_rejectPayment_whenAmountExceedsDailyLimit() {
    // Given: 商户日限额为 10000 元，当前已累计 8000 元
    Merchant merchant = Merchant.builder()
        .dailyLimit(BigDecimal.valueOf(10000))
        .dailyUsed(BigDecimal.valueOf(8000))
        .build();
    
    PaymentRequest request = PaymentRequest.builder()
        .amount(BigDecimal.valueOf(3000)) // 超额
        .merchantId(merchant.getId())
        .build();
    
    // When: 发起支付
    PaymentResult result = paymentService.process(request);
    
    // Then: 支付被拒绝，返回限额超限错误
    assertThat(result.getStatus()).isEqualTo(PaymentStatus.REJECTED);
    assertThat(result.getErrorCode()).isEqualTo("DAILY_LIMIT_EXCEEDED");
}
```

### 反例警示

```java
@Test
void testProcess() {
    PaymentService service = new PaymentService();
    service.process(new PaymentRequest()); // 没有业务语境
    // 没有断言，或断言不体现业务结果
}
```

---

## 准则 2：边界与异常覆盖（权重 15%）

### 核心要求

基于推导出的基准，严格检查是否覆盖了核心业务边界及异常路径。

### 审查要点

1. **业务边界覆盖**
   - 金额边界：最小值、最大值、零值、负值
   - 时间边界：过期、超时、截止时间
   - 状态边界：状态流转的合法/非法转换
   - 数量边界：空集合、单条、批量上限

2. **异常路径覆盖**
   - 业务异常：`BusinessException`、`ValidationException`
   - 系统异常：网络超时、数据库异常
   - 边界触发异常：超限、过期、非法状态

3. **控制流完整性**
   - 每个 `if-else` 分支应有对应测试
   - 每个 `throw` 语句应有触发验证
   - 每个状态流转应有完整路径测试

### 红线行为（直接扣 15 分）

- 只测 Happy Path，错误处理分支零覆盖
- 所有异常路径用 `throws Exception` 绕过
- 边界值测试缺失（如限额、过期时间）

### 正例演示

```java
// Happy Path
@Test
void should_completePayment_whenAmountWithinLimit() { ... }

// 边界值测试
@Test
void should_rejectPayment_whenAmountEqualsDailyLimit() { ... }

@Test
void should_rejectPayment_whenAmountExceedsDailyLimit() { ... }

// 异常路径测试
@Test
void should_throwValidationException_whenMerchantIsInactive() { ... }

@Test
void should_handleTimeout_whenPaymentGatewayNotResponding() { ... }
```

### 反例警示

```java
@Test
void testProcessSuccess() {
    // 只测成功场景，所有异常被忽略
    PaymentResult result = service.process(validRequest);
    assertThat(result).isNotNull(); // 仅验证非空
}
```

---

## 准则 3：业务断言深度（权重 10%）

### 核心要求

必须断言业务的核心状态变化或最终计算结果，而非敷衍的存在性检查。

### 审查要点

1. **状态断言**
   - 验证业务对象的状态变化
   - 验证状态流转的正确性
   - 验证最终状态是否符合业务预期

2. **数值断言**
   - 验证金额、数量、比例的计算结果
   - 验证精度和舍入规则
   - 验证聚合统计的准确性

3. **行为后果断言**
   - 验证副作用（如日志记录、消息发送）
   - 验证关联数据的变化
   - 验证业务规则的执行结果

### 红线行为（直接扣 10 分）

- 敷衍的 `assertNotNull`
- 仅验证方法调用（Mock verify），不关心数据变化
- 断言底层实现细节而非业务结果

### 正例演示

```java
// 状态断言
assertThat(result.getStatus()).isEqualTo(PaymentStatus.COMPLETED);

// 数值断言（带精度）
assertThat(result.getFinalAmount())
    .isEqualByComparingTo(BigDecimal.valueOf(99.50));

// 业务规则断言
assertThat(merchant.getDailyUsed())
    .isEqualByComparingTo(
        merchant.getDailyUsedBefore().add(request.getAmount())
    );
```

### 反例警示

```java
// 敷衍断言
assertThat(result).isNotNull();
assertThat(result.getId()).isNotNull();

// 仅验证调用，不关心结果
verify(paymentGateway).process(any());
```

---

## 业务价值层评分汇总

| 准则 | 权重 | 最高分 | 扣分触发 |
|------|------|--------|----------|
| 业务契约对齐 | 15% | 15 | 场景剥离缺失、命名无关业务 |
| 边界与异常覆盖 | 15% | 15 | Happy Path 唯一、边界零覆盖 |
| 业务断言深度 | 10% | 10 | 敷衍 assertNotNull、仅验证调用 |

**业务价值层满分：40 分**

若任一准则触发红线，该准则直接记 0 分。