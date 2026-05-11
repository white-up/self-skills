# 重构 Playbook

本文档提供典型测试问题的重构模式，供审查报告中的重构演示使用。

---

## 重构模式 1：业务契约对齐

### 问题：测试名无业务语义

**Before（问题代码）：**

```java
@Test
void testProcess() {
    PaymentService service = new PaymentService();
    PaymentRequest request = new PaymentRequest();
    service.process(request);
    // 无断言或断言不体现业务
}
```

**After（重构代码）：**

```java
@Test
void should_rejectPayment_whenAmountExceedsDailyLimit() {
    // ==================== Given ====================
    // 商户日限额配置
    Merchant merchant = Merchant.builder()
        .id("M001")
        .dailyLimit(BigDecimal.valueOf(10000))
        .dailyUsed(BigDecimal.valueOf(8000))
        .build();
    
    // 超额支付请求
    PaymentRequest request = PaymentRequest.builder()
        .merchantId("M001")
        .amount(BigDecimal.valueOf(3000)) // 8000 + 3000 > 10000
        .build();
    
    PaymentService service = new PaymentService(merchantRepository);
    
    // ==================== When ====================
    PaymentResult result = service.process(request);
    
    // ==================== Then ====================
    assertThat(result.getStatus()).isEqualTo(PaymentStatus.REJECTED);
    assertThat(result.getErrorCode()).isEqualTo("DAILY_LIMIT_EXCEEDED");
    assertThat(result.getErrorMessage()).contains("超出日限额");
}
```

**重构要点：**
- 方法名改为 `should_xxx_when_yxx` 格式，描述业务行为
- 补充业务上下文（限额配置、累计金额）
- 断言业务结果而非技术结果

---

## 重构模式 2：边界与异常覆盖

### 问题：仅测试 Happy Path

**Before（问题代码）：**

```java
@Test
void testCalculateDiscount() {
    BigDecimal discount = service.calculate(MemberLevel.GOLD, 100);
    assertThat(discount).isEqualTo(10);
}
```

**After（重构代码）：**

```java
@ParameterizedTest
@CsvSource({
    "GOLD,   100, 10",    // Happy Path: 金牌会员正常折扣
    "SILVER, 100, 5",     // 其他会员级别
    "NORMAL, 100, 0",     // 无折扣边界
    "GOLD,   0,   0",     // 边界值: 零金额
    "GOLD,   -10, -1"     // 边界值: 负金额（异常场景）
})
void should_calculateDiscount_correctly_forAllMemberLevels(
    MemberLevel level,
    BigDecimal amount,
    BigDecimal expectedDiscount
) {
    // ==================== Given ====================
    Merchant merchant = Merchant.builder().memberLevel(level).build();
    
    // ==================== When ====================
    BigDecimal discount = service.calculate(merchant, amount);
    
    // ==================== Then ====================
    assertThat(discount).isEqualByComparingTo(expectedDiscount);
}

// 补充异常路径测试
@Test
void should_throwException_whenMemberLevelIsNull() {
    assertThatThrownBy(() -> service.calculate(null, BigDecimal.valueOf(100)))
        .isInstanceOf(IllegalArgumentException.class)
        .hasMessage("会员级别不能为空");
}
```

**重构要点：**
- 使用 `@ParameterizedTest` 覆盖多种输入组合
- 补充边界值测试（零值、负值）
- 补充异常路径测试（空值、非法状态）

---

## 重构模式 3：业务断言深度

### 问题：敷衍的 assertNotNull

**Before（问题代码）：**

```java
@Test
void testCreateOrder() {
    Order order = service.createOrder(request);
    assertThat(order).isNotNull();
    assertThat(order.getId()).isNotNull();
}
```

**After（重构代码）：**

```java
@Test
void should_createOrderWithCorrectStatus_whenRequestIsValid() {
    // ==================== Given ====================
    OrderRequest request = OrderRequest.builder()
        .merchantId("M001")
        .items(List.of(Item.of("P001", 100, 2)))
        .build();
    
    // ==================== When ====================
    Order order = service.createOrder(request);
    
    // ==================== Then ====================
    // 验证状态
    assertThat(order.getStatus()).isEqualTo(OrderStatus.CREATED);
    
    // 验证计算结果
    assertThat(order.getTotalPrice())
        .isEqualByComparingTo(BigDecimal.valueOf(200));
    
    // 验证业务规则
    assertThat(order.getMerchantId()).isEqualTo("M001");
    assertThat(order.getItems()).hasSize(1);
    assertThat(order.getCreatedAt()).isNotNull();
}
```

**重构要点：**
- 验证业务状态而非存在性
- 验证计算结果和精度
- 验证业务规则的执行结果

---

## 重构模式 4：测行为不测实现

### 问题：反射测试 private 方法

**Before（问题代码）：**

