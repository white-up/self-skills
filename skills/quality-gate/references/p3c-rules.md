# P3C 规则精炼索引

本文档为阿里巴巴 Java 开发手册（黄山版）和 Java 安全规范的规则精炼索引。每条规则包含编号、级别、一句话描述和对应的 PMD 规则名。

- **规则详情**（正例/反例/说明）见源文档：`docs/Java开发手册（黄山版-2022.02）.md` 和 `docs/Java安全规范.MD`
- **基础规则**（缩进风格、命名惯例、未使用 import 等）由 `code-standards.md` 覆盖。P3C 命名风格和代码格式子类别中与 code-standards.md 重叠的规则仅作索引完整性保留，阶段 1 执行时不重复检查

### 级别映射

| 原文级别 | 映射级别 | 门禁判定 |
|----------|---------|---------|
| 【强制】/【必须】 | Blocker | 违反即 FAIL |
| 【推荐】 | Critical | 违反即 FAIL |
| 【参考】 | Major | 违反即 FAIL（强制执行） |

---

## 一、编程规约

### (一) 命名风格

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-NAME-01 | Blocker | 命名不能以下划线或美元符号开始/结束 | — |
| P3C-NAME-02 | Blocker | 严禁使用拼音与英文混合命名，禁止中文命名 | — |
| P3C-NAME-03 | Blocker | 避免使用种族歧视性或侮辱性词语 | — |
| P3C-NAME-04 | Blocker | 类名使用 UpperCamelCase 风格 | ClassNamingConventions |
| P3C-NAME-05 | Blocker | 方法名、参数名、成员变量、局部变量使用 lowerCamelCase | MethodNamingConventions |
| P3C-NAME-06 | Blocker | 常量命名全部大写，单词间下划线隔开 | — |
| P3C-NAME-07 | Blocker | 抽象类以 Abstract/Base 开头；异常类以 Exception 结尾；测试类以 Test 结尾 | — |
| P3C-NAME-08 | Blocker | 数组定义：类型与中括号紧挨 `int[] arrayDemo` | — |
| P3C-NAME-09 | Blocker | POJO 布尔变量不加 is 前缀，避免序列化错误 | — |
| P3C-NAME-10 | Blocker | 包名统一小写，点分隔符间仅一个自然语义单词 | — |
| P3C-NAME-11 | Blocker | 避免子父类成员变量、不同代码块局部变量同名 | — |
| P3C-NAME-12 | Blocker | 杜绝不规范的缩写，避免望文不知义 | — |
| P3C-NAME-13 | Critical | 命名使用完整单词组合，达到自解释目标 | — |
| P3C-NAME-14 | Critical | 表示类型的名词放在词尾以提升辨识度 | — |
| P3C-NAME-15 | Critical | 使用设计模式时命名要体现具体模式 | — |
| P3C-NAME-16 | Critical | 接口方法和属性不加修饰符号，保持简洁 | — |
| P3C-NAME-17 | Blocker | Service/DAO 实现类用 Impl 后缀与接口区别 | — |
| P3C-NAME-18 | Major | 枚举类名带 Enum 后缀，成员全大写下划线隔开 | — |
| P3C-NAME-19 | Major | 各层命名规约：get/list/count/save/remove/update 前缀，DO/DTO/VO 后缀 | — |

### (二) 常量定义

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-CONST-01 | Blocker | 禁止魔法值（未经预先定义的常量）直接出现在代码中 | AvoidMagicNumberRule |
| P3C-CONST-02 | Blocker | long/Long 赋值数值后使用大写 L，不用小写 l | UpperCaseLiteralRule |
| P3C-CONST-03 | Blocker | 浮点数后缀统一大写 D 或 F | — |
| P3C-CONST-04 | Critical | 按功能归类常量，不要一个大常量类维护所有 | — |
| P3C-CONST-05 | Critical | 常量按复用层次分层管理（跨应用/应用内/子工程/包内/类内） | — |
| P3C-CONST-06 | Critical | 固定范围变化的变量用 enum 类型定义 | — |

