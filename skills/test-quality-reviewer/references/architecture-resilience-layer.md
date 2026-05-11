# 架构与重构韧性层审查规则

架构韧性层（权重 35%）决定测试在未来重构时，是保护伞还是绊脚石。这一层审查测试是否具备足够的隔离性和抗重构能力。

## 准则 4：测行为，不测实现细节（权重 12%）

### 核心要求

测试必须盯住"对外表现"（Public Interface），而非内部实现细节。重构生产代码时，测试应保持稳定。

### 审查要点

1. **Public Interface 聚焦**
   - 测试应调用公开方法
   - 通过公开方法间接验证内部逻辑
   - 不依赖内部实现路径

2. **反射禁区**
   - 严禁使用反射测试 `private` 方法
   - 严禁反射获取/修改内部字段
   - 内部逻辑应通过公开接口验证

3. **实现细节隔离**
   - 不验证调用顺序（Mock verify sequence）
   - 不验证中间变量值
   - 不验证内部数据结构

### 红线行为（直接扣 30 分 → 全局不及格）

- 反射测试 `private` 方法
- 验证内部调用顺序
- 断言中间变量或内部状态

### 正例演示

```java
// 通过公开接口验证内部逻辑
@Test
void should_calculateTotalPrice_correctly_whenItemsAdded() {
    // Given
    Order order = new Order();
    
    // When: 通过公开方法添加商品
    order.addItem(Item.of("product-A", 100));
    order.addItem(Item.of("product-B", 200));
    
    // Then: 通过公开方法获取结果
    assertThat(order.getTotalPrice()).isEqualTo(300);
    // 不关心内部如何计算，只关心对外表现
}
```

### 反例警示

```java
// 反射测试 private 方法（严重违规）
@Test
void testPrivateCalculateMethod() throws Exception {
    Order order = new Order();
    Method method = Order.class.getDeclaredMethod("calculateInternal");
    method.setAccessible(true);
    Object result = method.invoke(order); // ❌ 绝对禁止
}

// 验证调用顺序（泄漏实现细节）
@Test
void testProcessSequence() {
    verify(repository).save(any());
    verify(gateway).send(any());
    verify(logger).log(any());
    // ❌ 顺序断言意味着重构会破坏测试
}
```

---

## 准则 5：极其克制的 Mock（权重 13%）

### 核心要求

遵循"状态验证 > 行为验证"。能用真实对象或简单 Fake 完成的，坚决不用 Mock。

### 审查要点

1. **Mock 适用边界**
   - ✅ 网络依赖（RPC Client、HTTP Client）
   - ✅ 外部系统（支付网关、消息队列）
   - ✅ 重型基础设施（数据库 Mapper、Repository）
   - ❌ 纯计算逻辑（Calculator、Validator）
   - ❌ 领域对象（Entity、Value Object）
   - ❌ 简单数据结构（POJO、Map、List）

2. **状态验证优先**
   - 验证最终状态而非调用行为
   - 使用真实对象进行计算验证
   - 只有外部依赖才用 Mock

3. **Mock 粒度控制**
   - Mock 应控制在最小必要范围
   - 不应 Mock 被测类的部分逻辑
   - 不应 Mock 同一层级的依赖

### 红线行为（直接扣 13 分）

- 过度 Mock 导致逻辑穿透（Mock 返回 Mock）
- Mock 纯计算逻辑或领域对象
- 用 `spy()` Mock 被测类自身方法

### 正例演示

```java
// 使用真实对象进行计算验证
@Test
void should_applyDiscount_correctly() {
    // Given: 真实的折扣计算器
    DiscountCalculator calculator = new DiscountCalculator();
    Order order = Order.builder()
        .totalPrice(BigDecimal.valueOf(100))
        .memberLevel(MemberLevel.GOLD)
        .build();
    
    // When: 直接调用真实计算
    BigDecimal discount = calculator.calculate(order);
    
    // Then: 验证计算结果（状态验证）
    assertThat(discount).isEqualByComparingTo(BigDecimal.valueOf(10));
}

// 仅 Mock 外部依赖
@Test
void should_callPaymentGateway_whenPaymentApproved() {
    // Given
    PaymentGateway gateway = mock(PaymentGateway.class);
    when(gateway.process(any())).thenReturn(GatewayResponse.success());
    
    PaymentService service = new PaymentService(gateway);
    
    // When
    PaymentResult result = service.process(validRequest);
    
    // Then: 验证状态而非行为
    assertThat(result.getStatus()).isEqualTo(PaymentStatus.COMPLETED);
}
```