```java
@Test
void testPrivateCalculateMethod() throws Exception {
    PaymentService service = new PaymentService();
    Method method = PaymentService.class.getDeclaredMethod("calculateInternal", BigDecimal.class);
    method.setAccessible(true);
    BigDecimal result = (BigDecimal) method.invoke(service, BigDecimal.valueOf(100));
    assertThat(result).isEqualTo(BigDecimal.valueOf(10));
}
```

**After（重构代码）：**

```java
@Test
void should_applyDiscountCorrectly_whenAmountProvided() {
    // ==================== Given ====================
    PaymentService service = new PaymentService(discountCalculator);
    PaymentRequest request = PaymentRequest.builder()
        .amount(BigDecimal.valueOf(100))
        .memberLevel(MemberLevel.GOLD)
        .build();
    
    // ==================== When ====================
    // 通过公开方法间接验证内部逻辑
    PaymentResult result = service.process(request);
    
    // ==================== Then ====================
    // 验证公开方法的输出，而非内部实现
    assertThat(result.getFinalAmount())
        .isEqualByComparingTo(BigDecimal.valueOf(90));
    assertThat(result.getAppliedDiscount())
        .isEqualByComparingTo(BigDecimal.valueOf(10));
}
```

**重构要点：**
- 删除反射调用，改为调用公开方法
- 通过公开方法的输出间接验证内部逻辑
- 不依赖内部实现路径

---

## 重构模式 5：克制 Mock

### 问题：Mock 纯计算逻辑

**Before（问题代码）：**

```java
@Test
void testOverMocked() {
    DiscountCalculator calc = mock(DiscountCalculator.class);
    when(calc.calculate(any())).thenReturn(BigDecimal.valueOf(10));
    
    PriceValidator validator = mock(PriceValidator.class);
    when(validator.validate(any())).thenReturn(true);
    
    PaymentService service = new PaymentService(calc, validator);
    PaymentResult result = service.process(request);
    
    assertThat(result).isNotNull();
}
```

**After（重构代码）：**

```java
@Test
void should_calculatePrice_correctly() {
    // ==================== Given ====================
    // 使用真实的计算器和验证器
    DiscountCalculator calc = new DiscountCalculator(); // 真实对象
    PriceValidator validator = new PriceValidator();     // 真实对象
    
    // 仅 Mock 外部依赖
    PaymentGateway gateway = mock(PaymentGateway.class);
    when(gateway.process(any())).thenReturn(GatewayResponse.success());
    
    PaymentService service = new PaymentService(calc, validator, gateway);
    
    // ==================== When ====================
    PaymentResult result = service.process(validRequest);
    
    // ==================== Then ====================
    // 验证真实计算的结果
    assertThat(result.getFinalAmount())
        .isEqualByComparingTo(BigDecimal.valueOf(90));
}
```

**重构要点：**
- 删除纯计算逻辑的 Mock
- 使用真实对象进行计算验证
- 仅保留外部依赖的 Mock

---

## 重构模式 6：绝对隔离

### 问题：加载 Spring 容器

**Before（问题代码）：**

```java
@SpringBootTest
class PaymentServiceTest {
    @Autowired
    private PaymentService service;
    
    @Autowired
    private MerchantRepository repository;
    
    @Test
    void testProcess() {
        PaymentResult result = service.process(request);
        assertThat(result).isNotNull();
    }
}
```

**After（重构代码）：**

```java
class PaymentServiceTest {
    
    private PaymentService service;
    private MerchantRepository repository;
    
    @BeforeEach
    void setUp() {
        // 手动构造，不依赖 Spring
        repository = new FakeMerchantRepository();
        PaymentGateway gateway = new FakePaymentGateway();
        service = new PaymentService(repository, gateway);
    }
    
    @Test
    void should_processPayment_correctly() {
        // ==================== Given ====================
        repository.save(Merchant.builder()
            .id("M001")
            .status(MerchantStatus.ACTIVE)
            .build());
        
        PaymentRequest request = PaymentRequest.builder()
            .merchantId("M001")
            .amount(BigDecimal.valueOf(100))
            .build();
        
        // ==================== When ====================
        PaymentResult result = service.process(request);
        
        // ==================== Then ====================
        assertThat(result.getStatus()).isEqualTo(PaymentStatus.COMPLETED);
    }
    
    // Fake 实现
    static class FakeMerchantRepository implements MerchantRepository {
        private Map<String, Merchant> data = new HashMap<>();
        
        @Override
        public void save(Merchant merchant) {
            data.put(merchant.getId(), merchant);
        }
        
        @Override
        public Merchant findById(String id) {
            return data.get(id);
        }
    }
}
```

**重构要点：**
- 删除 `@SpringBootTest` 和 `@Autowired`
- 手动构造测试对象
- 使用 Fake 对象替代真实依赖
- 测试执行从秒级提升到毫秒级

---

## 重构模式 7：Given-When-Then 结构

### 问题：逻辑混杂

**Before（问题代码）：**