### (三) 代码格式

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-FMT-01 | Blocker | 大括号使用规范：空块写 {}，非空块左括号前不换行后换行 | — |
| P3C-FMT-02 | Blocker | 左小括号和右边相邻字符之间不加空格，左大括号前加空格 | — |
| P3C-FMT-03 | Blocker | if/for/while/switch/do 保留字与括号之间加空格 | — |
| P3C-FMT-04 | Blocker | 二目/三目运算符左右两边各加一个空格 | — |
| P3C-FMT-05 | Blocker | 采用 4 个空格缩进，禁止 Tab 字符 | — |
| P3C-FMT-06 | Blocker | 注释双斜线与内容之间有且仅有一个空格 | — |
| P3C-FMT-07 | Blocker | 类型强制转换时右括号与转换值之间不加空格 | — |
| P3C-FMT-08 | Blocker | 单行字符数不超过 120，换行遵循运算符/点号与下文一起换行原则 | LineLengthRule |

### (四) OOP 规约

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-OOP-01 | Blocker | 避免通过对象引用访问静态变量/方法，直接用类名访问 | — |
| P3C-OOP-02 | Blocker | 所有覆写方法必须加 @Override 注解 | — |
| P3C-OOP-03 | Blocker | 可变参数须放在参数列表最后，类型避免 Object | — |
| P3C-OOP-04 | Blocker | 外部调用接口不允许修改方法签名，过时接口加 @Deprecated | — |
| P3C-OOP-05 | Blocker | 不能使用过时的类或方法 | — |
| P3C-OOP-06 | Blocker | 使用常量或确定有值对象调用 equals，防止 NPE | — |
| P3C-OOP-07 | Blocker | 整型包装类之间值比较使用 equals 方法 | — |
| P3C-OOP-08 | Blocker | 货币金额以最小货币单位且整型存储 | — |
| P3C-OOP-09 | Blocker | 浮点数等值判断：基本类型不用 ==，包装类型不用 equals | — |
| P3C-OOP-10 | Blocker | BigDecimal 等值比较用 compareTo() 而非 equals() | — |
| P3C-OOP-11 | Blocker | DO 类属性类型须与数据库字段类型匹配 | — |
| P3C-OOP-12 | Blocker | 禁止用 BigDecimal(double) 构造，优先用 String 或 valueOf | BigDecimalAvoidDoubleConstructorRule |
| P3C-OOP-13 | Blocker | 所有 POJO 类属性必须用包装数据类型 | — |
| P3C-OOP-14 | Blocker | RPC 方法返回值和参数必须用包装数据类型 | — |
| P3C-OOP-15 | Blocker | POJO 类不要设定属性默认值 | PojoNoDefaultValueRule |
| P3C-OOP-16 | Blocker | 序列化类新增属性时不修改 serialVersionUID | — |
| P3C-OOP-17 | Blocker | 构造方法中禁止加入业务逻辑，初始化放 init 方法 | — |
| P3C-OOP-18 | Blocker | POJO 类必须写 toString 方法 | — |
| P3C-OOP-19 | Blocker | 禁止 POJO 类同时存在 isXxx() 和 getXxx() 方法 | — |
| P3C-OOP-20 | Critical | String.split() 数组索引访问前检查末尾分隔符后内容 | — |
| P3C-OOP-21 | Critical | 多个构造方法或同名方法应按顺序放在一起 | — |
| P3C-OOP-22 | Critical | 类内方法顺序：公有 > 保护 > 私有 > getter/setter | — |
| P3C-OOP-23 | Critical | setter/getter 中不要增加业务逻辑 | — |

### (五) 日期时间

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-DATE-01 | Blocker | 日期格式化年份统一用小写 y，禁止 YYYY | — |
| P3C-DATE-02 | Blocker | 日期格式分清 M/m（月/分）和 H/h（24/12小时制） | — |
| P3C-DATE-03 | Blocker | 获取毫秒数用 System.currentTimeMillis()，不用 new Date().getTime() | — |
| P3C-DATE-04 | Blocker | 禁止使用 java.sql.Date/Time/Timestamp | — |
| P3C-DATE-05 | Blocker | 禁止硬编码一年为 365 天 | — |
| P3C-DATE-06 | Critical | 避免公历闰年 2 月问题，注意闰年 2 月有 29 天 | — |