### 反例警示

```java
// 过度 Mock
@Test
void testOverMocked() {
    Calculator calc = mock(Calculator.class);  // ❌ Mock 纯计算
    when(calc.add(any(), any())).thenReturn(100);
    
    Validator validator = mock(Validator.class); // ❌ Mock 验证逻辑
    when(validator.validate(any())).thenReturn(true);
    
    // Mock 返回 Mock
    Result result = mock(Result.class);
    when(result.getData()).thenReturn(mock(Data.class)); // ❌ 逻辑穿透
}

// spy 被测类自身
@Test
void testSpySelf() {
    PaymentService spyService = spy(new PaymentService());
    when(spyService.validate(any())).thenReturn(true); // ❌ Mock 自己
}
```

---

## 准则 6：绝对隔离与防污染（权重 10%）

### 核心要求

严禁加载 Spring 容器，必须是秒级执行的纯粹单测。测试方法间互不影响。

### 审查要点

1. **Spring 容器禁区**
   - 严禁 `@SpringBootTest`
   - 严禁 `@Autowired` 字段注入
   - 严禁加载任何 Spring 上下文

2. **静态状态隔离**
   - 不共享可变静态变量
   - 测试后必须清理静态状态
   - 使用 `@BeforeEach` / `@AfterEach` 清理

3. **外部环境隔离**
   - 不依赖真实数据库连接
   - 不依赖真实网络服务
   - 不依赖文件系统路径

4. **执行速度基准**
   - 单测应在 100ms 内完成
   - 超过 1s 应标记为集成测试
   - 超过 10s 应移出日常构建

### 红线行为（直接扣 40 分 → 全局不及格）

- 加载 Spring 容器（`@SpringBootTest`）
- 共享可变静态状态导致测试污染
- 依赖外部不可控环境

### 正例演示

```java
// 纯单测，秒级执行
class PaymentServiceTest {
    
    private PaymentService service;
    
    @BeforeEach
    void setUp() {
        // 手动构造，不依赖 Spring
        PaymentGateway gateway = new FakePaymentGateway();
        service = new PaymentService(gateway);
    }
    
    @Test
    void should_processPayment() {
        // 纯逻辑测试，无外部依赖
        assertThat(service.process(request).getStatus()).isEqualTo(COMPLETED);
    }
}

// 状态清理示例
class OrderServiceTest {
    
    @AfterEach
    void cleanup() {
        // 清理静态状态
        StaticCounter.reset();
    }
}
```

### 反例警示

```java
// 加载 Spring 容器（严重违规）
@SpringBootTest
class PaymentServiceTest {
    @Autowired
    private PaymentService service; // ❌ 绝对禁止
    
    @Test
    void testWithSpring() {
        // 加载 Spring 上下文，耗时 10+ 秒
    }
}

// 共享静态状态
class SharedStateTest {
    private static int counter = 0;
    
    @Test
    void test1() {
        counter++; // ❌ 测试间会互相影响
    }
    
    @Test
    void test2() {
        assertThat(counter).isEqualTo(0); // ❌ 可能失败
    }
}
```

---

## 架构韧性层评分汇总

| 准则 | 权重 | 最高分 | 扣分触发 |
|------|------|--------|----------|
| 测行为不测实现 | 12% | 12 | 反射测试 private、验证调用顺序 |
| 极其克制的 Mock | 13% | 13 | 过度 Mock、Mock 纯计算逻辑 |
| 绝对隔离与防污染 | 10% | 10 | 加载 Spring 容器、共享静态状态 |

**架构韧性层满分：35 分**

⚠️ **特殊规则**：
- 加载 Spring 容器 → 全局评分扣 40 分，直接不及格
- 反射测试 private → 全局评分扣 30 分，直接不及格