```java
@Test
void testOrder() {
    Order order = new Order();
    order.addItem(Item.of("P001", 100));
    BigDecimal total = order.getTotalPrice();
    order.setStatus(PENDING);
    service.validate(order);
    assertThat(total).isEqualTo(100);
    assertThat(order.getStatus()).isEqualTo(VALIDATED);
    order.addItem(Item.of("P002", 50));
    assertThat(order.getTotalPrice()).isEqualTo(150);
}
```

**After（重构代码）：**

```java
@Test
void should_validateOrder_correctly() {
    // ==================== Given ====================
    Order order = Order.builder()
        .items(List.of(Item.of("P001", 100)))
        .status(OrderStatus.PENDING)
        .build();
    
    // ==================== When ====================
    service.validate(order);
    
    // ==================== Then ====================
    assertThat(order.getStatus()).isEqualTo(OrderStatus.VALIDATED);
    assertThat(order.getTotalPrice()).isEqualByComparingTo(BigDecimal.valueOf(100));
}

@Test
void should_updateTotalPrice_whenItemAdded() {
    // ==================== Given ====================
    Order order = Order.builder()
        .items(List.of(Item.of("P001", 100)))
        .build();
    
    // ==================== When ====================
    order.addItem(Item.of("P002", 50));
    
    // ==================== Then ====================
    assertThat(order.getTotalPrice())
        .isEqualByComparingTo(BigDecimal.valueOf(150));
}
```

**重构要点：**
- 拆分为多个独立测试
- 每个测试职责单一
- 明确划分 Given-When-Then 区块

---

## 重构模式 8：参数化与去重

### 问题：复制粘贴冗余

**Before（问题代码）：**

```java
@Test
void testDiscountGold() {
    BigDecimal discount = service.calculate(MemberLevel.GOLD, 100);
    assertThat(discount).isEqualTo(10);
}

@Test
void testDiscountSilver() {
    BigDecimal discount = service.calculate(MemberLevel.SILVER, 100);
    assertThat(discount).isEqualTo(5);
}

@Test
void testDiscountNormal() {
    BigDecimal discount = service.calculate(MemberLevel.NORMAL, 100);
    assertThat(discount).isEqualTo(0);
}

@Test
void testDiscountPlatinum() {
    BigDecimal discount = service.calculate(MemberLevel.PLATINUM, 100);
    assertThat(discount).isEqualTo(15);
}
```

**After（重构代码）：**

```java
@ParameterizedTest
@CsvSource({
    "GOLD,     100, 10",
    "SILVER,   100, 5",
    "NORMAL,   100, 0",
    "PLATINUM, 100, 15",
    "VIP,      100, 20"
})
void should_calculateDiscount_correctly_forDifferentMemberLevels(
    MemberLevel level,
    BigDecimal amount,
    BigDecimal expectedDiscount
) {
    // ==================== Given ====================
    Merchant merchant = Merchant.builder().memberLevel(level).build();
    
    // ==================== When ====================
    BigDecimal discount = service.calculate(merchant, amount);
    
    // ==================== Then ====================
    assertThat(discount).isEqualByComparingTo(expectedDiscount);
}
```

**重构要点：**
- 使用 `@ParameterizedTest` 替代冗余方法
- 用 `@CsvSource` 提供测试数据
- 单一方法覆盖多种场景

---

## 重构模式 9：测试金字塔定位

### 问题：单测越级成集成测试

**Before（问题代码）：**

```java
class OrderServiceTest {
    @Test
    void testCreateOrder() {
        OrderService service = new OrderService(
            realRepository,        // 真实数据库
            realPaymentGateway,    // 真实网关
            realMessageQueue       // 眞实消息队列
        );
        Order order = service.createOrder(request);
        assertThat(order).isNotNull();
    }
}
```

**After（重构代码）：**

```java
// 单元测试版本
class OrderServiceUnitTest {
    
    private OrderService service;
    
    @BeforeEach
    void setUp() {
        // Mock 外部依赖，仅测试核心逻辑
        OrderRepository repository = mock(OrderRepository.class);
        PaymentGateway gateway = mock(PaymentGateway.class);
        MessageQueue mq = mock(MessageQueue.class);
        
        service = new OrderService(repository, gateway, mq);
    }
    
    @Test
    void should_createOrder_correctly() {
        // 单测：仅验证 Order 创建逻辑
        assertThat(service.createOrder(request).getStatus())
            .isEqualTo(OrderStatus.CREATED);
    }
}

// 集成测试版本（明确标记）
@Tag("integration")
@SpringBootTest
class OrderServiceIntegrationTest {
    
    @Autowired
    private OrderService service;
    
    @Test
    void should_createOrder_throughRealInfrastructure() {
        // 集成测试：验证真实依赖协作
        Order order = service.createOrder(request);
        assertThat(order.getId()).isNotNull(); // 数据库生成 ID
    }
}
```

**重构要点：**
- 单测版本 Mock 所有外部依赖
- 集成测试明确标记 `@Tag("integration")`
- 分离执行：单测日常构建，集成测试周期构建