### (六) 集合处理

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-COLL-01 | Blocker | 覆写 equals 必须覆写 hashCode；Set/Map 键对象必须覆写两者 | OverrideBothEqualsAndHashcodeRule |
| P3C-COLL-02 | Blocker | 判断集合空使用 isEmpty() 而非 size() == 0 | — |
| P3C-COLL-03 | Blocker | Collectors.toMap() 必须使用带 mergeFunction 参数的重载 | — |
| P3C-COLL-04 | Blocker | Collectors.toMap() 注意 value 为 null 时抛 NPE | — |
| P3C-COLL-05 | Blocker | ArrayList.subList() 不可强转为 ArrayList | — |
| P3C-COLL-06 | Blocker | Map.keySet()/values()/entrySet() 返回集不可添加元素 | — |
| P3C-COLL-07 | Blocker | Collections.emptyList()/singletonList() 返回不可变集合，不可增删 | — |
| P3C-COLL-08 | Blocker | subList 场景中对父集合增删会导致子列表 ConcurrentModificationException | — |
| P3C-COLL-09 | Blocker | 集合转数组使用 toArray(T[])，传入类型一致长度为 0 的空数组 | — |
| P3C-COLL-10 | Blocker | addAll() 参数须做 NPE 判断 | — |
| P3C-COLL-11 | Blocker | Arrays.asList() 返回固定大小集合，不可 add/remove/clear | — |
| P3C-COLL-12 | Blocker | 泛型通配符 PECS 原则：extends 不能 add，super 不能 get | — |
| P3C-COLL-13 | Blocker | 无泛型限制集合赋给泛型集合时使用 instanceof 判断 | — |
| P3C-COLL-14 | Blocker | foreach 循环中禁止 remove/add，使用 Iterator 方式 | AvoidModifyCollectionInForEachLoopRule |
| P3C-COLL-15 | Blocker | Comparator 须满足自反性、传递性、一致性 | — |
| P3C-COLL-16 | Critical | 泛型集合使用 diamond 语法或全省略 | — |
| P3C-COLL-17 | Critical | 集合初始化时指定初始值大小 | — |

### (七) 并发处理

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-CONC-01 | Blocker | 获取单例对象需保证线程安全，其中方法也要线程安全 | — |
| P3C-CONC-02 | Blocker | 创建线程或线程池须指定有意义的线程名称 | — |
| P3C-CONC-03 | Blocker | 线程资源必须通过线程池提供，禁止自行显式创建线程 | AvoidManuallyCreateThreadRule |
| P3C-CONC-04 | Blocker | 线程池禁止用 Executors 创建，须用 ThreadPoolExecutor | AvoidUseExecutorsCreateThreadPoolRule |
| P3C-CONC-05 | Blocker | SimpleDateFormat 线程不安全，static 须加锁或用 ThreadLocal | — |
| P3C-CONC-06 | Blocker | 自定义 ThreadLocal 变量必须回收，尤其线程池场景用 try-finally | — |
| P3C-CONC-07 | Blocker | 同步调用衡量锁性能：能无锁不锁，能锁区块不锁方法，能对象锁不类锁 | — |
| P3C-CONC-08 | Blocker | 多资源加锁须保持一致顺序，避免死锁 | — |
| P3C-CONC-09 | Blocker | 阻塞等待锁须在 try 外加锁，加锁与 try 间无可能抛异常的调用 | — |
| P3C-CONC-10 | Blocker | tryLock 方式进入业务代码前须先判断是否持有锁 | — |
| P3C-CONC-11 | Blocker | 并发修改同一记录须加锁（乐观锁/悲观锁），乐观锁重试不少于 3 次 | — |
| P3C-CONC-12 | Blocker | 多线程定时任务用 ScheduledExecutorService 替代 Timer | — |
| P3C-CONC-13 | Critical | 资金相关金融敏感信息使用悲观锁策略 | — |

### (八) 控制语句

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-CTRL-01 | Blocker | switch 块每个 case 须终止，必须包含 default 语句放最后 | MissingDefaultInSwitchRule |
| P3C-CTRL-02 | Blocker | switch(String) 外部参数须先 null 判断 | — |
| P3C-CTRL-03 | Blocker | if/else/for/while/do 必须使用大括号 | — |
| P3C-CTRL-04 | Blocker | 三目运算符注意类型对齐时自动拆箱导致 NPE | — |
| P3C-CTRL-05 | Blocker | 高并发场景避免使用"等于"判断作为中断/退出条件 | — |
| P3C-CTRL-06 | Critical | 方法超过 10 行时 return/throw 右大括号后加空行 | — |

