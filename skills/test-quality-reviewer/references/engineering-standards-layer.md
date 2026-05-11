# 工程代码规范层审查规则

工程规范层（权重 25%）决定测试代码的可读性与扩展性。这一层审查测试是否具备良好的结构和维护性。

## 准则 7：Given-When-Then 结构（权重 12%）

### 核心要求

代码必须符合 **Given (预设业务上下文) → When (触发单一业务行为) → Then (断言业务结果)** 的行为驱动结构。

### 审查要点

1. **结构划分**
   - 通过注释或空行明确划分三个区块
   - 每个区块职责单一
   - 区块边界清晰可识别

2. **Given 区块要求**
   - 构建业务上下文（对象、状态、配置）
   - 设定前置条件
   - 准备输入数据

3. **When 区块要求**
   - 触发**单一**业务行为
   - 不混入多次无关执行操作
   - 清晰的触发点标识

4. **Then 区块要求**
   - 断言业务结果和状态流转
   - 不混入新的执行操作
   - 断言与业务行为直接关联

### 红线行为（直接扣 12 分）

- 逻辑混杂，无法区分三区块
- When 阶段混入多次执行操作
- Then 阶段混入新的业务行为

### 正例演示

```java
@Test
void should_applyMemberDiscount_whenMemberLevelIsGold() {
    // ==================== Given ====================
    // 商户配置：金牌会员折扣 10%
    Merchant merchant = Merchant.builder()
        .id("M001")
        .memberLevel(MemberLevel.GOLD)
        .discountRate(BigDecimal.valueOf(0.10))
        .build();
    
    // 订单数据：商品总价 1000 元
    Order order = Order.builder()
        .merchantId("M001")
        .totalPrice(BigDecimal.valueOf(1000))
        .build();
    
    // ==================== When ====================
    // 应用会员折扣
    BigDecimal finalPrice = discountService.apply(order, merchant);
    
    // ==================== Then ====================
    // 验证折扣计算结果
    assertThat(finalPrice)
        .isEqualByComparingTo(BigDecimal.valueOf(900));
    
    // 验证折扣记录
    assertThat(order.getAppliedDiscount())
        .isEqualByComparingTo(BigDecimal.valueOf(100));
}
```

### 反例警示

```java
@Test
void testBadStructure() {
    Order order = new Order();
    order.setPrice(100);
    BigDecimal result = service.calculate(order); // 混杂
    order.setStatus(PENDING); // When 后又改状态 ❌
    assertThat(result).isNotNull();
    service.validate(order); // Then 后又执行 ❌
    assertThat(order.getStatus()).isEqualTo(VALIDATED);
}
```

---

## 准则 8：参数化与去重（权重 8%）

### 核心要求

同一业务行为在不同输入下的期望，优先使用参数化测试表达，避免复制粘贴冗余。

### 审查要点

1. **参数化适用场景**
   - 相同逻辑、不同输入输出组合
   - 边界值批量验证
   - 同一规则的多种数据场景

2. **参数化实现方式**
   - 使用 `@ParameterizedTest`
   - 使用 `@ValueSource`、`@CsvSource`、`@MethodSource`
   - 保持测试方法名通用

3. **冗余检测标准**
   - 相似方法名（仅数据不同）
   - 相似代码结构（仅参数值不同）
   - 超过 3 个相似测试方法

### 红线行为（扣 8 分）

- 大量"复制粘贴、仅改数据"的冗余用例
- 相同逻辑写了 5+ 个独立测试方法
- 边界值逐一独立测试而非参数化

### 正例演示

```java
@ParameterizedTest
@CsvSource({
    "100, GOLD,   90.00",   // 金牌会员 10% 折扣
    "100, SILVER, 95.00",   // 银牌会员 5% 折扣
    "100, NORMAL, 100.00",  // 普通会员无折扣
    "0,   GOLD,    0.00",   // 零金额边界
    "-100, GOLD,   -100.00" // 负金额边界
})
void should_calculateDiscount_correctly_forDifferentMemberLevels(
    BigDecimal price,
    MemberLevel level,
    BigDecimal expectedPrice
) {
    // Given
    Order order = Order.builder().totalPrice(price).build();
    Merchant merchant = Merchant.builder().memberLevel(level).build();
    
    // When
    BigDecimal result = discountService.calculate(order, merchant);
    
    // Then
    assertThat(result).isEqualByComparingTo(expectedPrice);
}
```

### 反例警示

```java
// 冗余代码
@Test
void testDiscountGold() {
    Order order = Order.builder().totalPrice(BigDecimal.valueOf(100)).build();
    Merchant merchant = Merchant.builder().memberLevel(GOLD).build();
    assertThat(service.calculate(order, merchant)).isEqualTo(90);
}

@Test
void testDiscountSilver() {
    Order order = Order.builder().totalPrice(BigDecimal.valueOf(100)).build();
    Merchant merchant = Merchant.builder().memberLevel(SILVER).build();
    assertThat(service.calculate(order, merchant)).isEqualTo(95);
}

@Test
void testDiscountNormal() {
    Order order = Order.builder().totalPrice(BigDecimal.valueOf(100)).build();
    Merchant merchant = Merchant.builder().memberLevel(NORMAL).build();
    assertThat(service.calculate(order, merchant)).isEqualTo(100);
}

// 三个方法几乎相同，仅会员级别和期望值不同 ❌
```

---

## 准则 9：测试金字塔定位（权重 5%）

### 核心要求

测试应符合"多、快、便宜"的特征，定位清晰，不越级。

### 审查要点

1. **测试金字塔层级**
   - **单元测试**：最小粒度、秒级执行、隔离依赖
   - **集成测试**：多模块协作、分钟级执行、有限依赖
   - **端到端测试**：完整链路、分钟/小时级执行、真实环境

2. **单测特征识别**
   - 测试单个类或方法
   - 不依赖外部系统（或用 Mock/Fake 替代）
   - 执行时间 < 100ms

3. **层级越级检测**
   - 单测调用了 5+ 个真实依赖
   - 单测链路过长（跨 3+ 层调用）
   - 单测需要启动外部服务

### 红线行为（扣 5 分）

- 单测变成宽链路测试
- 单测依赖真实数据库/网络
- 未标记为 Integration Test 但实际是集成测试

### 正例演示

```java
// 正确的单测定位
class CalculatorTest {
    @Test
    void should_addCorrectly() {
        Calculator calc = new Calculator();
        assertThat(calc.add(1, 2)).isEqualTo(3); // 纯逻辑，毫秒级
    }
}

// 正确的集成测试标记
@Tag("integration")
class PaymentIntegrationTest {
    @Test
    void should_processPayment_throughRealGateway() {
        // 使用真实网关，明确标记为集成测试
    }
}
```

### 反例警示

```java
// 单测变成集成测试
class OrderServiceTest {
    @Test
    void testCreateOrder() {
        OrderService service = new OrderService(
            realRepository,     // 真实数据库 ❌
            realPaymentGateway, // 真实网关 ❌
            realMessageQueue    // 真实消息队列 ❌
        );
        // 链路过长，跨 Repository → Gateway → MQ ❌
        service.createOrder(request);
    }
}
```

---

## 工程规范层评分汇总

| 准则 | 权重 | 最高分 | 扣分触发 |
|------|------|--------|----------|
| Given-When-Then 结构 | 12% | 12 | 逻辑混杂、区块不清 |
| 参数化与去重 | 8% | 8 | 大量复制粘贴冗余 |
| 测试金字塔定位 | 5% | 5 | 单测越级成集成测试 |

**工程规范层满分：25 分**