### (九) 注释规约

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-CMNT-01 | Blocker | 类/属性/方法注释使用 Javadoc 格式 /** */ | — |
| P3C-CMNT-02 | Blocker | 抽象方法须 Javadoc 注释返回值、参数、异常及功能说明 | — |
| P3C-CMNT-03 | Blocker | 所有类须添加创建者和创建日期 | — |
| P3C-CMNT-04 | Blocker | 方法内部单行注释用 //，多行用 /* */，与代码对齐 | — |

### (十) 其他

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-OTHR-01 | Blocker | 正则表达式利用预编译功能，勿在方法体内 compile | — |
| P3C-OTHR-02 | Blocker | 避免用 ApacheBeanUtils 进行属性 copy（性能差） | — |
| P3C-OTHR-03 | Blocker | 枚举属性字段必须是私有且不可变 | — |
| P3C-OTHR-04 | Blocker | Math.random() 返回 double 注意取值范围和除零异常 | — |
| P3C-OTHR-05 | Critical | 数据结构构造或初始化时指定大小，避免无限增长 | — |

---

## 二、异常日志

### (一) 错误码

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-ERRC-01 | Blocker | 错误码制定原则：快速溯源、沟通标准化 | — |
| P3C-ERRC-02 | Blocker | 错误码不体现版本号和错误等级 | — |
| P3C-ERRC-03 | Blocker | 全部正常但须填错误码时返回 00000 | — |

### (二) 异常处理

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-EXPT-01 | Blocker | 可预检查规避的 RuntimeException 不用 catch 处理 | — |
| P3C-EXPT-02 | Blocker | 异常捕获后不用于流程/条件控制 | — |
| P3C-EXPT-03 | Blocker | 非稳定代码 catch 尽可能区分异常类型 | — |
| P3C-EXPT-04 | Blocker | 捕获异常须处理，不能捕获后什么都不做 | EmptyCatchBlockRule |
| P3C-EXPT-05 | Blocker | 事务场景 catch 后需回滚须手动回滚事务 | — |
| P3C-EXPT-06 | Blocker | finally 块必须关闭资源对象/流对象，有异常也要 try-catch | — |
| P3C-EXPT-07 | Blocker | 不要在 finally 块中使用 return | — |
| P3C-EXPT-08 | Blocker | 捕获异常与抛异常须完全匹配或捕获是抛的父类 | — |
| P3C-EXPT-09 | Blocker | RPC/二方包/动态类方法用 Throwable 拦截异常 | — |
| P3C-EXPT-10 | Critical | 返回值可为 null 时须注释说明，注意 NPE 场景防范 | — |

### (三) 日志规约

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-LOG-01 | Blocker | 使用 SLF4J/JCL 日志门面，不直接用 Log4j/Logback API | — |
| P3C-LOG-02 | Blocker | 日志文件至少保存 15 天 | — |
| P3C-LOG-03 | Blocker | 安全相关日志不少于 6 个月并多机备份 | — |
| P3C-LOG-04 | Blocker | 扩展日志命名：appName_logType_logName.log | — |
| P3C-LOG-05 | Blocker | 字符串拼接使用占位符而非字符串连接 | — |
| P3C-LOG-06 | Blocker | trace/debug/info 日志输出须做级别开关判断 | — |
| P3C-LOG-07 | Blocker | 避免重复打印日志，设置 additivity=false | — |
| P3C-LOG-08 | Blocker | 生产环境禁止 System.out/err 和 e.printStackTrace() | — |

---

## 三、单元测试

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-TEST-01 | Blocker | 单元测试须遵守 AIR 原则（自动化/独立/可重复） | — |
| P3C-TEST-02 | Blocker | 单元测试全自动执行，使用 assert 验证而非 System.out | — |
| P3C-TEST-03 | Blocker | 单元测试用例之间不能互相调用或依赖执行顺序 | — |
| P3C-TEST-04 | Blocker | 单元测试可重复执行，不受外界环境影响 | — |
| P3C-TEST-05 | Blocker | 测试粒度至多类级别，一般为方法级别 | — |

---

## 四、安全规约

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-SEC-01 | Blocker | 用户个人页面/功能必须进行权限控制校验 | — |
| P3C-SEC-02 | Blocker | 用户敏感数据禁止直接展示，必须脱敏 | — |
| P3C-SEC-03 | Blocker | SQL 参数严格使用参数绑定，禁止字符串拼接 SQL | — |
| P3C-SEC-04 | Blocker | 用户传入参数必须做有效性验证 | — |
| P3C-SEC-05 | Blocker | 禁止向 HTML 输出未经安全过滤/转义的用户数据 | — |
| P3C-SEC-06 | Blocker | 表单/AJAX 提交须执行 CSRF 安全验证 | — |
| P3C-SEC-07 | Blocker | URL 外部重定向须执行白名单过滤 | — |
| P3C-SEC-08 | Blocker | 平台资源操作须实现防重放机制 | — |
| P3C-SEC-09 | Blocker | 文件上传须对大小、类型严格检查和控制 | — |
| P3C-SEC-10 | Blocker | 配置文件中密码须加密存储 | — |

---

## 五、MySQL 数据库

### (一) 建表规约

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-TBL-01 | Blocker | 是否概念字段用 is_xxx 命名，类型 unsigned tinyint | — |
| P3C-TBL-02 | Blocker | 表名/字段名小写字母或数字，禁止数字开头，禁止两个下划线间只有数字 | — |
| P3C-TBL-03 | Blocker | 表名不使用复数名词 | — |
| P3C-TBL-04 | Blocker | 禁用 MySQL 保留字作为命名 | — |
| P3C-TBL-05 | Blocker | 索引命名：pk_/uk_/idx_ 前缀 | — |
| P3C-TBL-06 | Blocker | 小数类型用 decimal，禁止 float/double | — |
| P3C-TBL-07 | Blocker | 字符串长度几乎相等时使用 char 定长类型 | — |
| P3C-TBL-08 | Blocker | varchar 长度不超 5000，超则用 text 并独立建表 | — |
| P3C-TBL-09 | Blocker | 表必备三字段：id、create_time、update_time | — |

### (二) 索引规约

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-IDX-01 | Blocker | 唯一特性字段必须建唯一索引 | — |
| P3C-IDX-02 | Blocker | 超过三个表禁止 join，关联字段类型一致且有索引 | — |
| P3C-IDX-03 | Blocker | varchar 字段建索引须指定索引长度 | — |
| P3C-IDX-04 | Blocker | 页面搜索严禁左模糊或全模糊 | — |

### (三) SQL 语句

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-SQL-01 | Blocker | 不要用 count(列名)/count(常量) 替代 count(*) | — |
| P3C-SQL-02 | Blocker | count(distinct col) 注意全 NULL 列返回 0 | — |
| P3C-SQL-03 | Blocker | sum() 返回 NULL 须用 IFNULL 防 NPE | — |
| P3C-SQL-04 | Blocker | 使用 ISNULL() 判断 NULL 值 | — |
| P3C-SQL-05 | Blocker | 分页查询 count 为 0 直接返回，避免执行分页语句 | — |
| P3C-SQL-06 | Blocker | 禁止使用外键与级联，在应用层解决 | — |
| P3C-SQL-07 | Blocker | 禁止使用存储过程 | — |

### (四) ORM 映射

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-ORM-01 | Blocker | 表查询不要用 *，须明确写字段列表 | — |
| P3C-ORM-02 | Blocker | POJO 布尔属性不加 is，数据库字段加 is_，用 resultMap 映射 | — |
| P3C-ORM-03 | Blocker | 不要用 resultClass 当返回参数，须定义 resultMap | — |
| P3C-ORM-04 | Blocker | sql.xml 参数用 #{} 不用 ${}，防 SQL 注入 | — |

---

## 六、工程结构

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-ARCH-01 | Critical | 推荐分层：API层/显示层/Web层/Service层/Manager层/DAO层 | — |
| P3C-ARCH-02 | Blocker | 线上应用不要依赖 SNAPSHOT 版本 | — |
| P3C-ARCH-03 | Blocker | 二方库版本号格式：主版本.次版本.修订号，起始 1.0.0 | — |
| P3C-ARCH-04 | Blocker | 调用远程操作必须设置超时 | — |

---

## 七、Java 安全规范

### (一) 输入验证

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-INPUT-01 | Blocker | 净化穿越受信边界的非受信数据 | — |
| P3C-INPUT-02 | Blocker | 验证前须规范化字符串（如 getCanonicalPath 防目录遍历） | — |
| P3C-INPUT-03 | Blocker | 验证前须标准化路径名 | — |
| P3C-INPUT-04 | Blocker | 不要记录未经净化的用户输入（防日志注入） | — |
| P3C-INPUT-05 | Blocker | 限制传递给 ZipInputStream 的文件大小（防 zip 炸弹） | — |
| P3C-INPUT-06 | Blocker | 不使用 ASCII 子集作为文件名和路径名 | — |
| P3C-INPUT-07 | Blocker | 从格式字符串中排除用户输入 | — |
| P3C-INPUT-08 | Blocker | 不向 Runtime.exec() 传递非受信未净化数据（防命令注入） | — |
| P3C-INPUT-09 | Blocker | 净化传递给正则表达式的非受信数据（防正则注入） | — |
| P3C-INPUT-10 | Critical | 无指定 locale 时不要用 locale 相关方法处理 locale 相关数据 | — |
| P3C-INPUT-11 | Blocker | 确保不同字符编码间无损转换字符串数据 | — |

### (二) 编程安全

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-PROG-01 | Blocker | 防止类循环初始化，static final 不保证读前完全初始化 | — |
| P3C-PROG-02 | Blocker | 不要重用 Java 标准库已使用的公共标识/工具类/接口 | — |
| P3C-PROG-03 | Blocker | 增强 for 循环变量声明为 final | — |
| P3C-PROG-04 | Blocker | 不要忽略方法返回值 | — |
| P3C-PROG-05 | Blocker | 检测和避免整数溢出 | — |
| P3C-PROG-06 | Blocker | 确保除法和模运算除数不为 0 | — |
| P3C-PROG-07 | Blocker | 不使用 float/double 进行精确计算，用 BigDecimal | — |
| P3C-PROG-08 | Blocker | 不从浮点字面量构造 BigDecimal，用 String 构造 | — |
| P3C-PROG-09 | Blocker | 声明数据成员为私有并提供封装器方法 | — |
| P3C-PROG-10 | Blocker | 对可变输入和内部组件创建防御性复制 | — |
| P3C-PROG-11 | Blocker | 敏感类不应实现 Cloneable 接口 | — |
| P3C-PROG-12 | Blocker | 不要使用公有静态非 final 变量 | — |
| P3C-PROG-13 | Blocker | 安全检测方法须声明为 private 或 final | — |
| P3C-PROG-14 | Blocker | 构造函数不能调用可覆写的方法 | — |

### (三) 异常规约

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-SECEX-01 | Blocker | 不要消除或忽略可检查异常 | — |
| P3C-SECEX-02 | Blocker | 不能允许异常泄漏敏感信息 | — |
| P3C-SECEX-03 | Blocker | 不要在 finally 中非正常退出（return/break/continue/throw） | — |
| P3C-SECEX-04 | Blocker | 不要抛出 RuntimeException/Exception/Throwable，应抛出明确异常 | — |
| P3C-SECEX-05 | Blocker | 不要捕捉 NullPointerException 或其基类 | AvoidCatchingNPERule |

### (四) 并发安全

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-CCS-01 | Blocker | 读取共享基础数据类型须声明 volatile 或正确同步 | — |
| P3C-CCS-02 | Blocker | 保证共享变量组合操作（+= / ++ 等）原子性 | — |
| P3C-CCS-03 | Blocker | 保证串联方法调用（Builder 模式）原子性 | — |

### (五) 锁

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-LOCK-01 | Blocker | 用私有 final 锁对象同步与非受信代码交互的类 | — |
| P3C-LOCK-02 | Blocker | 不要基于可能被重用的对象（Boolean/Integer）同步 | — |
| P3C-LOCK-03 | Blocker | 不要基于 getClass() 返回的类对象实现同步 | — |
| P3C-LOCK-04 | Blocker | 不要使用实例锁保护共享静态数据 | — |
| P3C-LOCK-05 | Blocker | 在异常条件时保证释放已持有的锁 | — |

### (六) 线程 API

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-THRD-01 | Blocker | 不要调用 Thread.run()，应调用 Thread.start() | — |
| P3C-THRD-02 | Blocker | 不能调用 ThreadGroup 方法 | — |
| P3C-THRD-03 | Blocker | 始终在循环体中调用 wait()/await()，防虚假唤醒 | — |
| P3C-THRD-04 | Blocker | 不要使用 Thread.stop() 终止线程 | — |

### (七) 线程池

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-TPOOL-01 | Blocker | 使用线程池处理流量突发以降低性能运行 | — |
| P3C-TPOOL-02 | Blocker | 不要用有限线程池执行相互依赖的任务（防线程饥饿死锁） | — |

### (八) 输入输出

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-IO-01 | Blocker | 使用合适访问权限创建文件 | — |
| P3C-IO-02 | Blocker | 在终止前移除临时文件 | — |
| P3C-IO-03 | Blocker | 在不需要时关闭资源，推荐 try-with-resources | — |
| P3C-IO-04 | Blocker | 对读取一个字符/字节的方法使用 int 返回值，防过早转型 | — |

### (九) 序列化

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-SER-01 | Blocker | 维护序列化兼容性，显式指定 serialVersionUID | — |
| P3C-SER-02 | Blocker | 不要序列化未经加密的敏感数据 | — |
| P3C-SER-03 | Blocker | 不能序列化内部类实例（会连带外部类字段） | — |

### (十) 平台安全

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-PLAT-01 | Blocker | 不允许特权代码块泄漏敏感信息（doPrivileged 返回值） | — |
| P3C-PLAT-02 | Blocker | 不要在特权代码块中使用未验证/非受信变量 | — |
| P3C-PLAT-03 | Blocker | 不要使用反射增加类/方法/字段的可访问性 | — |
| P3C-PLAT-04 | Blocker | 生成强随机数用 SecureRandom 而非 Random | — |
| P3C-PLAT-05 | Blocker | 不要硬编码敏感信息（密钥/密码等） | — |

### (十一) 后台安全

| 编号 | 级别 | 规则描述 | PMD 规则名 |
|------|------|---------|-----------|
| P3C-BAK-01 | Blocker | SQL 默认使用预编译并绑定变量，Mybatis 用 #{} 非 ${} | — |
| P3C-BAK-02 | Blocker | 表名/列名等无法预编译场景须白名单过滤 | — |
| P3C-BAK-03 | Blocker | 文件操作禁止全路径由客户端传入 | — |
| P3C-BAK-04 | Blocker | 文件操作须防路径穿越（检查 .. 和 getCanonicalPath） | — |
| P3C-BAK-05 | Blocker | 避免直接访问不可信地址（防 SSRF/URL 跳转） | — |
| P3C-BAK-06 | Blocker | XML 解析器须关闭 DTD 解析（防 XXE） | — |
| P3C-BAK-07 | Blocker | 设置正确的 HTTP 响应 Content-Type，禁止非 HTML 设为 text/html | — |
| P3C-BAK-08 | Blocker | 外部输入拼接到响应页面前须编码处理（HTML/JS/CSS/URL 编码） | — |
| P3C-BAK-09 | Blocker | 外部输入拼接到 HTTP 响应头须过滤 \r\n（防 CRLF 注入） | — |
| P3C-BAK-10 | Blocker | 302 跳转须设置可信域名白名单并校验 | — |
| P3C-BAK-11 | Blocker | 避免通过 JSONP 传输非公开敏感信息 | — |
| P3C-BAK-12 | Blocker | JSONP callback 字符集限制为字母/数字/下划线 | — |
| P3C-BAK-13 | Blocker | 屏蔽异常栈，禁止向客户端泄露数据库版本/SQL/文件路径等信息 | — |
| P3C-BAK-14 | Blocker | 禁止外部输入拼接到 EL 表达式/模板引擎解析（防表达式注入） | — |
| P3C-BAK-15 | Blocker | 禁止通过 cmd/bash/sh 创建 SHELL 拼接外部数据执行命令 | — |
| P3C-BAK-16 | Blocker | 非一次有效身份凭证禁止在 URL 中传输 | — |
